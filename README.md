# Android UI Automation

Python framework for automated Android UI testing via ADB and uiautomator.

## Features

- **XML-based element detection** with coordinate fallback
- **Human-like input simulation** via keycode injection
- **Device fingerprint rotation** (Android ID, Advertising ID, device name, Wi-Fi MAC)
- **Chrome automation** (onboarding bypass, form filling, proxy support)
- **Modular architecture** — masking logic separated into independent module

## Prerequisites

- Python 3.8+
- ADB (Android Debug Bridge) in PATH
- Android device connected via USB or TCP/IP
- `httpx` library: `pip install httpx`

## Usage

1. Configure credentials in `register_only.py`:
   ```python
   SMS_API_KEY = "your_key_here"
   PROXY_HOST = "your_proxy_ip"
   PROXY_PORT = "your_proxy_port"
   PROXY_USER = "your_proxy_user"
   PROXY_PASS = "your_proxy_pass"

  2.Run the main scenario:
    python register_only.py
 
  3.Or run device masking independently:
    python device_mask.py

  
  Architecture
  register_only.py   — Main automation scenario (ADB, UI, Proxy, SMS, Store)
  device_mask.py     — Device fingerprint rotation and trace cleanup

  Disclaimer
  This software is provided for educational and testing purposes only. The author is not responsible for any misuse or violation of third-party Terms of Service. Always comply with applicable laws and platform policies.

