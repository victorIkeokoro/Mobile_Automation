# Changelog

## Unreleased
- Refactored the repository into an Android-only framework package (`framework/`) with clear separation between configuration, driver lifecycle, synchronization, and screen APIs.
- Added an app-level composition root (`GeneralStoreApp`) so tests express business intent and never touch locators.
- Standardized on explicit waits (implicit waits disabled) and added artifact capture on failure.

## 1.0.0 (2023-09-09)
- Initial framework bootstrap.