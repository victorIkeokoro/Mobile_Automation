from __future__ import annotations

import datetime
from pathlib import Path

import allure
import pytest

from framework.config.settings import AndroidSettings
from framework.driver.appium_service import ManagedAppiumService
from framework.driver.factory import create_android_driver
from framework.apps.general_store.app import GeneralStoreApp


@pytest.fixture(scope="session")
def settings() -> AndroidSettings:
    return AndroidSettings.load()


@pytest.fixture(scope="session")
def appium_service(settings: AndroidSettings):
    if not settings.manage_appium_service:
        yield None
        return
    service = ManagedAppiumService(host=settings.appium_host, port=settings.appium_port)
    service.start()
    yield service
    service.stop()


@pytest.fixture(scope="function")
def driver(settings: AndroidSettings, appium_service):
    server_url = appium_service.server_url if appium_service else settings.appium_server_url
    driver = create_android_driver(server_url, settings)
    yield driver
    driver.quit()


@pytest.fixture(scope="function")
def app(driver, settings: AndroidSettings) -> GeneralStoreApp:
    return GeneralStoreApp(driver=driver, settings=settings)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item):
    """Capture failure artifacts.

    - Always writes a PNG to `reports/screenshots/failed/` when a test fails.
    - Attaches the screenshot to Allure (if Allure is enabled).
    - Embeds a thumbnail into pytest-html (if pytest-html is installed/enabled).
    """
    pytest_html = item.config.pluginmanager.getplugin("html")  # optional
    outcome = yield
    report = outcome.get_result()
    extra = getattr(report, "extra", [])
    # Generate a timestamp in the format YYYY-MM-DD_HH-MM-SS
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%I-%M-%S-%p")

    if report.when in ("call", "setup"):
        xfail = hasattr(report, "wasxfail")
        if (report.skipped and xfail) or (report.failed and not xfail):
            file_name = (report.nodeid.replace("::", "_")).replace(
                "/", "_"
            ) + f"_{timestamp}.png"
            screenshots_dir = Path(__file__).parent.parent / "reports/screenshots/failed"
            _capture_screenshot(item, screenshots_dir / file_name)
            if file_name:
                image_path = screenshots_dir / file_name
                drv = item.funcargs.get("driver")
                if drv is not None:
                    allure.attach(
                        drv.get_screenshot_as_png(),
                        name="failure_screenshot",
                        attachment_type=allure.attachment_type.PNG,
                    )

                if pytest_html is not None:
                    # Encode the path to HTML-safe format
                    encoded_path = image_path.as_uri()
                    html = (
                        f'<div><img src="{encoded_path}" alt="screenshot" style="width:150px;height:300px;" '
                        'onclick="window.open(this.src)" align="right"/></div>'
                    )
                    extra.append(pytest_html.extras.html(html))
        report.extras = extra


def _capture_screenshot(item, name: Path):
    drv = item.funcargs.get("driver")
    if drv is None:
        return
    name.parent.mkdir(parents=True, exist_ok=True)
    try:
        drv.get_screenshot_as_file(str(name))
    except Exception:
        # Never fail the test run because artifact capture failed.
        return
