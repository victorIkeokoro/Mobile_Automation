from __future__ import annotations

import socket
from dataclasses import dataclass

from appium.webdriver.appium_service import AppiumService


def _free_port(start_port: int) -> int:
    port = start_port
    while True:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                port += 1


@dataclass
class ManagedAppiumService:
    """Starts/stops a local Appium server for local development.

    In CI, it is common to run Appium as a separate service container/process.
    When that is the case, set MANAGE_APPIUM_SERVICE=false and provide APPIUM_SERVER_URL.
    """

    host: str = "127.0.0.1"
    port: int = 4723

    def __post_init__(self) -> None:
        self._service = AppiumService()
        self._started = False
        self._effective_port = None

    @property
    def server_url(self) -> str:
        if not self._started or self._effective_port is None:
            raise RuntimeError("Appium service has not been started")
        return f"http://{self.host}:{self._effective_port}"

    def start(self) -> None:
        if self._started:
            return
        self._effective_port = _free_port(self.port)
        self._service.start(args=["--address", self.host, "-p", str(self._effective_port)])
        self._started = True

    def stop(self) -> None:
        if not self._started:
            return
        self._service.stop()
        self._started = False
