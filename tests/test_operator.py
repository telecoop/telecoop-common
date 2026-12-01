from datetime import datetime, timedelta

import pytest
import responses
from freezegun import freeze_time

from telecoopcommon import operator

TEST_HOST_PHENIX = "https://phenix-test.telecoop.fr"
PHENIX_TOKEN_EXPIRY_HOURS = 4


@pytest.fixture(scope="function")
def phenixConnector(test_logger):
    config = {
        "host": TEST_HOST_PHENIX,
        "login": "",
        "password": "",
        "partnerId": "",
        "purchaseCostCode": "",
    }
    return operator.PhenixConnector(config, test_logger)


class TestOperator:
    @responses.activate
    def test_telecomOperatorConnector_bazile(
        self,
        test_config: dict,
        test_logger,
    ):
        """Make sure Bazile telecomOperatorConnector getSimInfo does not raise"""
        host = test_config["BazileAPI"]["host"]
        # Mock http requests
        # Auth response
        responses.add(
            responses.POST,
            f"{host}/ext/authentication",
            json={
                "data": {"token": "supertesttoken"},
            },
            status=200,
        )
        # getSimInfo response
        responses.add(
            responses.GET,
            f"{host}/ext/sim/0600000001",
            json={
                "data": {
                    "Sim_information": {
                        "Statut": "active",
                        "Numero": "0600000001",
                        "Sim_serial": "",
                        "Puck1": "",
                        "Pin1": "",
                        "Puck2": "",
                        "Pin2": "",
                        "Account_id": "",
                        "Appels_internationaux": "",
                        "Sva": "",
                        "Wha": "",
                        "Data_statut": "",
                        "Messagerie_vocale": "",
                        "RIO": "",
                        "Palier_HF": "",
                        "HF Data autorisé": "",
                        "IMEI": "",
                    }
                },
            },
            status=200,
        )
        # getSimInfo response
        responses.add(
            responses.GET,
            f"{host}/ext/sim/portability/history/0600000001",
            json={
                "data": {},
                "returnCode": {},
            },
            status=200,
        )
        telecomConnector = operator.TelecomOperatorConnector(test_config, test_logger)
        telecomConnector.setDefaultOperator(operator="bazile")
        telecomConnector.getSimInfo(nsce="0600000001")

    @responses.activate
    def test_telecomOperatorConnector_phenix(
        self,
        test_config: dict,
        test_logger,
    ):
        """Make sure Phenix telecomOperatorConnector getSimInfo does not raise"""
        host = test_config["PhenixAPI"]["host"]
        # First auth response
        responses.add(
            responses.POST,
            f"{host}/Auth/authenticate",
            json={
                "access_token": "supertesttoken",
                "expires_in": PHENIX_TOKEN_EXPIRY_HOURS * 3600,
            },
            status=200,
        )
        # Second auth response
        responses.add(
            responses.POST,
            f"{host}/Auth/authenticate",
            json={
                "access_token": "supertesttoken2",
                "expires_in": PHENIX_TOKEN_EXPIRY_HOURS * 3600,
            },
            status=200,
        )
        # getSimInfo response
        responses.add(
            responses.GET,
            f"{host}/GsmApi/V2/GetInfoSim",
            json={
                "etat": "active",
                "simSN": "",
                "imsi": "",
                "typeSim": "",
                "operateur": "",
                "puk1": "",
                "pin1": "",
                "puk2": "",
                "pin2": "",
                "msisdn": "",
                "commandeSimId": "",
            },
            status=200,
        )

        telecomConnector = operator.TelecomOperatorConnector(test_config, test_logger)
        telecomConnector.setDefaultOperator(operator="phenix")
        telecomConnector.getSimInfo(nsce="0600000001")

    @responses.activate
    def test_phenixToken(self, phenixConnector):
        # Init
        now = datetime.now()

        # Mock http requests
        # First response
        responses.add(
            responses.POST,
            f"{TEST_HOST_PHENIX}/Auth/authenticate",
            json={
                "access_token": "supertesttoken",
                "expires_in": PHENIX_TOKEN_EXPIRY_HOURS * 3600,
            },
            status=200,
        )
        # Second response
        responses.add(
            responses.POST,
            f"{TEST_HOST_PHENIX}/Auth/authenticate",
            json={
                "access_token": "supertesttoken2",
                "expires_in": PHENIX_TOKEN_EXPIRY_HOURS * 3600,
            },
            status=200,
        )

        # get a first token from Phenix
        token = phenixConnector.getToken()

        # get a second token and make sure it is the same one
        token2 = phenixConnector.getToken()
        assert token == token2

        # get a third token in the future a make sure its a new one
        with freeze_time(now + timedelta(hours=PHENIX_TOKEN_EXPIRY_HOURS, seconds=10)):
            token3 = phenixConnector.getToken()
            assert token != token3
