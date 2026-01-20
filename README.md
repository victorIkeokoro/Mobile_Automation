# Android Mobile Automation Framework (Appium + pytest)

This repository contains an **Android-only** Appium automation framework designed to demonstrate test automation **architecture**: deterministic synchronization, clear separation of concerns, and intent-level test APIs.

The sample flows are implemented against the “General Store” demo app (APK under `app/android/`).

## Design goals

- **Tests express business intent** (no locators, no driver calls).
- **Deterministic synchronization**: explicit waits only; no implicit waits and no `time.sleep()`.
- **Single, central driver lifecycle**: one place to build capabilities and create sessions.
- **Configurable for local + CI** via environment variables with a small INI fallback.
- **Actionable artifacts on failure**: screenshot capture + Allure attachment.

## Architecture

The “framework” package is intentionally split by responsibility:

```
framework/
  config/        # settings & configuration
  driver/        # Appium session lifecycle, capabilities
  sync/          # explicit wait primitives
  screens/       # shared screen base helpers
  apps/
    general_store/
      app.py     # composition root used by tests
      screens/   # intent-level screen APIs
tests/
  android/       # tests (Android only)
```

### What tests look like

Tests depend on an `app` fixture (composition root) and call intent-level methods:

```python
@pytest.mark.smoke
def test_can_add_item_to_cart_and_see_total(app):
    app.login().start_shopping(country="Bangladesh", name="Victor", gender="Male")

    app.catalog().add_product_to_cart("Jordan 6 Rings")
    app.catalog().open_cart()

    app.cart().assert_contains_product("Jordan 6 Rings")
    app.cart().assert_total_matches_sum_of_items()
```

## Synchronization strategy (anti-flake posture)

- `driver.implicitly_wait(0)` is enforced in the driver factory.
- All element interactions flow through `framework.sync.wait.Waits`.
- Android window animations are disabled via capability (`appium:disableWindowAnimation`).

## Configuration

Configuration is read from environment variables first, then falls back to `config/properties.ini`.

Common environment variables:

- `APPIUM_SERVER_URL` (default `http://127.0.0.1:4723`)
- `MANAGE_APPIUM_SERVICE` (`true|false`, default `false`)
- `ANDROID_UDID` (required if multiple devices are connected)
- `ANDROID_APP_PATH` (absolute or repo-relative path to the APK)
- `ANDROID_APP_PACKAGE`, `ANDROID_APP_ACTIVITY`
- `EXPLICIT_WAIT_SECONDS` (default from INI, fallback 10)

## Running locally

Prerequisites:

- Python 3
- Android SDK + `adb`
- Node.js + Appium 2
- Appium driver: `appium driver install uiautomator2`

Install Python dependencies:

```bash
pip install -r requirements.txt
```

Run smoke tests:

```bash
pytest -m smoke -q
```

Optional reports:

```bash
pytest -m smoke \
  --html=reports/htmlreport/index.html --self-contained-html \
  --alluredir=reports/allure
```

## CI notes

- Prefer a pre-provisioned Appium service (or a device farm) and set `MANAGE_APPIUM_SERVICE=false`.
- Always provide an explicit `ANDROID_UDID` in CI to avoid non-deterministic device selection.
- Run only stable tags (e.g. `-m smoke`) as part of presubmit; expand to regression suites after adding more flows.

## Next improvements (intentionally not implemented here)

- Add a small “interaction DSL” (tap/type/assert) that emits structured logs per step.
- Introduce a consistent retry policy for known-transient Android UI failure modes.
- Expand coverage with more end-to-end flows and contract-style assertions.
- Add CI workflow examples (GitHub Actions) for emulator + Appium orchestration.
