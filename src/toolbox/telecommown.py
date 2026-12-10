from datetime import datetime, timedelta

import pytz

from telecoopcommon.telecommown import TeleCommownConnector


def getEvents(
    commownApiClient: TeleCommownConnector, logger, msisdn: str | None = None
):
    """Display events from Telecommown API in the past year. Can be filtered by msisdn"""
    msg = "Fetching events from Telecommown API"
    now = pytz.timezone("Europe/Paris").localize(datetime.now())
    yearAgo = now - timedelta(days=365)

    # get events
    if msisdn:
        msisdnKey = commownApiClient.getKey(msisdn)
        logger.info(f"{msg} for key {msisdnKey}")
        results = commownApiClient.getImportantEvents(
            yearAgo, now, customerKey=msisdnKey
        )
    else:
        logger.info(msg)
        results = commownApiClient.getImportantEvents(yearAgo, now)

    # display results
    for result in results:
        logger.info(f"Key: {result['customer_key']}")
        logger.info(f"Key: {result}")
        if "events" in result:
            for e in result["events"]:
                logger.info(f"- event={e}")


commands = {
    "get-events": lambda runner: getEvents(
        runner.getTeleCommownConnector(),
        runner.logger,
        msisdn=runner.getArg("msisdn") if len(runner.args.arguments) > 1 else None,
    )
}


def execute(runner, command):  # pragma: no cover
    if command in commands:
        commands[command](runner)
