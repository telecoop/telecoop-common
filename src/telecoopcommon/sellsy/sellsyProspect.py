from datetime import date, datetime

import pytz


class SellsyProspect:
    def __init__(self, id):
        self.id = id
        self.reference = None
        self.creationDate: datetime
        self.type = None
        self.label = None
        self.civility = None
        self.name = None
        self.firstname = None
        self.companyName = None
        self.email = None
        self.phoneNumber = None
        # Should delete this one, but not sur if used somewhere
        self.web = None
        self.mainContactId = None
        self.birthDate = None
        self.birthPlace = None
        self.address = None
        self.zipCode = None
        self.city = None
        self.country = None
        self.member = None
        self.memberCategory = None
        self.tags = None
        self.note = None
        self.legalForm = None
        self.activitySector = None
        self.nbEmployee = None
        self.source = None
        self.score = None

    def __str__(self):
        return f"#{self.id} {self.reference} {self.label} {self.email} {self.creationDate.isoformat()}"

    def load(self, connector):
        self.loadWithValues(connector.getProspectValues(self.id))

    def loadWithValues(self, cli: dict):
        parisTZ = pytz.timezone("Europe/Paris")
        email = cli["email"]
        name = cli["people_name"]
        firstname = cli["people_forename"]
        civility = cli.get("people_civil")
        # recherche du contact principal
        mainContactId = cli["maincontactid"]
        if "contacts" in cli:
            for contactId, contact in cli["contacts"].items():
                if contactId == mainContactId:
                    email = contact["email"]
                    name = contact["name"]
                    firstname = contact["forename"]
                    civility = contact["civil"]

        self.creationDate = parisTZ.localize(datetime.fromisoformat(cli["joindate"]))
        self.tags = (
            [t["word"] for _, t in cli["smartTags"].items()]
            if "smartTags" in cli and cli["smartTags"] != []
            else []
        )
        self.reference = cli["ident"]
        self.type = cli["type"]
        self.label = cli["name"]
        self.firstname = firstname
        self.civility = civility
        self.name = name
        self.companyName = cli["name"] if self.type == "corporation" else None
        self.email = email
        self.phoneNumber = cli["mobile"]
        self.web = cli.get("web")
        self.mainContactId = mainContactId
        self.address = cli["addr_part1"]
        self.zipCode = cli["addr_zip"]
        self.city = cli["addr_town"]
        self.country = cli["addr_countrycode"]
        for f in cli["customfields"]:
            code = f["code"]
            if code == "societaire":
                self.member = f["textval"]
            elif code == "categorie-societaire":
                self.memberCategory = f["formatted_value"]
            elif (
                code == "datenaissance"
                and "formatted_ymd" in f
                and f["formatted_ymd"] != ""
            ):
                self.birthDate = date.fromisoformat(f["formatted_ymd"])
            elif code == "lieunaissance":
                self.birthPlace = f["textval"]

        self.note = cli["stickyNote"]
        self.legalForm = cli["corpType"]
        self.nbEmployee = None
        self.source = None
        self.score = cli["score"]

    def getOpportunities(self, connector):
        opps = connector.getClientOpportunities(self.id)
        for opp in opps:
            opp.client = self
        return opps
