import io
import subprocess
import webbrowser
import os
import ctypes
import re
import urllib.parse
import time
import psutil

import speech_recognition as sr
from faster_whisper import WhisperModel
from voice.speaker import JarvisVoice
from ollama import chat
import screen_brightness_control as sbc

from selenium import webdriver
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.common.by import By

from memory import (
    remember,
    recall,
    forget,
    get_all_memory,
    clear_memory,
    has_memory
)

from browser import (
    handle_browser_command
)

from files import (
    handle_file_command
)


# =========================================================
# SETTINGS
# =========================================================

COMMAND_TIMEOUT = 8
COMMAND_PHRASE_TIME_LIMIT = 30


# =========================================================
# START JARVIS
# =========================================================

print("\nStarting JARVIS...")


# =========================================================
# WHISPER
# =========================================================

print("Loading speech recognition...")

whisper = WhisperModel(
    "small.en",
    device="cpu",
    compute_type="int8"
)

print("Whisper ready.")


# =========================================================
# JARVIS VOICE
# =========================================================

print("Loading JARVIS voice...")

jarvis_voice = JarvisVoice()

print("JARVIS voice ready.")


# =========================================================
# MICROPHONE
# =========================================================

recognizer = sr.Recognizer()

recognizer.pause_threshold = 1.2
recognizer.phrase_threshold = 0.35
recognizer.non_speaking_duration = 0.6
recognizer.dynamic_energy_threshold = True
recognizer.energy_threshold = 300


# =========================================================
# MICROSOFT EDGE
# =========================================================

edge_driver = None


def get_edge_driver():

    global edge_driver

    if edge_driver is not None:

        try:
            edge_driver.current_url
            return edge_driver

        except:
            edge_driver = None

    options = EdgeOptions()

    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-infobars")
    options.add_argument(
        "--autoplay-policy=no-user-gesture-required"
    )

    edge_driver = webdriver.Edge(
        options=options
    )

    return edge_driver


# =========================================================
# CLEAN COMMAND
# =========================================================

