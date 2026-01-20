from __future__ import annotations

from appium.webdriver.common.appiumby import AppiumBy

from framework.screens.base import BaseScreen


class CartScreen(BaseScreen):
    _TITLE = (AppiumBy.XPATH, "//android.widget.TextView[@text='Cart']")
    _PRODUCT_NAMES = (AppiumBy.ID, "com.androidsample.generalstore:id/productName")
    _PRODUCT_PRICES = (AppiumBy.ID, "com.androidsample.generalstore:id/productPrice")
    _TOTAL_AMOUNT = (AppiumBy.ID, "com.androidsample.generalstore:id/totalAmountLbl")

    def wait_for_open(self) -> None:
        self.waits.visible(self._TITLE)

    def assert_contains_product(self, product_name: str) -> None:
        self.wait_for_open()
        names = [el.text for el in self.driver.find_elements(*self._PRODUCT_NAMES)]
        assert product_name in names, f"Expected '{product_name}' in cart. Found: {names}"

    def total_amount(self) -> float:
        raw = self.text_of(self._TOTAL_AMOUNT)
        return _parse_money(raw)

    def sum_of_line_items(self) -> float:
        self.wait_for_open()
        prices = [el.text for el in self.driver.find_elements(*self._PRODUCT_PRICES)]
        return sum(_parse_money(p) for p in prices)

    def assert_total_matches_sum_of_items(self) -> None:
        total = self.total_amount()
        summed = self.sum_of_line_items()
        assert abs(total - summed) < 0.001, f"Expected total {total} to equal sum of items {summed}"


def _parse_money(raw: str) -> float:
    cleaned = raw.replace("$", "").replace(",", "").strip()
    return float(cleaned)
