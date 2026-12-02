import random
import string
import os
import json
import time
import subprocess
import re
import httpx
import ctypes
from ctypes import wintypes
from datetime import datetime

# ================= CONFIGURATION =================
ADB_PATH = r"E:\BlueStacks_nxt\adb.exe"
SCRCPY_PATH = r"E:\BlueStacks_nxt\scrcpy.exe"
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

# API Keys & Proxy Configuration
SMS_API_KEY = "YOUR_SMS_ACTIVATE_API_KEY_HERE"
SMS_API_URL = "https://api.sms-activate.org/stubs/handler_api.php"

PROXY_HOST = "YOUR_PROXY_IP_HERE"
PROXY_PORT = "YOUR_PROXY_PORT_HERE"
PROXY_USER = "YOUR_PROXY_USERNAME_HERE"
PROXY_PASS = "YOUR_PROXY_PASSWORD_HERE"

CHROME_PKG = "com.android.chrome"
GOOGLE_URL = "https://accounts.google.com/signup?hl=en&gl=us"

KEYCODE_BACK = 4
KEYCODE_TAB = 61
KEYCODE_ENTER = 66
KEYCODE_DEL = 67
KEYCODE_MOVE_END = 123

FIRST_NAME_X, FIRST_NAME_Y = 540, 1020
LAST_NAME_X, LAST_NAME_Y = 540, 1330
NEXT_NAME_X, NEXT_NAME_Y = 900, 1620

MONTH_X, MONTH_Y = 200, 970
DAY_X, DAY_Y = 540, 970
YEAR_X, YEAR_Y = 880, 970
GENDER_X, GENDER_Y = 540, 1150
NEXT_BIRTH_X, NEXT_BIRTH_Y = 660, 1330

USERNAME_X, USERNAME_Y = 460, 720
NEXT_USERNAME_X, NEXT_USERNAME_Y = 680, 880

PASSWORD_X, PASSWORD_Y = 460, 460
CONFIRM_PASSWORD_X, CONFIRM_PASSWORD_Y = 460, 620
NEXT_PASSWORD_X, NEXT_PASSWORD_Y = 680, 700

PHONE_X, PHONE_Y = 460, 720
NEXT_PHONE_X, NEXT_PHONE_Y = 680, 1080

NO_SIGNIN_X, NO_SIGNIN_Y = 540, 1400
SEARCH_DEFAULT_BTN_X, SEARCH_DEFAULT_BTN_Y = 540, 1750

CREATE_OWN_X, CREATE_OWN_Y = 540, 920
NEXT_EMAIL_SCREEN_X, NEXT_EMAIL_SCREEN_Y = 700, 1100

AVAILABLE_LINK_X, AVAILABLE_LINK_Y = 460, 770

MONTH_OPTIONS = {
    "January": (200, 740), "February": (200, 820), "March": (200, 900),
    "May": (200, 1060), "June": (200, 1140), "July": (200, 1220),
    "August": (200, 1300), "September": (200, 1380), "October": (200, 1460),
    "November": (200, 1540), "December": (200, 1620),
}

GENDER_OPTIONS = {
    "Female": (540, 1100), "Male": (540, 1180),
    "Rather not say": (540, 1260), "Custom": (540, 1340),
}

FIRST_NAMES = [
    "Lukas", "Marta", "Ivan", "Nina", "Pavel", "Elena", "Tomas", "Sofia", "Alex", "Maria",
    "Oliver", "Emma", "Noah", "Ava", "Liam", "Mia", "Ethan", "Luna", "Mason", "Zoe",
    "Logan", "Lily", "Jacob", "Chloe", "Michael", "Grace", "Daniel", "Hannah", "David", "Layla",
    "Henry", "Nora", "Sebastian", "Riley", "Jack", "Aria", "Owen", "Ellie", "Theodore", "Stella",
    "Leo", "Violet", "Julian", "Hazel", "Mateo", "Aurora", "Adrian", "Savannah", "Eli", "Brooklyn",
    "Miles", "Bella", "Jaxon", "Claire", "Asher", "Lucy", "Carter", "Anna", "Wyatt", "Leah",
    "Jayden", "Sadie", "Luke", "Natalie", "Gabriel", "Paisley", "Anthony", "Alice", "Joshua", "Madelyn",
    "Nathan", "Katherine", "Caleb", "Ruby", "Ryan", "Eva", "Cameron", "Ivy", "Dominic", "Poppy",
    "Axel", "Daisy", "Isaac", "Willow", "Hunter", "Piper", "Jace", "Ezra", "Hannah", "Scarlett",
]

