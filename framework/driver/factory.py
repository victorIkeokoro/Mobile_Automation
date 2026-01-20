from __future__ import annotations

from appium import webdriver
from appium.options.android import UiAutomator2Options

from framework.config.settings import AndroidSettings


def create_android_driver(server_url: str, settings: AndroidSettings):
    """Create a new Android driver with explicit, deterministic defaults.

    Notes:
    - Implicit waits are intentionally not used.
    - Window animations are disabled to reduce timing variance.
    """

    options = UiAutomator2Options()
    options.udid = settings.udid
    options.app = str(settings.app_path)
    options.app_package = settings.app_package
    options.app_activity = settings.app_activity
    options.auto_grant_permissions = True

    options.set_capability("appium:newCommandTimeout", settings.new_command_timeout_seconds)
    options.set_capability("appium:noReset", settings.no_reset)

    # Flake controls
    options.set_capability("appium:disableWindowAnimation", True)

    driver = webdriver.Remote(server_url, options=options)
    driver.implicitly_wait(0)
    return driver