def clean_command(text):

    text = text.lower().strip()

    text = re.sub(
        r"\bjarvis\b",
        "",
        text
    )

    text = re.sub(
        r"[,.!?]",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# =========================================================
# TRANSCRIBE AUDIO
# =========================================================

def transcribe_audio(audio):

    try:

        wav_data = audio.get_wav_data()

        audio_file = io.BytesIO(
            wav_data
        )

        audio_file.seek(0)

        segments, info = whisper.transcribe(

            audio_file,

            beam_size=3,

            vad_filter=True,

            vad_parameters={
                "min_silence_duration_ms": 500
            },

            condition_on_previous_text=False
        )

        text = ""

        for segment in segments:
            text += segment.text

        return text.strip()

    except Exception as e:

        print(
            "Whisper error:",
            e
        )

        return ""


# =========================================================
# LISTEN
# =========================================================

def listen_for_command():

    try:

        with sr.Microphone() as source:

            print(
                "\nListening..."
            )

            audio = recognizer.listen(

                source,

                timeout=COMMAND_TIMEOUT,

                phrase_time_limit=COMMAND_PHRASE_TIME_LIMIT
            )

        print(
            "Processing speech..."
        )

        return transcribe_audio(
            audio
        )

    except sr.WaitTimeoutError:

        return ""

    except Exception as e:

        print(
            "Listening error:",
            e
        )

        return ""


# =========================================================
# MEDIA KEYS
# =========================================================

def media_key(key):

    ctypes.windll.user32.keybd_event(
        key,
        0,
        0,
        0
    )

    ctypes.windll.user32.keybd_event(
        key,
        0,
        2,
        0
    )


# =========================================================
# APPLICATION DEFINITIONS
# =========================================================

APP_CONFIG = {

    "chrome": {
        "processes": ["chrome.exe"],
        "launch": [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
        ]
    },

    "google chrome": {
        "processes": ["chrome.exe"],
        "launch": [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
        ]
    },

    "edge": {
        "processes": ["msedge.exe"],
        "launch": []
    },

    "microsoft edge": {
        "processes": ["msedge.exe"],
        "launch": []
    },

    "notepad": {
        "processes": ["notepad.exe"],
        "launch": []
    },

    "calculator": {
        "processes": [
            "CalculatorApp.exe",
            "calc.exe"
        ],
        "launch": []
    },

    "calc": {
        "processes": [
            "CalculatorApp.exe",
            "calc.exe"
        ],
        "launch": []
    },

    "vs code": {
        "processes": ["Code.exe"],
        "launch": []
    },

    "visual studio code": {
        "processes": ["Code.exe"],
        "launch": []
    },

    "vscode": {
        "processes": ["Code.exe"],
        "launch": []
    },

    "telegram": {
        "processes": ["Telegram.exe"],
        "launch": []
    },

    "whatsapp": {
        "processes": ["WhatsApp.exe"],
        "launch": []
    },

    "notion": {
        "processes": ["Notion.exe"],
        "launch": []
    },

    "audacity": {
        "processes": ["audacity.exe"],
        "launch": []
    },

    "davinci resolve": {
        "processes": ["Resolve.exe"],
        "launch": [
            r"D:\da vinci\Resolve.exe"
        ]
    },

    "davinci": {
        "processes": ["Resolve.exe"],
        "launch": [
            r"D:\da vinci\Resolve.exe"
        ]
    },

    "after effects": {
        "processes": ["AfterFX.exe"],
        "launch": [
            r"D:\after effects installation files\Adobe After Effects 2024\Support Files\AfterFX.exe"
        ]
    },

    "photoshop": {
        "processes": ["Photoshop.exe"],
        "launch": [
            r"D:\photoshop\Adobe Photoshop 2024\Photoshop.exe"
        ]
    },

    "premiere pro": {
        "processes": ["Adobe Premiere Pro.exe"],
        "launch": [
            r"D:\premiere pro out\Adobe Premiere Pro 2024\Adobe Premiere Pro.exe"
        ]
    },

    "lightroom": {
        "processes": ["Lightroom.exe"],
        "launch": [
            r"D:\Lightroom\Adobe Lightroom Classic\Lightroom.exe"
        ]
    },

    "cinema 4d": {
        "processes": ["Cinema 4D.exe"],
        "launch": []
    },

    "winrar": {
        "processes": ["WinRAR.exe"],
        "launch": []
    },

    "ollama": {
        "processes": [
            "ollama.exe",
            "ollama app.exe"
        ],
        "launch": []
    },

    "spotify": {
        "processes": ["Spotify.exe"],
        "launch": []
    },

    "teams": {
        "processes": [
            "ms-teams.exe",
            "Teams.exe"
        ],
        "launch": []
    }
}


# =========================================================
# APPLICATION NAME NORMALIZATION
# =========================================================

def normalize_app_name(name):

    name = name.lower().strip()

    name = re.sub(
        r"\b(the|application|app|program|software)\b",
        "",
        name
    )

    name = re.sub(
        r"\s+",
        " ",
        name
    ).strip()

    aliases = {

        "google": "chrome",
        "google chrome": "chrome",

        "microsoft edge": "edge",
        "edge browser": "edge",

        "visual studio": "vs code",
        "visual studio code": "vs code",
        "vscode": "vs code",

        "adobe photoshop": "photoshop",

        "adobe premiere": "premiere pro",
        "adobe premiere pro": "premiere pro",
        "premiere": "premiere pro",

        "adobe after effects": "after effects",
        "aftereffect": "after effects",
        "aftereffects": "after effects",

        "davinci": "davinci resolve",
        "resolve": "davinci resolve",

        "lightroom classic": "lightroom",
        "adobe lightroom": "lightroom"

    }

    return aliases.get(
        name,
        name
    )


# =========================================================
# FIND APPLICATION
# =========================================================

def find_app_config(app_name):

    app_name = normalize_app_name(
        app_name
    )

    if app_name in APP_CONFIG:

        return (
            app_name,
            APP_CONFIG[app_name]
        )

    for name, config in APP_CONFIG.items():

        if (
            app_name in name
            or
            name in app_name
        ):

            return (
                name,
                config
            )

    return None, None


# =========================================================
# OPEN APPLICATION
# =========================================================

def open_application(app_name):

    name, config = find_app_config(
        app_name
    )

    if not config:

        print(
            f"Application not configured: {app_name}"
        )

        return False

    for path in config["launch"]:

        if os.path.exists(path):

            try:

                subprocess.Popen(
                    path
                )

                print(
                    f"Opened {name}"
                )

                return True

            except Exception as e:

                print(
                    "Launch error:",
                    e
                )

    if name == "chrome":

        try:
            subprocess.Popen(
                "chrome.exe"
            )
            return True
        except:
            pass

    if name == "edge":

        try:
            subprocess.Popen(
                "msedge.exe"
            )
            return True
        except:
            pass

    if name == "notepad":

        try:
            subprocess.Popen(
                "notepad.exe"
            )
            return True
        except:
            pass

    if name == "calculator":

        try:
            subprocess.Popen(
                "calc.exe"
            )
            return True
        except:
            pass

    if name == "vs code":

        try:
            subprocess.Popen(
                "code"
            )
            return True
        except:
            pass

    if name == "telegram":

        try:
            os.startfile(
                "telegram:"
            )
            return True
        except:
            pass

    if name == "whatsapp":

        try:
            os.startfile(
                "whatsapp:"
            )
            return True
        except:
            pass

    if name == "notion":

        try:
            os.startfile(
                "notion:"
            )
            return True
        except:
            pass

    print(
        f"Could not launch {name}"
    )

    return False


# =========================================================
# CLOSE APPLICATION
# =========================================================

def close_application(app_name):

    name, config = find_app_config(
        app_name
    )

    if not config:
        return False

    process_names = [
        p.lower()
        for p in config["processes"]
    ]

    closed = False

    for process in psutil.process_iter(
        ["pid", "name"]
    ):

        try:

            process_name = process.info["name"]

            if not process_name:
                continue

            if process_name.lower() in process_names:

                print(
                    f"Closing {process_name} "
                    f"(PID {process.info['pid']})"
                )

                process.terminate()

                try:
                    process.wait(
                        timeout=3
                    )

                except psutil.TimeoutExpired:

                    process.kill()

                closed = True

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):

            continue

    return closed


# =========================================================
# RESTART APPLICATION
# =========================================================

def restart_application(app_name):

    name = normalize_app_name(
        app_name
    )

    close_application(
        name
    )

    time.sleep(1)

    return open_application(
        name
    )


# =========================================================
# WINDOWS CONTROL
# =========================================================

user32 = ctypes.windll.user32

EnumWindows = user32.EnumWindows

EnumWindowsProc = ctypes.WINFUNCTYPE(
    ctypes.c_bool,
    ctypes.c_void_p,
    ctypes.c_void_p
)

IsWindowVisible = user32.IsWindowVisible
GetWindowTextLengthW = user32.GetWindowTextLengthW
GetWindowTextW = user32.GetWindowTextW
ShowWindow = user32.ShowWindow
SetForegroundWindow = user32.SetForegroundWindow

