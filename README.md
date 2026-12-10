# TwinDesk (prototype)

TwinDesk is an experimental LAN input-sharing prototype for Windows 10 and Android.

## Important status

This repository is an **unfinished prototype**, not a production-ready seamless mouse/keyboard sharing app. The current Android accessibility approach can dispatch touch gestures, but it does not provide a true system-wide mouse pointer or complete mouse/keyboard HID forwarding. Do not rely on it for daily use yet.

## Intended goal

- Windows 10 host and Android phone on the same trusted Wi-Fi network.
- Move the pointer across a configured screen edge to switch control to the phone.
- Forward mouse and keyboard input with explicit pairing and authentication.
- Free and open-source build pipeline; no paid AI/API services.

## Build

The GitHub Actions workflow in `.github/workflows/build.yml` builds the current Android and Windows prototype artifacts. A successful build only confirms compilation; it does not mean the seamless control feature is complete or tested on hardware.

## Safety and network

Use only on a trusted private LAN. The current prototype must not be exposed to the public internet. Do not enter passwords or sensitive data while testing.

## License

MIT (see LICENSE).
