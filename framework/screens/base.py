from __future__ import annotations

from dataclasses import dataclass

from selenium.webdriver.remote.webdriver import WebDriver

from framework.sync.wait import Locator, Waits


@dataclass
class BaseScreen:
    """Base class for all screens.

    Screens expose *intent-level* methods. Tests should not interact with locators.
    """

    driver: WebDriver
    waits: Waits

    def tap(self, locator: Locator) -> None:
        self.waits.clickable(locator).click()

    def type(self, locator: Locator, text: str, *, clear: bool = True) -> None:
        el = self.waits.visible(locator)
        if clear:
            el.clear()
        el.send_keys(text)

    def text_of(self, locator: Locator) -> str:
        return self.waits.visible(locator).text
