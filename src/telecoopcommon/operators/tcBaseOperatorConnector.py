from abc import ABC, abstractmethod
from datetime import datetime

import pytz


class OperatorError(Exception):
    statusCode: int | None = None
    operator = ""

    def __init__(self, message: str, statusCode: int | None = None):
        super().__init__(message)
        self.message = message
        self.statusCode = statusCode

    def __str__(self):
        msg = f"[{self.operator}] {self.message}"
        if self.statusCode:
            msg += f"(Error Code: {self.statusCode})"
        return msg


class TcBaseOperatorConnector(ABC):
    @classmethod
    def textToDate(cls, dateTxt: str) -> datetime | None:
        return (
            pytz.timezone("Europe/Paris").localize(datetime.fromisoformat(dateTxt))
            if dateTxt is not None
            else None
        )

    @abstractmethod
    def getToken(self) -> str:
        pass

    @abstractmethod
    def get(self, service: str) -> dict:
        pass

    @abstractmethod
    def getActivationDate(self, nsce: str) -> datetime | None:
        pass

    @abstractmethod
    def getSimInfo(self, nsce: str) -> dict | None:
        pass

    @abstractmethod
    def getLineStatus(self, msisdn: str, nsce: str) -> str | None:
        pass
