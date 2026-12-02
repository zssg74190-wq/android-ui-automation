"""
Device Masker Module
Automates device fingerprint rotation and automation trace cleanup for Android devices via ADB.
Designed for use in automated testing environments to ensure session isolation.
"""
import random
import time
import subprocess
import os


class DeviceMasker:
    """Manages device identity rotation and environment cleanup."""

    DEVICE_MODELS = [
        "Pixel 4", "Pixel 5", "Pixel 6",
        "SM-G973F", "SM-G981B", "SM-G991B",
        "Mi 9", "Mi 10", "Mi 11",
        "ONEPLUS A6013", "ONEPLUS A9000",
        "moto g(7) plus", "moto g(200)",
        "Redmi Note 8", "Redmi Note 9",
        "Infinix Hot 10", "realme 6",
    ]

    CHROME_UAS = [
        "Mozilla/5.0 (Linux; Android 10; Pixel 4) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 11; SM-G981B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 12; Pixel 5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 10; Mi 9) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 11; ONEPLUS A6013) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
        "Mozilla/5.0 (Linux; Android 12; moto g(200)) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
    ]

    def __init__(self, adb_path="adb"):
        self.adb_path = adb_path

    def _run(self, *args, timeout=10):
        try:
            r = subprocess.run(
                [self.adb_path] + list(args),
                capture_output=True, text=True, timeout=timeout
            )
            return r.stdout.strip()
        except Exception as e:
            print(f"[-] Masker ADB error: {e}")
            return ""

    def _shell(self, *args):
        return self._run("shell", *args)

    def rotate_android_id(self):
        aid = "".join(random.choices("0123456789abcdef", k=16))
        self._shell("settings", "put", "secure", "android_id", aid)
        cur = self._shell("settings", "get", "secure", "android_id")
        print(f"[Masker] android_id set to: {cur.strip()}")
        return aid

    def rotate_advertising_id(self):
        aid = "-".join([
            "".join(random.choices("0123456789abcdef", k=8)),
            "".join(random.choices("0123456789abcdef", k=4)),
            "".join(random.choices("0123456789abcdef", k=4)),
            "".join(random.choices("0123456789abcdef", k=4)),
            "".join(random.choices("0123456789abcdef", k=12)),
        ])
        self._shell("settings", "put", "secure", "advertising_id", aid)
        self._shell("settings", "put", "secure", "limit_ad_tracking", "1")
        print(f"[Masker] advertising_id set to: {aid}")
        return aid

    def rotate_device_name(self):
        model = random.choice(self.DEVICE_MODELS)
        self._shell("settings", "put", "global", "device_name", model)
        self._shell("settings", "put", "secure", "bluetooth_name", model)
        print(f"[Masker] device_name set to: {model}")
        return model

    def rotate_wifi_mac(self):
        print("[Masker] Reconnecting Wi-Fi to refresh MAC address...")
        self._shell("svc", "wifi", "disable")
        time.sleep(2)
        self._shell("svc", "wifi", "enable")
        time.sleep(4)
        status = self._shell("dumpsys", "wifi", "|", "grep", "mWifiInfo")
        if status:
            print("[Masker] Wi-Fi reconnected successfully")
        else:
            print("[!] Masker: Wi-Fi status check failed")

    def set_chrome_ua(self):
        ua = random.choice(self.CHROME_UAS)
        content = f"--user-agent={ua} --disable-features=Translate,MediaRouter"
        self._shell("echo", f"'{content}'", ">", "/data/local/tmp/chrome-command-line")
        self._shell("chmod", "777", "/data/local/tmp/chrome-command-line")
        print(f"[Masker] Chrome UA updated")
        return ua

    def hide_automation_traces(self):
        self._shell("settings", "put", "global", "development_settings_enabled", "0")
        self._shell("settings", "put", "global", "stay_on_while_plugged_in", "0")
        self._shell("settings", "put", "secure", "accessibility_enabled", "0")
        print("[Masker] Automation traces hidden")

    def clear_chrome_data(self):
        self._shell("pm", "clear", "com.android.chrome")
        time.sleep(1)
        print("[Masker] Chrome data cleared")

    def apply_all(self):
        print("\n[Masker] === Applying device mask ===")
        self.clear_chrome_data()
        self.rotate_android_id()
        self.rotate_advertising_id()
        self.rotate_device_name()
        self.rotate_wifi_mac()
        self.set_chrome_ua()
        self.hide_automation_traces()
        print("[Masker] === Masking complete ===\n")


if __name__ == "__main__":
    masker = DeviceMasker()
    masker.apply_all()
