from __future__ import annotations

import configparser
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


def _env(name: str) -> Optional[str]:
    value = os.environ.get(name)
    return value.strip() if value and value.strip() else None


def _env_bool(name: str, default: bool) -> bool:
    raw = _env(name)
    if raw is None:
        return default
    return raw.lower() in {"1", "true", "t", "yes", "y", "on"}


def _env_int(name: str, default: int) -> int:
    raw = _env(name)
    return int(raw) if raw is not None else default


def _read_ini_defaults(ini_path: Path) -> dict:
    if not ini_path.exists():
        return {}
    config = configparser.ConfigParser()
    config.read(ini_path)
    if "AndroidAppConfig" not in config:
        return {}
    return {
        "apk": config.get("AndroidAppConfig", "apk", fallback=None),
        "element_wait": config.get("AndroidAppConfig", "element_wait", fallback=None),
    }


def _autodetect_single_udid() -> str:
    """Best-effort local convenience.

    Deterministic behaviour:
    - If exactly one device is connected, use it.
    - If none or multiple are connected, raise and require explicit configuration.
    """

    try:
        result = subprocess.run(
            ["adb", "devices"], capture_output=True, text=True, check=True
        )
    except FileNotFoundError as e:
        raise RuntimeError(
            "adb was not found on PATH. Install Android platform-tools and ensure adb is available."
        ) from e
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Failed to run 'adb devices': {e.stderr}") from e

    lines = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    # first line is header: 'List of devices attached'
    device_lines = [l for l in lines[1:] if "\tdevice" in l]
    udids = [l.split("\t")[0] for l in device_lines]
    if len(udids) == 1:
        return udids[0]
    if len(udids) == 0:
        raise RuntimeError(
            "No Android devices detected. Set ANDROID_UDID or start an emulator / connect a device."
        )
    raise RuntimeError(
        f"Multiple Android devices detected ({', '.join(udids)}). Set ANDROID_UDID to select one."
    )


@dataclass(frozen=True)
class AndroidSettings:
    """Centralized configuration for Android runs.

    Configuration precedence:
    1) environment variables
    2) config/properties.ini (legacy defaults)
    """

    appium_server_url: str
    manage_appium_service: bool

    appium_host: str
    appium_port: int

    udid: str
    app_path: Path
    app_package: str
    app_activity: str

    explicit_wait_seconds: float
    new_command_timeout_seconds: int
    no_reset: bool

    @staticmethod
    def load(repo_root: Path | None = None) -> "AndroidSettings":
        root = repo_root or Path.cwd()
        ini_defaults = _read_ini_defaults(root / "config" / "properties.ini")

        appium_server_url = _env("APPIUM_SERVER_URL") or "http://127.0.0.1:4723"
        manage_appium_service = _env_bool("MANAGE_APPIUM_SERVICE", default=False)
        appium_host = _env("APPIUM_HOST") or "127.0.0.1"
        appium_port = _env_int("APPIUM_PORT", default=4723)

        udid = _env("ANDROID_UDID") or _autodetect_single_udid()

        # App configuration
        default_apk_name = ini_defaults.get("apk") or "General-Store.apk"
        default_app_path = root / "app" / "android" / default_apk_name
        app_path = Path(_env("ANDROID_APP_PATH")) if _env("ANDROID_APP_PATH") else default_app_path
        if not app_path.is_absolute():
            app_path = (root / app_path).resolve()
        if not app_path.exists():
            raise RuntimeError(
                "Android app APK not found. Set ANDROID_APP_PATH to an existing APK. "
                f"Tried: {app_path}"
            )

        # Defaults align with the bundled sample app; override via env for other apps.
        app_package = _env("ANDROID_APP_PACKAGE") or "com.androidsample.generalstore"
        app_activity = (
            _env("ANDROID_APP_ACTIVITY")
            or "com.androidsample.generalstore.MainActivity"
        )

        ini_wait = ini_defaults.get("element_wait")
        explicit_wait_seconds = float(_env("EXPLICIT_WAIT_SECONDS") or (ini_wait or 10))

        new_command_timeout_seconds = _env_int("NEW_COMMAND_TIMEOUT_SECONDS", default=120)
        no_reset = _env_bool("NO_RESET", default=False)

        return AndroidSettings(
            appium_server_url=appium_server_url,
            manage_appium_service=manage_appium_service,
            appium_host=appium_host,
            appium_port=appium_port,
            udid=udid,
            app_path=app_path,
            app_package=app_package,
            app_activity=app_activity,
            explicit_wait_seconds=explicit_wait_seconds,
            new_command_timeout_seconds=new_command_timeout_seconds,
            no_reset=no_reset,
        )
