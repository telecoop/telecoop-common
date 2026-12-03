import json

from telecoopcommon.sellsy.sellsyProspect import SellsyProspect

from .sellsy import SellsyClient, SellsyOpportunity, SellsyProspect
from .sellsy.utils import sellsyValues


def getOpportunity(runner):
    id = runner.getArg("Opportunity id")
    sellsyConnector = runner.getSellsyConnector()
    o = SellsyOpportunity(id)
    o.load(sellsyConnector)
    print(o)
    print(o.isPorta())
    print(o.planItem)
    print(o.status)
    print(o.getSimStateFromStep(sellsyConnector))
    print(o.operator)
    print(o.tags)
    print(o.mobileDataOutOfPlan)
    print(o.sourceId)
    print(o.sourceName)
    print(o.stepName)
    print(o.proOfferedPlans)
    print(o.proActualPrice)


def getOpportunities(runner):
    sellsyConnector = runner.getSellsyConnector()
    opps = sellsyConnector.getOpportunitiesInStep(None, "all", limit=10)
    print(json.dumps(opps, indent=2, default=str))


def getProspect(runner):
    id = runner.getArg("Prospect id")
    sellsyConnector = runner.getSellsyConnector()
    p = SellsyProspect(id)
    p.load(sellsyConnector)
    print(p)


def getProspects(runner):
    sellsyConnector = runner.getSellsyConnector()
    prospects = sellsyConnector.getProspects()
    print(json.dumps(prospects, indent=2, default=str))


def getClient(runner):
    id = runner.getArg("Client id")
    sellsyConnector = runner.getSellsyConnector()
    c = SellsyClient(id)
    c.load(sellsyConnector)
    print(c)
    print(c.tags)


def getCustomField(runner):
    syC = runner.getSellsyConnector()

    cfName = runner.getArg("Custom field ref")
    response = syC.api(
        method="CustomFields.getOne",
        params={"id": sellsyValues["PROD"]["custom_fields"][cfName]},
    )
    print(json.dumps(response, indent=2))


def getService(runner):
    syC = runner.getSellsyConnector()
    ref = runner.getArg("Service ref")
    response = syC.api(
        method="Catalogue.getOneByRef",
        params={
            "type": "service",
            "ref": ref,
        },
    )
    print(json.dumps(response, indent=2))


commands = {
    "get-client": lambda runner: getClient(runner),
    "get-prospect": lambda runner: getProspect(runner),
    "get-prospects": lambda runner: getProspects(runner),
    "get-opportunity": lambda runner: getOpportunity(runner),
    "get-opportunities": lambda runner: getOpportunities(runner),
    "get-services": lambda runner: print(
        json.dumps(runner.getSellsyConnector().getServices(), indent=2)
    ),
    "get-custom-field": getCustomField,
    "get-service": getService,
    "get-taxes": lambda runner: print(
        runner.getSellsyConnector().api(method="AccountDatas.getTaxes", params={})
    ),
    "get-categories": lambda runner: print(
        runner.getSellsyConnector().api(method="Catalogue.getCategories", params={})
    ),
}


def execute(runner, command):  # pragma: no cover
    if command in commands:
        commands[command](runner)