LAST_NAMES = [
    "Weber", "Novak", "Petrov", "Kovacs", "Muller", "Horvath", "Smith", "Johnson", "Brown",
    "Williams", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez",
    "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez",
    "Thompson", "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson", "Walker", "Young",
    "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores", "Green", "Adams",
    "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell", "Carter", "Roberts", "Gomez", "Phillips",
    "Evans", "Turner", "Diaz", "Parker", "Cruz", "Edwards", "Collins", "Reyes", "Stewart", "Morris",
    "Morales", "Murphy", "Cook", "Rogers", "Gutierrez", "Ortiz", "Morgan", "Cooper", "Peterson", "Bailey",
    "Reed", "Kelly", "Howard", "Ramos", "Kim", "Cox", "Ward", "Richardson", "Watson", "Brooks",
    "Chavez", "Wood", "James", "Bennett", "Gray", "Mendoza", "Ruiz", "Hughes", "Price", "Alvarez",
    "Castillo", "Sanders", "Patel", "Myers", "Long", "Ross", "Foster", "Jimenez", "Powell", "Jenkins",
]


def rand_name():
    f = random.choice(FIRST_NAMES)
    l = random.choice(LAST_NAMES)
    return f, l


def rand_username(first, last):
    """Generate username without dots - only name concatenation + digits."""
    f = first.lower()
    l = last.lower()
    if random.random() < 0.5:
        base = f + l
    else:
        base = l + f
    suffix = str(random.randint(1000, 99999))
    if random.random() < 0.2:
        suffix += random.choice(string.ascii_lowercase)
    return base + suffix


def rand_password(n=14):
    return "".join(random.choice(string.ascii_letters + string.digits) for _ in range(n))


def rand_adv_id():
    return "-".join([
        "".join(random.choices("0123456789abcdef", k=8)),
        "".join(random.choices("0123456789abcdef", k=4)),
        "".join(random.choices("0123456789abcdef", k=4)),
        "".join(random.choices("0123456789abcdef", k=4)),
        "".join(random.choices("0123456789abcdef", k=12))
    ])


class ADB:
    def __init__(self):
        self.device = None

    def run(self, *args, timeout=30):
        try:
            r = subprocess.run([ADB_PATH] + list(args), capture_output=True, text=True, timeout=timeout)
            return r.stdout.strip()
        except Exception as e:
            print(f"[-] ADB {args}: {e}")
            return ""

    def shell(self, *args):
        return self.run("shell", *args)

    def connect(self):
        out = self.run("devices")
        lines = [l for l in out.splitlines()[1:] if l.strip() and "device" in l]
        if lines:
            self.device = lines[0].split()[0]
            print(f"[+] Device: {self.device}")
            return True
        print("[-] No device connected")
        return False

    def switch_to_system_ime(self):
        print("[.] Switching to system IME...")
        out = self.shell("ime", "list", "-s")
        imes = [l.strip() for l in out.splitlines() if l.strip()]
        print(f"[.] Available IMEs: {imes}")
        target = None
        for ime in imes:
            low = ime.lower()
            if "adbkeyboard" not in low and "uiautomator" not in low and "atx" not in low:
                target = ime
                break
        if not target and imes:
            target = imes[0]
        if target:
            self.shell("ime", "set", target)
            cur = self.shell("settings", "get", "secure", "default_input_method")
            print(f"[+] IME set to: {cur}")
            return True
        print("[-] System IME not found")
        return False

    def open_url(self, url):
        self.shell("am", "start", "-a", "android.intent.action.VIEW",
                   "-d", url, "-n", f"{CHROME_PKG}/.MainActivity")

    def close_app(self, pkg):
        self.shell("am", "force-stop", pkg)

    def kill_chrome(self):
        self.close_app(CHROME_PKG)

    def screenshot(self, path="screen.png"):
        self.shell("screencap", "-p", "/sdcard/s.png")
        self.run("pull", "/sdcard/s.png", path)
        print(f"[+] Screenshot saved: {path}")

    def launch_scrcpy(self):
        proc = subprocess.Popen([SCRCPY_PATH, "--window-title", f"Phone-{self.device}"])
        print(f"[+] scrcpy PID={proc.pid}")
        return proc

    @staticmethod
    def find_window(title):
        user32 = ctypes.windll.user32
        result = []

        def cb(hwnd, _):
            if user32.IsWindowVisible(hwnd):
                buf = ctypes.create_unicode_buffer(256)
                user32.GetWindowTextW(hwnd, buf, 256)
                if title in buf.value:
                    result.append(hwnd)
            return True

        user32.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)(cb), 0)
        return result[0] if result else None

    @staticmethod
    def close_window(hwnd):
        ctypes.windll.user32.PostMessageW(hwnd, 0x0010, 0, 0)