SW_MINIMIZE = 6
SW_MAXIMIZE = 3
SW_RESTORE = 9


def get_window_titles():

    windows = []

    def callback(hwnd, lParam):

        if IsWindowVisible(hwnd):

            length = GetWindowTextLengthW(
                hwnd
            )

            if length > 0:

                buffer = ctypes.create_unicode_buffer(
                    length + 1
                )

                GetWindowTextW(
                    hwnd,
                    buffer,
                    length + 1
                )

                title = buffer.value.strip()

                if title:

                    windows.append(
                        (
                            hwnd,
                            title
                        )
                    )

        return True

    EnumWindows(
        EnumWindowsProc(callback),
        0
    )

    return windows


# =========================================================
# FIND APPLICATION WINDOW
# =========================================================

def find_application_window(app_name):

    app_name = normalize_app_name(
        app_name
    )

    keywords = {

        "chrome": ["chrome"],
        "edge": ["edge"],
        "notepad": ["notepad"],
        "calculator": ["calculator"],

        "vs code": [
            "visual studio code",
            "vs code"
        ],

        "photoshop": ["photoshop"],
        "premiere pro": ["premiere pro"],
        "after effects": ["after effects"],
        "lightroom": ["lightroom"],
        "davinci resolve": ["davinci resolve"],
        "telegram": ["telegram"],
        "whatsapp": ["whatsapp"],
        "notion": ["notion"],
        "audacity": ["audacity"],
        "cinema 4d": ["cinema 4d"],
        "winrar": ["winrar"]

    }

    search_words = keywords.get(
        app_name,
        [app_name]
    )

    windows = get_window_titles()

    for hwnd, title in windows:

        title_lower = title.lower()

        for word in search_words:

            if word in title_lower:

                return hwnd, title

    return None, None


# =========================================================
# WINDOW COMMANDS
# =========================================================

def minimize_application(app_name):

    hwnd, title = find_application_window(
        app_name
    )

    if hwnd:

        ShowWindow(
            hwnd,
            SW_MINIMIZE
        )

        return True

    return False


def maximize_application(app_name):

    hwnd, title = find_application_window(
        app_name
    )

    if hwnd:

        ShowWindow(
            hwnd,
            SW_MAXIMIZE
        )

        return True

    return False


def restore_application(app_name):

    hwnd, title = find_application_window(
        app_name
    )

    if hwnd:

        ShowWindow(
            hwnd,
            SW_RESTORE
        )

        SetForegroundWindow(
            hwnd
        )

        return True

    return False


def switch_to_application(app_name):

    hwnd, title = find_application_window(
        app_name
    )

    if hwnd:

        ShowWindow(
            hwnd,
            SW_RESTORE
        )

        SetForegroundWindow(
            hwnd
        )

        return True

    return False


# =========================================================
# BASIC APPLICATIONS
# =========================================================

def open_youtube():

    webbrowser.open(
        "https://www.youtube.com"
    )


# =========================================================
# YOUTUBE MUSIC
# =========================================================

def play_youtube(query):

    try:

        print(
            f"\nJARVIS: Playing {query} on YouTube..."
        )

        driver = get_edge_driver()

        encoded = urllib.parse.quote_plus(
            query
        )

        search_url = (
            "https://www.youtube.com/results?search_query="
            + encoded
        )

        driver.get(
            search_url
        )

        valid_links = []

        for _ in range(40):

            links = driver.find_elements(
                By.CSS_SELECTOR,
                "a#video-title"
            )

            valid_links = []

            for link in links:

                try:

                    href = link.get_attribute(
                        "href"
                    )

                    title = link.get_attribute(
                        "title"
                    )

                    if (
                        href
                        and
                        "/watch?v=" in href
                    ):

                        valid_links.append(
                            (
                                href,
                                title
                            )
                        )

                except:
                    continue

            if valid_links:
                break

            time.sleep(
                0.15
            )

        if not valid_links:

            return False

        driver.get(
            valid_links[0][0]
        )

        for _ in range(40):

            try:

                video_exists = driver.execute_script(
                    """
                    return document.querySelector('video') !== null;
                    """
                )

                if video_exists:
                    break

            except:
                pass

            time.sleep(
                0.15
            )

        try:

            driver.execute_script(
                """
                const video =
                    document.querySelector('video');

                if (video) {
                    video.muted = false;
                    video.volume = 1.0;
                    video.play();
                }
                """
            )

        except:
            pass

        try:

            play_button = driver.find_element(
                By.CSS_SELECTOR,
                ".ytp-play-button"
            )

            aria_label = play_button.get_attribute(
                "aria-label"
            )

            if (
                aria_label
                and
                "Play" in aria_label
            ):

                play_button.click()

        except:
            pass

        return True

    except Exception as e:

        print(
            "\nYouTube / Edge error:",
            e
        )

        return False


# =========================================================
# VOLUME
# =========================================================

def volume_up():

    for _ in range(5):
        media_key(0xAF)


def volume_down():

    for _ in range(5):
        media_key(0xAE)


def mute_volume():

    media_key(0xAD)


def set_volume(percent):

    percent = max(
        0,
        min(
            100,
            int(percent)
        )
    )

    for _ in range(50):
        media_key(0xAE)

    steps = round(
        percent / 2
    )

    for _ in range(steps):
        media_key(0xAF)


# =========================================================
# BRIGHTNESS
# =========================================================

