from __future__ import annotations

from dataclasses import dataclass

from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


Locator = tuple[str, str]


@dataclass(frozen=True)
class Waits:
    driver: WebDriver
    timeout_seconds: float
    poll_seconds: float = 0.2

    def _wait(self) -> WebDriverWait:
        return WebDriverWait(
            self.driver,
            self.timeout_seconds,
            poll_frequency=self.poll_seconds,
            ignored_exceptions=(StaleElementReferenceException,),
        )

    def visible(self, locator: Locator):
        return self._wait().until(EC.visibility_of_element_located(locator))

    def present(self, locator: Locator):
        return self._wait().until(EC.presence_of_element_located(locator))

    def clickable(self, locator: Locator):
        return self._wait().until(EC.element_to_be_clickable(locator))

    def invisible(self, locator: Locator) -> bool:
        return bool(self._wait().until(EC.invisibility_of_element_located(locator)))
