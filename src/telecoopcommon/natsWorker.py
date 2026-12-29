import asyncio
import inspect
import json
import signal
import traceback

import inflection
from nats.aio.client import Client as NATS


class TcNatsConnector:
    def __init__(self, nCli):
        self._nCli = nCli

    async def publish(self, subject: str, data: dict):
        payload = json.dumps(data, default=str).encode("utf-8")
        await self._nCli.publish(subject, payload)

    async def request(self, subject: str, data: dict, timeout: int = 10):
        payload = json.dumps(data, default=str).encode("utf-8")
        response = await self._nCli.request(subject, payload, timeout=timeout)
        result = json.loads(response.data.decode())
        return result

    async def drain(self):
        await self._nCli.drain()


def toDash(text: str) -> str:
    return inflection.dasherize(inflection.underscore(text))


def toCaml(text: str, firstLetter: bool = True) -> str:
    return inflection.camelize(
        inflection.underscore(text), uppercase_first_letter=firstLetter
    )


class TcNatsHandler:
    """Generic handler for nats worker"""

    def __init__(self, data, reply, nCli, connectors, logger):
        self.data = data
        self.reply = reply
        self.response = {"status": "OK"}
        self.nCli = nCli
        self.connectors = connectors
        self.logger = logger

        self.handler = None

    async def preprocess(self):
        pass

    async def handle(self, method):
        self.logger.debug(f"Handler is calling {self.__class__}#{method}")
        try:
            await self.preprocess()
            func = getattr(self, method)
            if inspect.iscoroutinefunction(func):
                self.response["value"] = await func(**self.data)
            else:
                self.response["value"] = func(**self.data)
        except Exception as excp:
            tbk = traceback.format_exc()
            errorMessage = f"{excp}\n{tbk}"
            self.logger.warning(errorMessage)
            self.response["status"] = "KO"
            self.response["error"] = str(excp)
        self.logger.debug(self.response)
        if self.reply:
            await self.nCli.publish(self.reply, self.response)

    @classmethod
    def __getServicePrefix(cls) -> str:
        rootHandler = cls.__base__.__name__
        topic = toDash(cls.__name__)
        prefix = f"{rootHandler}.{topic}"
        if rootHandler == "TcNatsHandler":
            rootHandler = cls.__name__
            prefix = f"{toDash(rootHandler)}"

        return prefix

    def listServices(self):
        services = []
        for handler in self.__class__.getHandlers().values():
            prefix = handler.__getServicePrefix()
            for method in [
                attr for attr in handler.__dict__ if callable(getattr(handler, attr))
            ]:
                if method.startswith("__"):
                    continue
                service = toDash(method)
                services.append(f"{prefix}.{service}")
        return services

    def getDoc(self, method):
        func = getattr(self, toCaml(method, firstLetter=False))
        sig = inspect.signature(func)
        params = [
            f'"{argName}": {arg.annotation.__name__}'
            for argName, arg in sig.parameters.items()
        ]
        prefix = self.__class__.__getServicePrefix()
        returnSig = sig.return_annotation.__name__ if sig.return_annotation else "None"
        return (
            f"{prefix}.{method}: {{{','.join(params)}}} -> {returnSig}\n{func.__doc__}"
        )

    @classmethod
    def getHandlers(cls):
        subclasses = {cls.__name__: cls}
        for subclass in cls.__subclasses__():
            subclasses[subclass.__name__] = subclass
            subclasses |= subclass.getHandlers()
        return subclasses

    @classmethod
    def getHandler(cls, handlerName):
        return cls.getHandlers()[handlerName]

    @classmethod
    async def process(
        cls, subject, rawData, reply, connectors, nCli, logger, mock=False
    ):
        splits = subject.split(".")
        topic = splits.pop(0)
        objectType = splits.pop(0)
        if len(splits) > 0:
            eventType = splits.pop(0)
        else:
            eventType = objectType
            objectType = topic
        data = json.loads(rawData)

        logger.info(f"Received message on {topic} > {eventType} : {data}")
        handlerName = toCaml(objectType)
        if mock:
            handlerName += "Mock"
        method = toCaml(eventType, firstLetter=False)
        handler = cls.getHandler(handlerName)(data, reply, nCli, connectors, logger)
        await handler.handle(method)

    @classmethod
    async def mock(cls, subject, rawData, reply, connectors, nCli, logger):
        await cls.process(subject, rawData, reply, connectors, nCli, logger, mock=True)