def brightness_up():

    try:

        current = sbc.get_brightness(
            display=0
        )

        if isinstance(
            current,
            list
        ):

            current = current[0]

        sbc.set_brightness(
            min(
                100,
                int(current) + 10
            )
        )

        return True

    except Exception as e:

        print(
            "Brightness error:",
            e
        )

        return False


def brightness_down():

    try:

        current = sbc.get_brightness(
            display=0
        )

        if isinstance(
            current,
            list
        ):

            current = current[0]

        sbc.set_brightness(
            max(
                0,
                int(current) - 10
            )
        )

        return True

    except Exception as e:

        print(
            "Brightness error:",
            e
        )

        return False


def set_brightness(percent):

    try:

        sbc.set_brightness(
            max(
                0,
                min(
                    100,
                    int(percent)
                )
            )
        )

        return True

    except Exception as e:

        print(
            "Brightness error:",
            e
        )

        return False


# =========================================================
# SYSTEM MONITORING
# =========================================================

def get_cpu_usage():

    return psutil.cpu_percent(
        interval=0.5
    )


def get_ram_info():

    memory = psutil.virtual_memory()

    return {
        "total": memory.total / (1024 ** 3),
        "used": memory.used / (1024 ** 3),
        "available": memory.available / (1024 ** 3),
        "percent": memory.percent
    }


def get_disk_info():

    disk = psutil.disk_usage(
        "C:\\"
    )

    return {
        "total": disk.total / (1024 ** 3),
        "used": disk.used / (1024 ** 3),
        "free": disk.free / (1024 ** 3),
        "percent": disk.percent
    }


def get_battery_info():

    battery = psutil.sensors_battery()

    if battery is None:
        return None

    return {
        "percent": battery.percent,
        "plugged": battery.power_plugged
    }


def get_gpu_info():

    try:

        result = subprocess.run(

            [
                "nvidia-smi",

                "--query-gpu="
                "name,"
                "utilization.gpu,"
                "memory.total,"
                "memory.used,"
                "memory.free,"
                "temperature.gpu",

                "--format=csv,noheader,nounits"
            ],

            capture_output=True,

            text=True,

            timeout=5
        )

        if result.returncode != 0:

            return None

        line = result.stdout.strip()

        if not line:

            return None

        parts = [
            x.strip()
            for x in line.split(",")
        ]

        if len(parts) < 6:

            return None

        return {

            "name": parts[0],

            "usage": float(parts[1]),

            "total_vram": float(parts[2]),

            "used_vram": float(parts[3]),

            "free_vram": float(parts[4]),

            "temperature": float(parts[5])
        }

    except:

        return None


# =========================================================
# SYSTEM SUMMARY
# =========================================================

def system_summary():

    cpu = get_cpu_usage()
    ram = get_ram_info()
    disk = get_disk_info()
    battery = get_battery_info()
    gpu = get_gpu_info()

    print(
        "\n========== SYSTEM STATUS =========="
    )

    print(
        f"CPU Usage: {cpu:.1f}%"
    )

    print(
        f"RAM: "
        f"{ram['used']:.1f} GB / "
        f"{ram['total']:.1f} GB "
        f"({ram['percent']:.1f}%)"
    )

    print(
        f"RAM Available: "
        f"{ram['available']:.1f} GB"
    )

    print(
        f"C Drive: "
        f"{disk['used']:.1f} GB / "
        f"{disk['total']:.1f} GB "
        f"({disk['percent']:.1f}%)"
    )

    if battery:

        charging = (
            "charging"
            if battery["plugged"]
            else "not charging"
        )

        print(
            f"Battery: "
            f"{battery['percent']:.0f}% "
            f"({charging})"
        )

    else:

        print(
            "Battery: Not detected"
        )

    if gpu:

        print(
            f"GPU: {gpu['name']}"
        )

        print(
            f"GPU Usage: "
            f"{gpu['usage']:.1f}%"
        )

        print(
            f"GPU VRAM: "
            f"{gpu['used_vram']:.0f} MB / "
            f"{gpu['total_vram']:.0f} MB"
        )

        print(
            f"GPU Temperature: "
            f"{gpu['temperature']:.0f}°C"
        )

    print(
        "===================================\n"
    )


# =========================================================
# SYSTEM RESPONSE
# =========================================================

def system_status_response():

    cpu = get_cpu_usage()
    ram = get_ram_info()
    disk = get_disk_info()
    battery = get_battery_info()
    gpu = get_gpu_info()

    response = (

        f"CPU usage is {cpu:.0f} percent. "

        f"RAM usage is "
        f"{ram['percent']:.0f} percent, "

        f"with "
        f"{ram['available']:.1f} gigabytes available. "

        f"Your C drive has "
        f"{disk['free']:.1f} gigabytes free."
    )

    if gpu:

        response += (

            f" GPU usage is "
            f"{gpu['usage']:.0f} percent, "

            f"with "
            f"{gpu['used_vram']:.0f} megabytes "
            f"of VRAM in use. "

            f"GPU temperature is "
            f"{gpu['temperature']:.0f} degrees."
        )

    if battery:

        if battery["plugged"]:

            response += (
                f" Battery is at "
                f"{battery['percent']:.0f} percent "
                f"and the laptop is charging."
            )

        else:

            response += (
                f" Battery is at "
                f"{battery['percent']:.0f} percent."
            )

    return response


# =========================================================
# SYSTEM COMMAND
# =========================================================

