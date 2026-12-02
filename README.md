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

## Features

- **XML-based element detection** with coordinate fallback for resilient UI interaction
- **Human-like input simulation** via keycode injection with variable timing
- **Device fingerprint rotation** — Android ID, Advertising ID, device name, Wi-Fi MAC, Chrome UA
- **Chrome automation** — onboarding bypass, form filling, proxy routing
- **Modular architecture** — masking logic separated into an independent module
- **Session isolation** — each run starts from a clean browser state with rotated identifiers
- **SMS verification integration** — pluggable provider interface
- **Screenshot capture** on success/failure for debugging

## How It Works

```mermaid
flowchart TD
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