async def worker(
    natsUrl, topic, queue, handler, logger, connectors={}, cred=None
) -> NATS:
    nCli = NATS()

    async def stop():
        await asyncio.sleep(1)
        asyncio.get_running_loop().stop()

    def stopSignalHandler():
        if nCli.is_closed:
            return
        print("Disconnecting...")
        asyncio.create_task(nCli.close())
        asyncio.create_task(stop())

    def logLevelUp():
        logLevel = logger.getEffectiveLevel()
        logger.log(logLevel, "Increasing verbosity")
        newLogLevel = max(10, logLevel - 10)
        logger.setLevel(newLogLevel)
        for handler in logger.handlers:
            handler.setLevel(newLogLevel)
        logger.log(newLogLevel, "Done")

    def logLevelDown():
        logLevel = logger.getEffectiveLevel()
        logger.log(logLevel, "Decreasing verbosity")
        newLogLevel = min(50, logLevel + 10)
        logger.setLevel(newLogLevel)
        for handler in logger.handlers:
            handler.setLevel(newLogLevel)
        logger.log(newLogLevel, "Done")

    def reloadConf():
        for elt in connectors:
            if hasattr(connectors[elt], "loadConf"):
                connectors[elt].loadConf()

    loop = asyncio.get_running_loop()
    loop.add_signal_handler(signal.SIGINT, stopSignalHandler)
    loop.add_signal_handler(signal.SIGTERM, stopSignalHandler)
    loop.add_signal_handler(signal.SIGUSR1, logLevelUp)
    loop.add_signal_handler(signal.SIGUSR2, logLevelDown)
    loop.add_signal_handler(signal.SIGCHLD, reloadConf)

    async def disconnectedCb():
        print("Got disconnected...")

    async def reconnectedCb():
        print("Got reconnected...")

    await nCli.connect(
        natsUrl,
        user_credentials=cred,
        reconnected_cb=reconnectedCb,
        disconnected_cb=disconnectedCb,
        max_reconnect_attempts=-1,
    )

    async def msgHandler(msg):
        subject = msg.subject
        reply = msg.reply
        data = msg.data.decode()
        logger.info(f"Received message {subject} {reply} - {data}")
        await handler(subject, data, reply, connectors, TcNatsConnector(nCli), logger)

    logger.info(f"Awaiting messages for {topic} (queue {queue})")
    await nCli.subscribe(topic, queue, msgHandler)

    # return nats cli. Usefull for manually closing it if needed
    return nCli


def launchWorker(natsUrl, topic, queue, handler, logger, connectors={}, cred=None):
    with asyncio.Runner() as runner:
        loop = runner.get_loop()
        loop.run_until_complete(
            worker(natsUrl, topic, queue, handler, logger, connectors, cred)
        )
        loop.run_forever()


async def publish(getNCli, channel, message):
    nCli = await getNCli()

    data = json.loads(message)
    await nCli.publish(subject=channel, data=data)


async def request(getNCli, channel, message):
    nCli = await getNCli()

    data = json.loads(message)
    response = await nCli.request(subject=channel, data=data)

    print(response)


async def testHandler(
    subject: str, dataRaw: str, reply: str, connectors: dict, nCli: NATS, logger
):
    splits = subject.split(".")
    topic = splits.pop(0)
    eventType = splits.pop(0)
    data = json.loads(dataRaw)

    logger.info(f"Received message on {topic} > {eventType} : {data}")

    if reply:
        await nCli.publish(reply, data)


class FakeConnector:
    def __init__(self, logger):
        self.logger = logger

    def loadConf(self):
        self.logger.info("Loading conf")


# Commands
commands = {
    "publish": lambda runner: asyncio.run(
        publish(
            runner.getNatsConnection, runner.getArg("channel"), runner.getArg("message")
        )
    ),
    "request": lambda runner: asyncio.run(
        request(
            runner.getNatsConnection, runner.getArg("channel"), runner.getArg("message")
        )
    ),
    "run-test": lambda runner: launchWorker(
        runner.config["Nats"]["url"],
        "test.>",
        "workers",
        testHandler,
        runner.logger,
        connectors={"con1": FakeConnector(runner.logger)},
        cred=runner.config["Nats"]["cred"] if "cred" in runner.config["Nats"] else None,
    ),
}


def execute(runner, command):
    if command in commands:
        commands[command](runner)