def handle_system_command(command):

    if any(
        phrase in command
        for phrase in [

            "system status",
            "system information",
            "system info",
            "computer status",
            "computer information",
            "computer info",
            "laptop status",
            "laptop information",
            "how is my system",
            "how is my laptop"

        ]
    ):

        system_summary()

        return (
            "system",
            system_status_response()
        )

    if (
        "cpu usage" in command
        or
        "processor usage" in command
        or
        "how much cpu" in command
        or
        "cpu utilization" in command
    ):

        cpu = get_cpu_usage()

        return (
            "cpu",
            f"CPU usage is {cpu:.0f} percent, sir."
        )

    if (
        "ram usage" in command
        or
        "memory usage" in command
        or
        "how much ram" in command
        or
        "how much memory" in command
        or
        "ram am i using" in command
    ):

        ram = get_ram_info()

        return (
            "ram",
            f"You are using "
            f"{ram['percent']:.0f} percent of your RAM, "
            f"with "
            f"{ram['available']:.1f} gigabytes available."
        )

    if (
        "gpu usage" in command
        or
        "graphics usage" in command
        or
        "gpu memory" in command
        or
        "gpu vram" in command
        or
        "how much gpu" in command
    ):

        gpu = get_gpu_info()

        if gpu:

            return (
                "gpu",
                f"GPU usage is "
                f"{gpu['usage']:.0f} percent. "
                f"You are using "
                f"{gpu['used_vram']:.0f} megabytes "
                f"of VRAM, and the GPU temperature "
                f"is {gpu['temperature']:.0f} degrees."
            )

        return (
            "gpu",
            "I couldn't retrieve the GPU information, sir."
        )

    if (
        "storage" in command
        or
        "disk space" in command
        or
        "hard drive space" in command
        or
        "how much space" in command
        or
        "how much storage" in command
    ):

        disk = get_disk_info()

        return (
            "storage",
            f"Your C drive has "
            f"{disk['free']:.1f} gigabytes free."
        )

    if (
        "battery" in command
        or
        "battery percentage" in command
        or
        "battery level" in command
        or
        "how much battery" in command
    ):

        battery = get_battery_info()

        if battery:

            if battery["plugged"]:

                return (
                    "battery",
                    f"Battery is at "
                    f"{battery['percent']:.0f} percent "
                    f"and the laptop is charging."
                )

            return (
                "battery",
                f"Battery is at "
                f"{battery['percent']:.0f} percent."
            )

        return (
            "battery",
            "I couldn't detect the battery information, sir."
        )

    if (
        "gpu temperature" in command
        or
        "graphics temperature" in command
        or
        "graphics card temperature" in command
    ):

        gpu = get_gpu_info()

        if gpu:

            return (
                "temperature",
                f"Your GPU temperature is "
                f"{gpu['temperature']:.0f} degrees Celsius."
            )

        return (
            "temperature",
            "I couldn't retrieve the GPU temperature."
        )

    return None


# =========================================================
# MEMORY HELPERS
# =========================================================

def normalize_memory_key(key):

    key = key.lower().strip()

    key = re.sub(
        r"[,.!?]",
        "",
        key
    )

    key = re.sub(
        r"\s+",
        " ",
        key
    )

    key = re.sub(
        r"^(my|the)\s+",
        "",
        key
    )

    return key.strip()


def clean_memory_value(value):

    value = value.strip()

    value = re.sub(
        r"[,.!?]+$",
        "",
        value
    )

    value = re.sub(
        r"\s+",
        " ",
        value
    )

    return value.strip()


# =========================================================
# REMEMBER
# =========================================================

def handle_remember_command(command):

    normal_patterns = [

        r"^remember that my (.+?) is (.+)$",

        r"^remember my (.+?) is (.+)$",

        r"^please remember that my (.+?) is (.+)$",

        r"^please remember my (.+?) is (.+)$",

        r"^to remember that my (.+?) is (.+)$",

        r"^i want you to remember that my (.+?) is (.+)$",

        r"^remember that my (.+?) are (.+)$",

        r"^remember my (.+?) are (.+)$"
    ]

    for pattern in normal_patterns:

        match = re.match(
            pattern,
            command
        )

        if match:

            key = normalize_memory_key(
                match.group(1)
            )

            value = clean_memory_value(
                match.group(2)
            )

            if key and value:

                remember(
                    key,
                    value
                )

                return (
                    "memory",
                    f"I'll remember that your "
                    f"{key} is {value}, sir."
                )


    reverse_patterns = [

        r"^remember that (.+?) is my (.+)$",

        r"^remember (.+?) is my (.+)$",

        r"^please remember that (.+?) is my (.+)$",

        r"^please remember (.+?) is my (.+)$",

        r"^to remember that (.+?) is my (.+)$"
    ]

    for pattern in reverse_patterns:

        match = re.match(
            pattern,
            command
        )

        if match:

            value = clean_memory_value(
                match.group(1)
            )

            key = normalize_memory_key(
                match.group(2)
            )

            if key and value:

                remember(
                    key,
                    value
                )

                return (
                    "memory",
                    f"I'll remember that your "
                    f"{key} is {value}, sir."
                )


    direct_patterns = [

        r"^my (.+?) is (.+)$",

        r"^my (.+?) are (.+)$"
    ]

    for pattern in direct_patterns:

        match = re.match(
            pattern,
            command
        )

        if match:

            key = normalize_memory_key(
                match.group(1)
            )

            value = clean_memory_value(
                match.group(2)
            )

            if key and value:

                remember(
                    key,
                    value
                )

                return (
                    "memory",
                    f"I'll remember that your "
                    f"{key} is {value}, sir."
                )

    return None


# =========================================================
# RECALL
# =========================================================

