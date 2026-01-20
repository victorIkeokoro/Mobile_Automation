from __future__ import annotations

from appium.webdriver.common.appiumby import AppiumBy

from framework.screens.base import BaseScreen


class LoginScreen(BaseScreen):
    # Locators
    _COUNTRY_DROPDOWN = (AppiumBy.ID, "com.androidsample.generalstore:id/spinnerCountry")
    _NAME_FIELD = (AppiumBy.ID, "com.androidsample.generalstore:id/nameField")
    _LETS_SHOP = (AppiumBy.ID, "com.androidsample.generalstore:id/btnLetsShop")
    _TOAST_MESSAGE = (AppiumBy.XPATH, "//android.widget.Toast[1]")

    _GENDER = {
        "male": (AppiumBy.ID, "com.androidsample.generalstore:id/radioMale"),
        "female": (AppiumBy.ID, "com.androidsample.generalstore:id/radioFemale"),
    }

    def start_shopping(self, *, country: str, name: str, gender: str) -> None:
        """Populate the profile form and submit.

        This is intentionally intent-level: tests shouldn't need to know control-level details.
        """

        self.tap(self._COUNTRY_DROPDOWN)
        self._scroll_to_text(country)
        self.tap((AppiumBy.XPATH, f"//android.widget.TextView[@text='{country}']"))

        if name:
            self.type(self._NAME_FIELD, name)

        gender_key = gender.strip().lower()
        if gender_key not in self._GENDER:
            raise ValueError(f"Unsupported gender value: {gender}. Expected one of: Male, Female")
        self.tap(self._GENDER[gender_key])
        self.tap(self._LETS_SHOP)

    def toast_message(self) -> str:
        # Toasts are ephemeral; presence is enough.
        return self.waits.present(self._TOAST_MESSAGE).text

    def assert_toast_contains(self, expected_substring: str) -> None:
        actual = self.toast_message()
        assert expected_substring in actual, f"Expected toast to contain '{expected_substring}', got '{actual}'"

    def _scroll_to_text(self, text: str) -> None:
        expr = (
            "new UiScrollable(new UiSelector().scrollable(true))"
            f".scrollIntoView(new UiSelector().text(\"{text}\"))"
        )
        self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, expr)