class UI:
    def __init__(self, adb):
        self.adb = adb

    def dump(self):
        self.adb.shell("uiautomator", "dump", "/sdcard/ui.xml")
        self.adb.run("pull", "/sdcard/ui.xml", "ui.xml")
        try:
            with open("ui.xml", encoding="utf-8") as f:
                return f.read()
        except:
            return ""

    def _bounds(self, node):
        m = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', node)
        if m:
            x1, y1, x2, y2 = map(int, m.groups())
            w, h = x2 - x1, y2 - y1
            if w < 5 or h < 5:
                return None
            return x1, y1, x2, y2, (x1 + x2) // 2, (y1 + y2) // 2, w, h
        return None

    def find(self, xml, **kw):
        partial = kw.pop("partial", False)
        conds = []
        for k, v in kw.items():
            if partial and k in ("text", "hint", "content-desc", "content_desc"):
                conds.append(("partial", k, v.lower()))
            else:
                conds.append(("exact", k, v))
        if not conds:
            return None
        for node in re.finditer(r'<node[^>]*>', xml):
            s = node.group(0)
            ok = True
            for kind, attr, val in conds:
                attr_norm = attr.replace("_", "-")
                m = re.search(f'{attr_norm}="([^"]*)"', s)
                if kind == "partial":
                    if not m or val not in m.group(1).lower():
                        ok = False
                        break
                else:
                    if not m or m.group(1) != val:
                        ok = False
                        break
            if ok:
                b = self._bounds(s)
                if b:
                    return b
        return None

    def tap(self, xml, **kw):
        e = self.find(xml, **kw)
        if e:
            x1, y1, x2, y2, cx, cy, w, h = e
            tx = cx + random.randint(-w // 4, w // 4)
            ty = cy + random.randint(-h // 4, h // 4)
            self.adb.shell("input", "tap", str(tx), str(ty))
            time.sleep(random.uniform(0.3, 0.6))
            return True
        return False

    def tap_xy(self, x, y):
        self.adb.shell("input", "tap", str(x), str(y))
        time.sleep(0.3)

    def type(self, text):
        esc = text.replace(" ", "%s")
        self.adb.shell("input", "text", esc)
        time.sleep(0.2)

    _KEYMAP = {
        'a': 29, 'b': 30, 'c': 31, 'd': 32, 'e': 33, 'f': 34, 'g': 35,
        'h': 36, 'i': 37, 'j': 38, 'k': 39, 'l': 40, 'm': 41, 'n': 42,
        'o': 43, 'p': 44, 'q': 45, 'r': 46, 's': 47, 't': 48, 'u': 49,
        'v': 50, 'w': 51, 'x': 52, 'y': 53, 'z': 54,
        '0': 7, '1': 8, '2': 9, '3': 10, '4': 11, '5': 12,
        '6': 13, '7': 14, '8': 15, '9': 16, '.': 56,
    }

    def type_keycode(self, text):
        for ch in text.lower():
            if ch in self._KEYMAP:
                self.adb.shell("input", "keyevent", str(self._KEYMAP[ch]))
                time.sleep(0.03)

    def type_digits(self, text):
        keymap = {'0': 7, '1': 8, '2': 9, '3': 10, '4': 11, '5': 12, '6': 13, '7': 14, '8': 15, '9': 16}
        for ch in text:
            if ch in keymap:
                self.adb.shell("input", "keyevent", str(keymap[ch]))
                time.sleep(0.03)

    def key(self, code):
        self.adb.shell("input", "keyevent", str(code))
        time.sleep(0.2)

    def clear_field_keycode(self):
        self.key(KEYCODE_MOVE_END)
        for _ in range(10):
            self.key(KEYCODE_DEL)
        time.sleep(0.1)

    def type_field(self, x, y, value, use_keycode=False, use_username=False):
        self.tap_xy(x, y)
        time.sleep(0.4)
        self.clear_field_keycode()
        if use_username:
            self.type_keycode(value)
        elif use_keycode:
            self.type_digits(value)
        else:
            self.type(value)
        print(f"[+] Typed: {value}")
        time.sleep(0.15)
        self.key(KEYCODE_BACK)
        time.sleep(0.2)

    def select_option(self, label_keys, option_text, fallback_xy, option_coords_dict=None, spinner_wait=4.0):
        x, y = fallback_xy
        xml = self.dump()
        for lk in label_keys:
            e = self.find(xml, text=lk, partial=True)
            if e:
                x, y = e[4], e[5]
                print(f"[+] Select '{lk}' found at ({x},{y})")
                break
        else:
            print(f"[!] Select '{label_keys}' not found, using fallback ({x},{y})")

        self.tap_xy(x, y)
        time.sleep(spinner_wait)

        xml = self.dump()
        e = self.find(xml, text=option_text, partial=True)
        if e:
            cx, cy = e[4], e[5]
            print(f"[+] Tapping '{option_text}' at ({cx},{cy})")
            self.tap_xy(cx, cy)
            time.sleep(0.5)
            return True

        if option_coords_dict and option_text in option_coords_dict:
            ox, oy = option_coords_dict[option_text]
            print(f"[+] Fallback: '{option_text}' at ({ox},{oy})")
            self.tap_xy(ox, oy)
            time.sleep(0.5)
            return True

        print(f"[-] Failed to select '{option_text}'")
        self.adb.screenshot(f"data/spinner_fail_{option_text}.png")
        self.key(KEYCODE_BACK)
        time.sleep(0.3)
        return False

    def click_next(self, x, y):
        xml = self.dump()
        if self.tap(xml, text="Next", partial=True):
            print("[+] Next (via dump)")
            return True
        if self.tap(xml, text="Далее", partial=True):
            print("[+] Next (via dump, RU)")
            return True
        self.tap_xy(x, y)
        print(f"[+] Next (coordinates {x},{y})")
        return True

    def wait_for_screen(self, texts, timeout=15):
        end = time.time() + timeout
        while time.time() < end:
            xml = self.dump()
            for t in texts:
                if t in xml:
                    print(f"[+] Screen detected: '{t}'")
                    return xml
            time.sleep(1)
        print(f"[-] Screen not found within {timeout}s")
        return None

    def skip_chrome_onboarding(self, max_steps=10):
        print("[.] Skipping Chrome onboarding...")
        xml = self.wait_for_screen([
            "Choose your search engine", "Use as default",
            "Accept and continue", "No thanks",
            "Continue as", "Set up Chrome",
            "Google", "@MAIL"
        ], timeout=10)
        if not xml:
            print("[!] Onboarding screen not appeared")
            return True
        for step in range(max_steps):
            xml = self.dump()
            if "Choose your search engine" in xml or "Use as default" in xml:
                print(f"[+] Step {step + 1}: Search engine screen")
                if self.tap(xml, text="Google", partial=False):
                    print(f"[+] Step {step + 1}: Selected Google")
                    time.sleep(0.5)
                if self.tap(xml, text="Use as default", partial=True):
                    print(f"[+] Step {step + 1}: Use as default")
                    time.sleep(1)
                    continue
                self.tap_xy(SEARCH_DEFAULT_BTN_X, SEARCH_DEFAULT_BTN_Y)
                time.sleep(1)
                continue
            if self.tap(xml, text="Continue without signing in", partial=True):
                print(f"[+] Step {step + 1}: Continue without sign-in")
                time.sleep(1)
                continue
            if self.tap(xml, text="Continue without", partial=True):
                print(f"[+] Step {step + 1}: Continue without")
                time.sleep(1)
                continue
            if self.tap(xml, text="Continue as", partial=True):
                print(f"[+] Step {step + 1}: Continue as")
                time.sleep(1)
                continue
            if self.tap(xml, text="No thanks", partial=True):
                print(f"[+] Step {step + 1}: No thanks")
                time.sleep(1)
                continue
            if self.tap(xml, text="Accept", partial=True):
                print(f"[+] Step {step + 1}: Accept")
                time.sleep(1)
                continue
            print(f"[+] Onboarding completed in {step} steps")
            return True
        print("[-] Failed to complete onboarding")
        return False

    def skip_account_screen(self):
        print("[.] Checking account screen...")
        xml = self.wait_for_screen([
            "Continue as", "Home User",
            "Set up Chrome", "Continue without"
        ], timeout=5)
        if not xml:
            print("[+] Account screen not appeared")
            return True
        print("[+] Account screen detected")
        clicked = False
        for text_var in ["Continue without signing in", "Continue without"]:
            if self.tap(xml, text=text_var, partial=True):
                print(f"[+] Clicked '{text_var}'")
                clicked = True
                time.sleep(1.5)
                break
        if not clicked:
            print("[+] Tapping coordinates")
            self.tap_xy(NO_SIGNIN_X, NO_SIGNIN_Y)
            time.sleep(1.5)
        xml = self.dump()
        if "Turn on" in xml or "Enable" in xml:
            if self.tap(xml, text="No thanks", partial=True):
                print("[+] No thanks")
            elif self.tap(xml, text="Not now", partial=True):
                print("[+] Not now")
            time.sleep(1)
        return True


class Isolation:
    def __init__(self, adb):
        self.adb = adb

    def new_advertising_id(self):
        aid = rand_adv_id()
        self.adb.shell("settings", "secure", "put", "advertising_id", aid)
        self.adb.shell("settings", "secure", "put", "limit_ad_tracking", "1")
        print(f"[+] Advertising ID set to: {aid[:12]}...")
        return aid

    def clear_chrome(self):
        self.adb.shell("pm", "clear", CHROME_PKG)
        time.sleep(1)
        print("[+] Chrome data cleared")

    def fresh_session(self, profile_name):
        self.clear_chrome()
        self.new_advertising_id()
        print(f"[+] New session initialized: {profile_name}")


class Proxy:
    def __init__(self, adb):
        self.adb = adb

    def set_wifi_proxy(self, host, port, user=None, password=None):
        if user and password:
            proxy_url = f"{user}:{password}@{host}:{port}"
        else:
            proxy_url = f"{host}:{port}"
        print(f"[+] Wi-Fi proxy set to: {proxy_url}")
        self.adb.shell("settings", "put", "global", "http_proxy", proxy_url)

    def clear_wifi_proxy(self):
        self.adb.shell("settings", "put", "global", "http_proxy", ":0")
        print("[+] Wi-Fi proxy cleared")


class SMS:
    def get_number(self):
        try:
            with httpx.Client(timeout=15) as c:
                text = c.get(SMS_API_URL, params={
                    "api_key": SMS_API_KEY,
                    "action": "getNumber",
                    "service": "go",
                    "country": "0"
                }).text.strip()
        except Exception as e:
            print(f"[-] SMS API error: {e}")
            return None, None
        if text.startswith("ACCESS_NUMBER:"):
            _, aid, phone = text.split(":")
            print(f"[+] SIM acquired: ID={aid}, +{phone}")
            return aid, phone
        print(f"[-] SIM error: {text}")
        return None, None

    def get_code(self, aid, timeout=180):
        start = time.time()
        while time.time() - start < timeout:
            try:
                with httpx.Client(timeout=15) as c:
                    text = c.get(SMS_API_URL, params={
                        "api_key": SMS_API_KEY,
                        "action": "getStatus",
                        "id": aid
                    }).text.strip()
            except:
                time.sleep(5)
                continue
            if text.startswith("STATUS_OK:"):
                return text.split(":")[1]
            if text in ["STATUS_CANCEL", "BAD_ACTION"]:
                return None
            time.sleep(5)
        return None

    def set_status(self, aid, status):
        try:
            with httpx.Client(timeout=15) as c:
                c.get(SMS_API_URL, params={
                    "api_key": SMS_API_KEY,
                    "action": "setStatus",
                    "status": status,
                    "id": aid
                })
        except:
            pass


class Store:
    def __init__(self):
        self.acc_file = os.path.join(DATA_DIR, "accounts.json")
        self.sim_file = os.path.join(DATA_DIR, "sims.json")

    def _load(self, path):
        return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []

    def _save(self, path, data):
        json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    def add_account(self, email, password, phone, sim_id, adv_id, proxy):
        data = self._load(self.acc_file)
        data.append({
            "email": email, "password": password, "phone": phone,
            "sim_id": sim_id, "advertising_id": adv_id, "proxy": proxy,
            "created": datetime.now().isoformat()
        })
        self._save(self.acc_file, data)
        print(f"[+] Account saved: {email}")

    def add_sim(self, sim_id, phone, country, status):
        data = self._load(self.sim_file)
        data.append({
            "sim_id": sim_id, "phone": phone, "country": country, "status": status,
            "time": datetime.now().isoformat()
        })
        self._save(self.sim_file, data)


class GmailScenario:
    def __init__(self, adb, ui, iso, proxy, sms, store):
        self.adb, self.ui, self.iso = adb, ui, iso
        self.proxy, self.sms, self.store = proxy, sms, store

    def run(self, profile_name):
        print(f"\n{'=' * 50}\n[SCENARIO] {profile_name}\n{'=' * 50}")

        adv_id = self.iso.fresh_session(profile_name)
        self.proxy.set_wifi_proxy(PROXY_HOST, PROXY_PORT, PROXY_USER, PROXY_PASS)
        self.adb.open_url(GOOGLE_URL)
        time.sleep(2)

        if not self.ui.skip_chrome_onboarding(max_steps=10):
            return None

        self.ui.skip_account_screen()

        print("[.] Waiting for name form...")
        loaded = False
        for i in range(30):
            xml = self.ui.dump()
            if "Enter your name" in xml or "First name" in xml:
                print(f"[+] Form loaded ({i + 1}s)")
                loaded = True
                break
            time.sleep(1)
        if not loaded:
            print("[-] Form did not load")
            return None

        first, last = rand_name()
        print(f"[+] Name: {first} {last}")
        self.ui.type_field(FIRST_NAME_X, FIRST_NAME_Y, first)
        self.ui.type_field(LAST_NAME_X, LAST_NAME_Y, last)
        self.ui.click_next(NEXT_NAME_X, NEXT_NAME_Y)
        time.sleep(1)

        xml = self.ui.dump()
        if "Month" in xml or "Birthday" in xml or "Basic information" in xml:
            print("[+] Basic information screen...")
            month = "September"
            self.ui.select_option(["Mo", "Month"], month, (MONTH_X, MONTH_Y), MONTH_OPTIONS)
            self.ui.type_field(DAY_X, DAY_Y, str(random.randint(1, 28)), use_keycode=True)
            self.ui.type_field(YEAR_X, YEAR_Y, str(random.randint(1988, 2002)), use_keycode=True)
            gender = random.choice(["Male", "Female"])
            self.ui.select_option(["Gender"], gender, (GENDER_X, GENDER_Y), GENDER_OPTIONS)
            self.ui.click_next(NEXT_BIRTH_X, NEXT_BIRTH_Y)
            time.sleep(2)

        xml = self.ui.dump()
        if "Create an email address" in xml and "Create your own" in xml:
            print("[+] Email options screen...")
            if self.ui.tap(xml, text="Create your own Gmail address", partial=True):
                print("[+] Selected 'Create your own Gmail address'")
            else:
                self.ui.tap_xy(CREATE_OWN_X, CREATE_OWN_Y)
            time.sleep(1)
            if self.ui.tap(xml, text="Next", partial=True):
                print("[+] Next (via dump)")
            else:
                self.ui.tap_xy(NEXT_EMAIL_SCREEN_X, NEXT_EMAIL_SCREEN_Y)
            time.sleep(2)

        xml = self.ui.dump()
        if "How you'll sign in" in xml or "Username" in xml or "Create a Gmail" in xml:
            print("[+] Username screen...")
            email = None
            for attempt in range(4):
                username = rand_username(first, last)
                print(f"[+] Username attempt {attempt + 1}: {username}")
                self.ui.type_field(USERNAME_X, USERNAME_Y, username, use_username=True)
                self.ui.click_next(NEXT_USERNAME_X, NEXT_USERNAME_Y)
                time.sleep(2)

                xml = self.ui.dump()
                if "That username is taken" in xml or "username is taken" in xml:
                    print(f"[!] Attempt {attempt + 1}: Taken")
                    self.ui.tap_xy(USERNAME_X, USERNAME_Y)
                    time.sleep(0.3)
                    self.ui.clear_field_keycode()
                    continue

                if "Password" in xml or "Create password" in xml or "Choose a password" in xml:
                    email = f"{username}@gmail.com"
                    print(f"[+] Accepted: {email}")
                    break

                email = f"{username}@gmail.com"
                print(f"[+] Transition successful, Username: {email}")
                break

            if not email:
                print("[-] Failed to find available username after 4 attempts")
                self.adb.screenshot(f"data/{profile_name}_username_taken.png")
                return None
        else:
            print("[-] Username screen not found")
            self.adb.screenshot(f"data/{profile_name}_no_username.png")
            return None

        # Password Screen
        print("[+] Password screen...")
        password = rand_password()
        print(f"[+] Password: {password}")
        self.ui.tap_xy(PASSWORD_X, PASSWORD_Y)
        time.sleep(0.5)
        self.ui.clear_field_keycode()
        self.ui.type_keycode(password)
        print(f"[+] Entered in Password: {password}")
        time.sleep(0.3)
        self.ui.key(KEYCODE_TAB)
        time.sleep(0.5)
        self.ui.clear_field_keycode()
        self.ui.type_keycode(password)
        print(f"[+] Entered in Confirm: {password}")
        time.sleep(0.3)
        self.ui.key(KEYCODE_BACK)
        time.sleep(0.5)
        self.ui.click_next(NEXT_PASSWORD_X, NEXT_PASSWORD_Y)
        time.sleep(3)

        xml = self.ui.dump()
        phone = None
        sim_id = None
        code = None
        if "Phone" in xml or "number" in xml or "verification" in xml.lower():
            print("[+] Phone verification...")
            sim_id, phone = self.sms.get_number()
            if sim_id:
                self.store.add_sim(sim_id, phone, "any", "active")
                self.ui.type_field(PHONE_X, PHONE_Y, phone.lstrip("+"), use_keycode=True)
                self.ui.click_next(NEXT_PHONE_X, NEXT_PHONE_Y)
                time.sleep(2)
                code = self.sms.get_code(sim_id)
                if code:
                    self.sms.set_status(sim_id, 3)
                    print(f"[+] Code received: {code}")
                    self.ui.type_field(PHONE_X, PHONE_Y, code, use_keycode=True)
                    self.ui.click_next(NEXT_PHONE_X, NEXT_PHONE_Y)
                    time.sleep(2)
        else:
            print("[!] Phone verification not requested")
            input(">>> Press Enter after manual resolution <<<\n")

        xml = self.ui.dump()
        success = "myaccount" in xml.lower() or "Welcome" in xml or "Manage" in xml
        self.adb.screenshot(f"data/{profile_name}_final.png")
        if success:
            self.store.add_account(email, password, phone, sim_id, adv_id, f"{PROXY_HOST}:{PROXY_PORT}")
            print(f"\n[+] SUCCESS: {email}")
            return email
        print("\n[-] Account creation failed")
        self.adb.screenshot(f"data/{profile_name}_fail.png")
        return None


def main():
    adb = ADB()
    if not adb.connect():
        return

    adb.switch_to_system_ime()

    ui = UI(adb)
    iso = Isolation(adb)
    proxy = Proxy(adb)
    sms = SMS()
    store = Store()

    scrcpy = adb.launch_scrcpy()
    time.sleep(1)

    scenario = GmailScenario(adb, ui, iso, proxy, sms, store)
    try:
        for i in range(1, 4):
            profile = f"acct_{i}_{int(time.time())}"
            scenario.run(profile)
            time.sleep(random.uniform(60, 120))
    finally:
        adb.kill_chrome()
        proxy.clear_wifi_proxy()
        hwnd = ADB.find_window(f"Phone-{adb.device}")
        if hwnd:
            ADB.close_window(hwnd)
        scrcpy.terminate()


if __name__ == "__main__":
    main()