def handle_recall_command(command):

    patterns = [

        r"^what is my (.+)$",

        r"^what's my (.+)$",

        r"^what was my (.+)$",

        r"^tell me my (.+)$",

        r"^tell me what my (.+) is$",

        r"^do you remember my (.+)$",

        r"^what do you remember about my (.+)$"
    ]

    for pattern in patterns:

        match = re.match(
            pattern,
            command
        )

        if not match:

            continue

        key = normalize_memory_key(
            match.group(1)
        )

        key = re.sub(
            r"\s+is$",
            "",
            key
        )

        value = recall(
            key
        )

        if value is not None:

            return (
                "memory",
                f"Your {key} is {value}, sir."
            )

        return (
            "memory",
            f"I don't have your "
            f"{key} stored in memory, sir."
        )

    return None


# =========================================================
# FORGET
# =========================================================

def handle_forget_command(command):

    patterns = [

        r"^forget my (.+)$",

        r"^forget (.+)$",

        r"^delete my (.+) from memory$",

        r"^remove my (.+) from memory$"
    ]

    for pattern in patterns:

        match = re.match(
            pattern,
            command
        )

        if not match:

            continue

        key = normalize_memory_key(
            match.group(1)
        )

        if forget(
            key
        ):

            return (
                "memory",
                f"I've forgotten your "
                f"{key}, sir."
            )

        return (
            "memory",
            f"I don't have your "
            f"{key} stored in memory, sir."
        )

    return None


# =========================================================
# SHOW MEMORY
# =========================================================

def handle_show_memory_command(command):

    if command in [

        "show my memory",
        "show memory",
        "what do you remember",
        "what do you remember about me",
        "list my memories",
        "show everything you remember"

    ]:

        memory = get_all_memory()

        if not memory:

            return (
                "memory",
                "I don't have anything stored in memory yet, sir."
            )

        items = []

        for key, value in memory.items():

            items.append(
                f"{key} is {value}"
            )

        return (
            "memory",
            "I remember: "
            +
            ", ".join(items)
            +
            ", sir."
        )

    return None


# =========================================================
# CLEAR MEMORY
# =========================================================

def handle_clear_memory_command(command):

    if command in [

        "clear memory",
        "clear all memory",
        "delete all memory",
        "forget everything",
        "forget everything you know about me"

    ]:

        clear_memory()

        return (
            "memory",
            "All stored memory has been cleared, sir."
        )

    return None


# =========================================================
# MASTER MEMORY HANDLER
# =========================================================

def handle_memory_command(command):

    result = handle_remember_command(
        command
    )

    if result:
        return result

    result = handle_recall_command(
        command
    )

    if result:
        return result

    result = handle_forget_command(
        command
    )

    if result:
        return result

    result = handle_show_memory_command(
        command
    )

    if result:
        return result

    result = handle_clear_memory_command(
        command
    )

    if result:
        return result

    return None


# =========================================================
# MUSIC
# =========================================================

def get_music_request(command):

    patterns = [

        r"^play\s+(.+)$",

        r"^listen to\s+(.+)$",

        r"^put on\s+(.+)$"
    ]

    for pattern in patterns:

        match = re.match(
            pattern,
            command
        )

        if match:

            return match.group(
                1
            ).strip()

    return None


# =========================================================
# SPLIT COMMANDS
# =========================================================

def split_commands(text):

    command = clean_command(
        text
    )

    parts = re.split(
        r"\s+(?:and then|then)\s+",
        command
    )

    final_parts = []

    for part in parts:

        part = part.strip()

        if not part:
            continue

        if (
            part.startswith("play ")
            or
            part.startswith("listen to ")
            or
            part.startswith("put on ")
            or
            part.startswith("remember ")
            or
            part.startswith("remember that ")
            or
            part.startswith("please remember ")
            or
            part.startswith("to remember ")
        ):

            final_parts.append(
                part
            )

            continue

        sub_parts = re.split(
            r"\s+and\s+",
            part
        )

        for sub_part in sub_parts:

            sub_part = sub_part.strip()

            if sub_part:

                final_parts.append(
                    sub_part
                )

    return final_parts


# =========================================================
# APPLICATION COMMANDS
# =========================================================

