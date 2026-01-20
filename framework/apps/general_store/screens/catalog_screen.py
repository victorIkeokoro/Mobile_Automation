from __future__ import annotations

from appium.webdriver.common.appiumby import AppiumBy

from framework.screens.base import BaseScreen


class CatalogScreen(BaseScreen):
    _CART_BUTTON = (AppiumBy.ID, "com.androidsample.generalstore:id/appbar_btn_cart")

    def add_product_to_cart(self, product_name: str) -> None:
        self._scroll_to_text(product_name)

        add_to_cart = (
            AppiumBy.XPATH,
            "//android.widget.TextView[@text='{}']"
            "/parent::android.widget.LinearLayout"
            "//android.widget.TextView[@text='ADD TO CART']".format(product_name),
        )
        self.tap(add_to_cart)

    def open_cart(self) -> None:
        self.tap(self._CART_BUTTON)

    def _scroll_to_text(self, text: str) -> None:
        expr = (
            "new UiScrollable(new UiSelector().scrollable(true))"
            f".scrollIntoView(new UiSelector().text(\"{text}\"))"
        )
        self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, expr)
