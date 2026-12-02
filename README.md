# Android UI Automation

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Android%209%2B-brightgreen?logo=android)](https://www.android.com/)

Python framework for automating Android UI flows through ADB and the uiautomator XML dump API. Intended for QA automation and research on devices you own or are explicitly authorized to test.

---

## Legal notice

This project is published for educational and authorized-testing purposes only.

- Use it only on devices and services you own or have written permission to test.
- Automating account creation on third-party platforms (Google, etc.) violates their Terms of Service and may be illegal in your jurisdiction.
- The author assumes no liability for misuse, account bans, ToS violations, or legal consequences.
- Do not commit real credentials, API keys, or phone numbers to the repo.

If you are looking for a QA tool for your own app, fork this and point the flow at your own endpoints. If you are looking for an account-farm toolkit, this is not the right project and no support will be provided.

---

## Table of Contents

- [About](#about)
- [Features](#features)
- [How It Works](#how-it-works)
- [Limitations & Known Constraints](#limitations--known-constraints)
- [Module Map](#module-map)
- [Key Classes](#key-classes)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Troubleshooting](#troubleshooting)
- [Project Layout](#project-layout)
- [Security & Responsible Disclosure](#security--responsible-disclosure)
- [License](#license)

## About

This framework drives a real Android device (physical or emulated) over ADB, parses the UI via `uiautomator dump`, and injects input via `input keyevent` / `input text`. It is designed for repeatable UI-flow testing where each run must start from a clean state.

What it actually does:

- Runs a scripted multi-step UI flow (form fill, submission, SMS verification).
- Resets the browser/app state between runs (`pm clear`, fresh launch).
- Optionally rotates identifiers that ADB is able to change without root.
- Optionally routes traffic through an authenticated HTTP proxy.
- Captures screenshots on success/failure for post-mortem debugging.
- Persists results to JSON for offline analysis.

## Features

- XML-first element detection with coordinate fallback for resilient UI clicks.
- Human-like timing — randomized delays between key events.
- Session reset — `pm clear` + fresh Chrome launch between runs.
- Proxy support with HTTP Basic auth.
- Pluggable SMS provider interface (bring your own API).
- Screenshot on success/failure for debugging.
- JSON persistence for accounts and SIM records.
- Modular architecture — masking logic in a standalone module, no cross-imports with the main scenario.

## How It Works

The system bridges a host machine running Python with an Android device via ADB.

### Architecture

```mermaid
flowchart TD
    subgraph Host["Host Machine"]
        PY[Python 3.8+]
        DM[DeviceMasker]
        ADB[ADB class]
        UI[UI class]
        PX[Proxy class]
        SC[scrcpy]
        ST[Store class]
        SMS[SMS class]

        PY --- DM
        PY --- ADB
        PY --- UI
        PY --- PX
        PY --- SC
        PY --- ST
        PY --- SMS
    end

    subgraph Device["Android Device"]
        OS[Android OS]
        SET[Settings provider]
        CHR[Chrome]
    end

    DM --> SET
    ADB --> OS
    UI --> OS
    PX --> SET
    SC -.-> CHR
```

### Execution Flow

```mermaid
flowchart TD
    A[main] --> B[ADB connect]
    B --> C[Switch to system IME]
    C --> D[Load DeviceMasker]
    D --> E{Masker available?}
    E -->|Yes| F[apply_all: rotate IDs, UA, MAC]
    E -->|No| G[fresh_session: clear Chrome + adv_id]
    F --> H[Set Wi-Fi proxy]
    G --> H
    H --> I[Open target signup URL]
    I --> J[Skip Chrome onboarding]
    J --> K[Fill name / birthday / gender]
    K --> L[Generate and submit username]
    L --> M2{Username taken?}
    M2 -->|Yes| L
    M2 -->|No| N[Set password via TAB]
    N --> O[Handle device check]
    O --> P[Handle verify info]
    P --> Q[Phone verification via SMS API]
    Q --> R[Save account to JSON]
```

## Limitations & Known Constraints

ADB limitations must be taken into account. What actually works:

| Capability | ADB without root | ADB with root | Notes |
|---|---|---|---|
| Change `android_id` | No (Android 8+) / Partial (≤ Android 7) | Yes | `settings put secure android_id` is ignored on modern Android |
| Change Advertising ID | No | Yes | Needs `pm clear com.google.android.gms` + reset in GMS |
| Change device name | Partial | Yes | `settings put global device_name` — cosmetic only, not used in attestation |
| Change Wi-Fi MAC | No | Yes | Not exposed via `settings`; needs root or custom ROM |
| Change Chrome User-Agent | No | No | Requires launch flag `--user-agent=...` or CDP on `:9222` |
| Bypass hardware attestation | No | No | Bound to physical device; reset requires new device/emulator |

Practical consequences:

- `DeviceMasker.apply_all()` on an unrooted Android 9+ device changes almost nothing that matters for attestation. It clears the browser and rotates the ad ID at best.
- If your goal is a "fresh device fingerprint", only a factory-reset physical device or a fresh emulator instance will actually achieve it.
- `input text` does not accept Cyrillic, spaces, or shell metacharacters as-is — the `ADB.text()` helper encodes them, but complex Unicode will fail. Use `adb shell am broadcast` + a helper IME if you need full Unicode.

## Module Map

| File | Responsibility |
|---|---|
| `register_only.py` | Entry point: parses CLI args, wires ADB + UI + SMS + Store, runs `GmailScenario` |
| `device_mask.py` | Standalone identifier rotation + automation-trace cleanup |
| `config.py` | All configuration loaded from environment variables |
| `requirements.txt` | Pinned dependencies |

## Key Classes

| Class | Role |
|---|---|
| `ADB` | ADB wrapper: shell, tap, key, text, screenshot, IME switch |
| `UI` | uiautomator XML dump parser; element search (exact/partial); tap/type/select helpers |
| `DeviceMasker` | Rotates identifiers that ADB can change; cleans automation traces |
| `Isolation` | Lightweight session reset (`pm clear` + ad ID rotation) |
| `Proxy` | Wi-Fi proxy config via `settings put global http_proxy` |
| `SMS` | SMS provider client (get number -> poll code -> set status) |
| `Store` | JSON persistence for accounts and SIM records |
| `GmailScenario` | Orchestrates the full multi-step flow |

## Prerequisites

- Python 3.8+
- ADB in `PATH`, or `ADB_PATH` set to the full path
- Android device (physical or emulator), Android 9+ recommended, USB debugging enabled and authorized
- scrcpy (optional, for visual monitoring)
- Root access on the device — required for real fingerprint rotation

## Installation

```bash
git clone https://github.com/<your-user>/android-ui-automation.git
cd android-ui-automation
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # fill in your values
adb devices                      # confirm your device is listed
```

## Configuration

All configuration is read from environment variables (or a local `.env` file that is gitignored). Never commit real values.

| Variable | Required | Description | Example |
|---|---|---|---|
| `ADB_PATH` | no | Path to `adb` binary | `C:\platform-tools\adb.exe` |
| `SCRCPY_PATH` | no | Path to `scrcpy` binary | `C:\scrcpy\scrcpy.exe` |
| `DEVICE_SERIAL` | no | Target device serial | `emulator-5554` |
| `SMS_API_KEY` | yes | SMS provider API key | *(set via `.env`)* |
| `SMS_API_URL` | yes | SMS provider endpoint | `https://api.sms-activate.org/stubs/handler_api.php` |
| `PROXY_HOST` | no | Proxy IP | `192.0.2.1` |
| `PROXY_PORT` | no | Proxy port | `8080` |
| `PROXY_USER` | no | Proxy user | *(optional)* |
| `PROXY_PASS` | no | Proxy password | *(optional)* |
| `RUNS` | no | Number of scenario iterations | `3` |
| `DELAY_RANGE` | no | Delay between runs (seconds) | `60,120` |

`.env.example`:

```dotenv
ADB_PATH=adb
SMS_API_KEY=
SMS_API_URL=https://api.sms-activate.org/stubs/handler_api.php
PROXY_HOST=
PROXY_PORT=
PROXY_USER=
PROXY_PASS=
RUNS=3
DELAY_RANGE=60,120
```

## Usage

Run the full scenario:

```bash
python register_only.py --runs 3 --delay 60-120
```

Dry run (parse UI, do not submit):

```bash
python register_only.py --dry-run
```

Rotate identifiers only:

```bash
python device_mask.py
```

Applies masking and trace cleanup without running the signup flow. Useful for testing the masking logic in isolation.

Use as a library:

```python
from device_mask import DeviceMasker

masker = DeviceMasker(adb_path="adb")
masker.apply_all()
```

Expected output:

- `data/accounts.json` — appended records per successful run
- `data/sims.json` — SMS activation records
- `data/<run-id>_<status>.png` — screenshot at the point of success/failure

## Troubleshooting

IME does not switch:
Some custom ROMs block IME changes from ADB. Check:

```bash
adb shell ime list -s
adb shell ime set com.android.inputmethod.latin/.LatinIME
```

If `ime set` returns success but the keyboard does not change, the ROM is blocking it; try a different IME.

`input text` does nothing or types garbage:
`input text` cannot handle spaces or shell metacharacters. The `ADB.text()` helper encodes spaces (`%s`); if you still see garbage, escape `&`, `<`, `>`, `(`, `)` manually.

Chrome onboarding loops forever:
Clear Chrome data manually:

```bash
adb shell pm clear com.android.chrome
```

If it still loops, also clear the GMS ad-ID service:

```bash
adb shell pm clear com.google.android.gms
```

Device not found:

```bash
adb kill-server
adb start-server
adb devices
```

Ensure USB debugging is enabled and the on-device prompt was accepted.

SMS provider: `getaddrinfo failed`:
DNS issue on the host. Resolve the provider IP once and set `SMS_API_URL` to the IP form. Verify with:

```bash
curl -sS "$SMS_API_URL?api_key=$SMS_API_KEY&action=getBalance"
```

Device check fails repeatedly:
This is hardware attestation — bound to the physical device. No software-side masking on an unrooted device will pass it. Options:

- Factory reset the device (new `android_id`).
- Use a different physical device.
- Use a fresh emulator instance.

Proxy is not applied:
Verify the setting landed:

```bash
adb shell settings get global http_proxy
```

Some ROMs require a Wi-Fi toggle after setting:

```bash
adb shell svc wifi disable
adb shell svc wifi enable
```

## Project Layout

```text
android-ui-automation/
├── register_only.py        # Entry point
├── device_mask.py          # Standalone masking module
├── config.py               # Env-based config
├── requirements.txt        # Pinned deps
├── .env.example            # Template for local config
├── .gitignore
├── README.md
├── LICENSE
└── data/                   # Runtime output (gitignored)
    ├── accounts.json
    ├── sims.json
    └── *.png
```

## Security & Responsible Disclosure

- Never commit `.env`, `data/`, or any file containing API keys, phone numbers, or account credentials. `.gitignore` already excludes them.
- If you find a security issue in this project, open a private security advisory on GitHub rather than a public issue.
- If you find a vulnerability in a third-party service this project interacts with, follow that vendor's disclosure policy.

## License

MIT License — see [LICENSE](LICENSE) for details.

The software is provided "as is", without warranty of any kind. You are responsible for how you use it.