def handle_application_command(command):

    # RESTART

    match = re.match(
        r"^(?:restart|relaunch)\s+(?:the\s+)?(.+)$",
        command
    )

    if match:

        app_name = match.group(
            1
        ).strip()

        if restart_application(
            app_name
        ):

            return (
                "application",
                f"{normalize_app_name(app_name).title()} "
                f"has been restarted, sir."
            )

        return (
            "application",
            f"I couldn't restart "
            f"{app_name.title()}, sir."
        )


    # CLOSE

    match = re.match(
        r"^(?:close|quit|terminate|stop)\s+(?:the\s+)?(.+)$",
        command
    )

    if match:

        app_name = match.group(
            1
        ).strip()

        app_name = re.sub(
            r"\b(application|app|program|software)\b",
            "",
            app_name
        ).strip()

        if app_name in [
            "jarvis",
            "yourself"
        ]:

            return (
                "application",
                "I can't close myself, sir."
            )

        if close_application(
            app_name
        ):

            return (
                "application",
                f"{normalize_app_name(app_name).title()} "
                f"has been closed, sir."
            )

        return (
            "application",
            f"I couldn't find "
            f"{app_name.title()} running, sir."
        )


    # MINIMIZE

    match = re.match(
        r"^(?:minimize|minimise)\s+(?:the\s+)?(.+)$",
        command
    )

    if match:

        app_name = match.group(
            1
        ).strip()

        if minimize_application(
            app_name
        ):

            return (
                "application",
                f"{normalize_app_name(app_name).title()} "
                f"has been minimized, sir."
            )

        return (
            "application",
            f"I couldn't find "
            f"{app_name.title()} on the screen, sir."
        )


    # MAXIMIZE

    match = re.match(
        r"^maximize\s+(?:the\s+)?(.+)$",
        command
    )

    if match:

        app_name = match.group(
            1
        ).strip()

        if maximize_application(
            app_name
        ):

            return (
                "application",
                f"{normalize_app_name(app_name).title()} "
                f"has been maximized, sir."
            )

        return (
            "application",
            f"I couldn't find "
            f"{app_name.title()} on the screen, sir."
        )


    # RESTORE

    match = re.match(
        r"^restore\s+(?:the\s+)?(.+)$",
        command
    )

    if match:

        app_name = match.group(
            1
        ).strip()

        if restore_application(
            app_name
        ):

            return (
                "application",
                f"{normalize_app_name(app_name).title()} "
                f"has been restored, sir."
            )

        return (
            "application",
            f"I couldn't find "
            f"{app_name.title()}, sir."
        )


    # SWITCH

    match = re.match(
        r"^(?:switch to|switch over to|go to|bring up)\s+(?:the\s+)?(.+)$",
        command
    )

    if match:

        app_name = match.group(
            1
        ).strip()

        if switch_to_application(
            app_name
        ):

            return (
                "application",
                f"Switching to "
                f"{normalize_app_name(app_name).title()}, sir."
            )

        return (
            "application",
            f"I couldn't find "
            f"{app_name.title()} running, sir."
        )


    # OPEN

    match = re.match(
        r"^(?:open|launch|start|run)\s+(?:the\s+)?(.+)$",
        command
    )

    if match:

        app_name = match.group(
            1
        ).strip()

        app_name = re.sub(
            r"\b(application|app|program|software)\b",
            "",
            app_name
        ).strip()

        if open_application(
            app_name
        ):

            return (
                "application",
                f"{normalize_app_name(app_name).title()} "
                f"opened, sir."
            )

        return (
            "application",
            f"I couldn't open "
            f"{app_name.title()}, sir."
        )

    return None


# =========================================================
# EXECUTE SINGLE COMMAND
# =========================================================

def execute_single_command(command):

    results = []


    # =====================================================
    # MEMORY
    # =====================================================

    memory_result = handle_memory_command(
        command
    )

    if memory_result:

        results.append(
            memory_result
        )

        return results


    # =====================================================
    # SYSTEM
    # =====================================================

    system_result = handle_system_command(
        command
    )

    if system_result:

        results.append(
            system_result
        )

        return results


    # =====================================================
    # BROWSER
    # =====================================================

    browser_result = handle_browser_command(
        command
    )

    if browser_result:

        results.append(
            browser_result
        )

        return results


    # =====================================================
    # FILE & FOLDER CONTROL
    # =====================================================

    file_result = handle_file_command(
        command
    )

    if file_result:

        results.append(
            file_result
        )

        return results


    # =====================================================
    # APPLICATION
    # =====================================================

    application_result = handle_application_command(
        command
    )

    if application_result:

        results.append(
            application_result
        )

        return results


    # =====================================================
    # YOUTUBE
    # =====================================================

    if command in [

        "youtube",
        "open youtube",
        "launch youtube",
        "start youtube"

    ]:

        open_youtube()

        results.append(
            (
                "youtube",
                "YouTube opened, sir."
            )
        )

        return results


    # =====================================================
    # MUSIC
    # =====================================================

    music_request = get_music_request(
        command
    )

    if music_request:

        generic_requests = [

            "a song",
            "some music",
            "music",
            "a music",
            "songs",
            "some songs",
            "a track",
            "some tracks"

        ]

        query = music_request

        if query in generic_requests:

            query = "popular music"

        query = re.sub(
            r"\bplease\b",
            "",
            query
        )

        query = re.sub(
            r"\bfor me\b",
            "",
            query
        )

        query = re.sub(
            r"\s+",
            " ",
            query
        ).strip()

        if play_youtube(
            query
        ):

            results.append(
                "music"
            )

        return results


    # =====================================================
    # PAUSE
    # =====================================================

    if (
        command == "pause"
        or
        "pause music" in command
        or
        "pause the music" in command
        or
        "pause the song" in command
    ):

        media_key(
            0xB3
        )

        results.append(
            "pause"
        )

        return results


    # =====================================================
    # RESUME
    # =====================================================

    if (
        command == "resume"
        or
        "resume music" in command
        or
        "resume the music" in command
    ):

        media_key(
            0xB3
        )

        results.append(
            "resume"
        )

        return results


    # =====================================================
    # NEXT
    # =====================================================

    if (
        command == "next"
        or
        "next song" in command
        or
        "next track" in command
    ):

        media_key(
            0xB0
        )

        results.append(
            "next"
        )

        return results


    # =====================================================
    # PREVIOUS
    # =====================================================

    if (
        command == "previous"
        or
        "previous song" in command
        or
        "previous track" in command
    ):

        media_key(
            0xB1
        )

        results.append(
            "previous"
        )

        return results


    # =====================================================
    # BRIGHTNESS SET
    # =====================================================

    brightness_match = re.search(

        r"(?:brightness|screen brightness).*?"
        r"(\d{1,3})\s*(?:percent|%)?",

        command
    )

    if brightness_match:

        value = int(
            brightness_match.group(1)
        )

        if set_brightness(
            value
        ):

            results.append(
                "brightness"
            )

        return results


    # =====================================================
    # BRIGHTNESS UP
    # =====================================================

    if (
        "increase brightness" in command
        or
        "increase the brightness" in command
        or
        "make the screen brighter" in command
        or
        "brighten the screen" in command
    ):

        brightness_up()

        results.append(
            "brightness"
        )

        return results


    # =====================================================
    # BRIGHTNESS DOWN
    # =====================================================

    if (
        "decrease brightness" in command
        or
        "decrease the brightness" in command
        or
        "make the screen darker" in command
        or
        "darken the screen" in command
    ):

        brightness_down()

        results.append(
            "brightness"
        )

        return results


    # =====================================================
    # VOLUME SET
    # =====================================================

    volume_match = re.search(

        r"(?:volume|sound).*?"
        r"(\d{1,3})\s*(?:percent|%)?",

        command
    )

    if volume_match:

        value = int(
            volume_match.group(1)
        )

        set_volume(
            value
        )

        results.append(
            "volume"
        )

        return results


    # =====================================================
    # VOLUME UP
    # =====================================================

    if (
        "volume up" in command
        or
        "increase volume" in command
        or
        "increase the volume" in command
        or
        "turn up the volume" in command
    ):

        volume_up()

        results.append(
            "volume"
        )

        return results


    # =====================================================
    # VOLUME DOWN
    # =====================================================

    if (
        "volume down" in command
        or
        "decrease volume" in command
        or
        "decrease the volume" in command
        or
        "turn down the volume" in command
    ):

        volume_down()

        results.append(
            "volume"
        )

        return results


    # =====================================================
    # MUTE
    # =====================================================

    if (
        command == "mute"
        or
        "mute volume" in command
        or
        "mute the volume" in command
    ):

        mute_volume()

        results.append(
            "mute"
        )

        return results


    return results


