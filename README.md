# Android UI Automation

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Android%209%2B-brightgreen?logo=android)](https://www.android.com/)
[![ADB](https://img.shields.io/badge/Interface-ADB%20%26%20uiautomator-orange)](https://developer.android.com/tools/adb)

Python framework for automated Android UI testing via ADB and uiautomator. Provides device fingerprint rotation, human-like input simulation, and Chrome automation for session isolation in testing environments.
## Table of Contents

- [About](#about)
- [Features](#features)
- [How It Works](#how-it-works)
- [Module Map](#module-map)
- [Key Classes](#key-classes)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Troubleshooting](#troubleshooting)
- [Project Layout](#project-layout)
- [Disclaimer](#disclaimer)
- [License](#license)

## About

This project automates Android device interactions through ADB and the uiautomator XML dump API. It is designed for QA automation, research, and testing scenarios where session isolation and device fingerprint rotation are required.

The framework operates on **real Android devices** (physical or emulated) rather than browser-based antidetect profiles, which provides hardware-backed attestation while maintaining software-level fingerprint control.

Key capabilities:
- Full signup flow automation (name, birthday, gender, username, password, phone verification)
- Device fingerprint rotation before each session (Android ID, Advertising ID, device name, Wi-Fi MAC, Chrome UA)
- Human-like input simulation via keycode injection with variable timing
- Chrome onboarding bypass and account screen handling
- Proxy support with authentication
- SMS verification integration via pluggable provider API
- Screenshot capture on success/failure for debugging
- JSON-based persistence for created accounts and SIM records
- ## Features

- **XML-based element detection** with coordinate fallback for resilient UI interaction
- **Human-like input simulation** via keycode injection with variable timing
- **Device fingerprint rotation**: Android ID, Advertising ID, device name, Wi-Fi MAC, Chrome UA
- **Chrome automation**: onboarding bypass, form filling, proxy routing
- **Modular architecture**: masking logic separated into an independent module
- **Session isolation**: each run starts from a clean browser state with rotated identifiers
- **SMS verification integration** with pluggable provider interface
- **Screenshot capture** on success or failure for debugging

## How It Works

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
    H --> I[Open Google signup URL]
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
Коммит: `README part 3: Features and Mermaid flowchart`.

---

## Часть 4/12: Module Map + Key Classes + Architecture

Замени текущую Часть 4 на эту:

```markdown
## Module Map

| File | Responsibility |
|------|----------------|
| `register_only.py` | Main automation scenario: ADB client, UI engine, proxy, SMS, storage, signup flow |
| `device_mask.py` | Standalone device fingerprint rotation and automation trace cleanup |

## Key Classes

| Class | Role |
|-------|------|
| `ADB` | ADB command wrapper, device discovery, IME switching, screenshot, scrcpy launch |
| `UI` | XML dump parsing, element search with partial/exact match, tap/type/select helpers |
| `DeviceMasker` | Rotates android_id, advertising_id, device_name, Wi-Fi MAC, Chrome UA; hides automation traces |
| `Isolation` | Lightweight session reset (Chrome clear + advertising ID rotation) |
| `Proxy` | Wi-Fi proxy configuration with authentication support |
| `SMS` | SMS provider client (get number, poll code, set status) |
| `Store` | JSON-based persistence for accounts and SIM records |
| `GmailScenario` | Orchestrates the full signup flow with device check and verification handling |

## Architecture

```mermaid
flowchart TB
    subgraph Host["Host Machine"]
        PY[Python 3.8+]
        ADB_M[ADB class]
        UI_M[UI class]
        MASK[DeviceMasker]
        PROXY_M[Proxy class]
        SMS_M[SMS class]
        STORE_M[Store class]
        SC[scrcpy]
    end

    subgraph Device["Android Device"]
        CH[Chrome]
        OS[Android OS]
        SET[Settings provider]
    end

    PY --> ADB_M
    PY --> UI_M
    PY --> MASK
    PY --> PROXY_M
    PY --> SMS_M
    PY --> STORE_M
    ADB_M --> OS
    ADB_M --> CH
    MASK --> SET
    PROXY_M --> SET
    SC --> CH
## Prerequisites

- **Python 3.8+**
- **ADB (Android Debug Bridge)** in system PATH or configured via `ADB_PATH`
- **Android device** connected via USB or TCP/IP (Android 9+ recommended)
- **scrcpy** (optional, for visual monitoring)
- **httpx** library: `pip install httpx`

## Installation

```bash
git clone https://github.com/zssg74190-wq/android-ui-automation.git
cd android-ui-automation
pip install httpx
adb devices
## Configuration

Edit the configuration block at the top of `register_only.py`:

| Variable | Description | Example |
|----------|-------------|---------|
| `ADB_PATH` | Path to adb executable | `r"C:\platform-tools\adb.exe"` |
| `SCRCPY_PATH` | Path to scrcpy executable | `r"C:\scrcpy\scrcpy.exe"` |
| `SMS_API_KEY` | API key for SMS verification provider | `"your_key_here"` |
| `SMS_API_URL` | SMS provider API endpoint | `"https://api.sms-activate.org/stubs/handler_api.php"` |
| `PROXY_HOST` | Proxy server IP | `"192.0.2.1"` |
| `PROXY_PORT` | Proxy server port | `"8080"` |
| `PROXY_USER` | Proxy username (optional) | `"user"` |
| `PROXY_PASS` | Proxy password (optional) | `"pass"` |

> **Security note:** Never commit real credentials. Use environment variables or a `.env` file in production.
## Usage

### Run the full scenario

```bash
python register_only.py
This executes 3 account creation attempts with random delays (60-120s) between runs.
## Troubleshooting

### IME not switching
Some custom ROMs restrict IME changes. Try:
```bash
adb shell ime list -s
adb shell ime set com.android.inputmethod.latin/.LatinIME
```

### Chrome onboarding loop
Clear Chrome data manually:
```bash
adb shell pm clear com.android.chrome
```

### Device not found
```bash
adb kill-server
adb start-server
adb devices
```
Ensure USB debugging is enabled and the device authorizes the host PC.

### SMS API DNS errors
If `getaddrinfo failed` occurs, use the provider IP address instead of the domain in `SMS_API_URL`.

### Device check fails repeatedly
Hardware attestation is tied to the physical device. After multiple sessions, consider:
- Factory reset (generates new android_id)
- Using a different device
- Emulator with fresh instance
- ## Project Layout

```text
android-ui-automation/
├── register_only.py      # Main automation scenario
├── device_mask.py        # Device fingerprint rotation module
├── README.md             # This file
├── LICENSE               # MIT License
├── .gitignore            # Python gitignore
└── data/                 # Runtime output (gitignored)
    ├── accounts.json     # Created accounts
    ├── sims.json         # SIM records
    └── *.png             # Screenshots
```
## Disclaimer

This software is provided for educational and testing purposes only. The author is not responsible for any misuse or violation of third-party Terms of Service. Always comply with applicable laws and platform policies. Use only on infrastructure you own or have explicit authorization to test.

## License

MIT License - see [LICENSE](LICENSE) for details.
