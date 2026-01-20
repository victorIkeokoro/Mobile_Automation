from __future__ import annotations

from dataclasses import dataclass

from selenium.webdriver.remote.webdriver import WebDriver

from framework.config.settings import AndroidSettings
from framework.sync.wait import Waits
from framework.apps.general_store.screens.cart_screen import CartScreen
from framework.apps.general_store.screens.catalog_screen import CatalogScreen
from framework.apps.general_store.screens.login_screen import LoginScreen


@dataclass(frozen=True)
class GeneralStoreApp:
    """App-level composition root.

    Tests should depend on this object rather than constructing screens directly.
    """

    driver: WebDriver
    settings: AndroidSettings

    @property
    def waits(self) -> Waits:
        return Waits(self.driver, timeout_seconds=self.settings.explicit_wait_seconds)

    def login(self) -> LoginScreen:
        return LoginScreen(self.driver, self.waits)

    def catalog(self) -> CatalogScreen:
        return CatalogScreen(self.driver, self.waits)

    def cart(self) -> CartScreen:
        return CartScreen(self.driver, self.waits)