# =========================================================
# EXECUTE COMMAND
# =========================================================

def execute_command(text):

    commands = split_commands(
        text
    )

    all_results = []

    print(
        "\nCommands detected:"
    )

    for command in commands:

        print(
            "  →",
            command
        )

        results = execute_single_command(
            command
        )

        all_results.extend(
            results
        )

    return all_results


# =========================================================
# OLLAMA AI
# =========================================================

def ask_jarvis(text):

    try:

        memory = get_all_memory()

        memory_text = ""

        if memory:

            memory_text = (
                "\nStored user memory:\n"
            )

            for key, value in memory.items():

                memory_text += (
                    f"- {key}: {value}\n"
                )

        response = chat(

            model="phi3:latest",

            messages=[

                {
                    "role": "system",

                    "content": f"""
You are JARVIS, a personal AI assistant.

Be concise, natural, confident and helpful.

Give only the final answer.

Never reveal your reasoning.

Never repeat the user's question.

Keep normal answers short and conversational.

Use stored user memory only when it is relevant.

Do not invent personal information.

{memory_text}
"""
                },

                {
                    "role": "user",
                    "content": text
                }

            ],

            options={

                "temperature": 0.3,

                "num_predict": 80

            }
        )

        answer = response.message.content.strip()

        if "<think>" in answer:

            answer = answer.split(
                "<think>",
                1
            )[0].strip()

        if "</think>" in answer:

            answer = answer.split(
                "</think>",
                1
            )[-1].strip()

        return answer

    except Exception as e:

        print(
            "\nOllama error:",
            e
        )

        return (
            "I'm having trouble connecting "
            "to my local AI system, sir."
        )


# =========================================================
# MAIN LOOP
# =========================================================

print(
    "\nJARVIS is ready."
)

print(
    "Listening..."
)


while True:

    try:

        command = listen_for_command()

        if not command:
            continue

        print(
            "\nYou:",
            command
        )

        cleaned = clean_command(
            command
        )


        # =================================================
        # EXIT
        # =================================================

        if cleaned in [

            "exit",
            "exit jarvis",
            "shutdown jarvis",
            "stop jarvis",
            "goodbye",
            "shutdown"

        ]:

            response = (
                "Goodbye, sir."
            )

            print(
                "\nJARVIS:",
                response
            )

            jarvis_voice.speak(
                response
            )

            break


        # =================================================
        # DIRECT COMMAND
        # =================================================

        results = execute_command(
            command
        )


        if results:

            tuple_responses = [

                result[1]

                for result in results

                if isinstance(
                    result,
                    tuple
                )

                and
                len(result) >= 2

            ]


            if tuple_responses:

                response = " ".join(
                    tuple_responses
                )

            elif "music" in results:

                response = (
                    "Playing your request, sir."
                )

            elif "pause" in results:

                response = (
                    "Paused, sir."
                )

            elif "resume" in results:

                response = (
                    "Resuming playback, sir."
                )

            elif "next" in results:

                response = (
                    "Next track, sir."
                )

            elif "previous" in results:

                response = (
                    "Previous track, sir."
                )

            elif "brightness" in results:

                response = (
                    "Brightness adjusted, sir."
                )

            elif "volume" in results:

                response = (
                    "Volume adjusted, sir."
                )

            elif "mute" in results:

                response = (
                    "Muted, sir."
                )

            else:

                response = (
                    "Done, sir."
                )


            print(
                "\nJARVIS:",
                response
            )

            jarvis_voice.speak(
                response
            )

            continue


        # =================================================
        # AI QUESTION
        # =================================================

        print(
            "JARVIS is thinking..."
        )

        answer = ask_jarvis(
            command
        )

        print(
            "\nJARVIS:",
            answer
        )

        jarvis_voice.speak(
            answer
        )


    except KeyboardInterrupt:

        print(
            "\n\nJARVIS shutting down."
        )

        break


    except Exception as e:

        print(
            "\nError:",
            e
        )

        time.sleep(
            1
        )