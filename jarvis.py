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

recognizer.pause_threshold = 1.5
recognizer.phrase_threshold = 0.4
recognizer.non_speaking_duration = 0.7
recognizer.dynamic_energy_threshold = True
recognizer.energy_threshold = 300


# =========================================================
# MICROSOFT EDGE / SELENIUM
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
                "min_silence_duration_ms": 600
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
# APPLICATION LAUNCHER
# =========================================================

APPLICATIONS = {

    # =====================================================
    # ADOBE
    # =====================================================

    "photoshop": {

        "path":
        r"D:\photoshop\Adobe Photoshop 2024\Photoshop.exe",

        "aliases": [
            "photoshop",
            "adobe photoshop"
        ]

    },


    "premiere pro": {

        "path":
        r"D:\premiere pro out\Adobe Premiere Pro 2024\Adobe Premiere Pro.exe",

        "aliases": [
            "premiere",
            "premiere pro",
            "adobe premiere",
            "adobe premiere pro"
        ]

    },


    "after effects": {

        "path":
        r"D:\after effects installation files\Adobe After Effects 2024\Support Files\AfterFX.exe",

        "aliases": [
            "after effects",
            "after effect",
            "adobe after effects"
        ]

    },


    "lightroom": {

        "path":
        r"D:\Lightroom\Adobe Lightroom Classic\Lightroom.exe",

        "aliases": [
            "lightroom",
            "lightroom classic",
            "adobe lightroom"
        ]

    },


    # =====================================================
    # VIDEO / 3D
    # =====================================================

    "davinci resolve": {

        "path":
        r"D:\da vinci\Resolve.exe",

        "aliases": [
            "davinci",
            "davinci resolve",
            "resolve"
        ]

    },


    "cinema 4d": {

        "paths": [

            r"C:\Program Files\Maxon Cinema 4D 2024\Cinema 4D.exe",

            r"C:\Program Files\Maxon Cinema 4D 2023\Cinema 4D.exe",

            r"D:\Maxon Cinema 4D 2024\Cinema 4D.exe",

            r"D:\Maxon Cinema 4D 2023\Cinema 4D.exe"

        ],

        "aliases": [
            "cinema 4d",
            "cinema",
            "c4d",
            "maxon cinema 4d"
        ]

    },


    "audacity": {

        "paths": [

            r"C:\Program Files\Audacity\Audacity.exe",

            r"C:\Program Files (x86)\Audacity\Audacity.exe"

        ],

        "aliases": [
            "audacity"
        ]

    },


    "handbrake": {

        "path":
        r"D:\transcoded videos\HandBrake\HandBrake.exe",

        "aliases": [
            "handbrake",
            "hand brake"
        ]

    },


    # =====================================================
    # PROGRAMMING
    # =====================================================

    "vs code": {

        "command":
        "code",

        "aliases": [
            "vs code",
            "visual studio code",
            "vscode"
        ]

    },


    "arduino": {

        "command":
        "arduino-ide",

        "aliases": [
            "arduino",
            "arduino ide"
        ]

    },


    "stm32": {

        "path":
        r"C:\ST\STM32CubeIDE_1.12.1\STM32CubeIDE\stm32cubeide.exe",

        "aliases": [
            "stm32",
            "stm32 cube",
            "stm32 cube ide",
            "cube ide",
            "stm32cubeide"
        ]

    },


    "raspberry pi imager": {

        "path":
        r"D:\raspberry\Imager\rpi-imager.exe",

        "aliases": [
            "raspberry pi imager",
            "raspberry pi",
            "rpi imager"
        ]

    },


    # =====================================================
    # COMMUNICATION
    # =====================================================

    "telegram": {

        "app_id":
        "Telegram.TelegramDesktop",

        "aliases": [
            "telegram"
        ]

    },


    "whatsapp": {

        "app_id":
        "5319275A.WhatsAppDesktop_cv1g1gvanyjgm!App",

        "aliases": [
            "whatsapp",
            "whats app"
        ]

    },


    "notion": {

        "app_id":
        "com.electron.notion",

        "aliases": [
            "notion"
        ]

    },


    # =====================================================
    # MICROSOFT OFFICE
    # =====================================================

    "word": {

        "app_id":
        "Microsoft.Office.WINWORD.EXE.15",

        "aliases": [
            "word",
            "microsoft word"
        ]

    },


    "excel": {

        "app_id":
        "Microsoft.Office.EXCEL.EXE.15",

        "aliases": [
            "excel",
            "microsoft excel"
        ]

    },


    "powerpoint": {

        "app_id":
        "Microsoft.Office.POWERPNT.EXE.15",

        "aliases": [
            "powerpoint",
            "power point",
            "microsoft powerpoint"
        ]

    },


    "outlook": {

        "app_id":
        "Microsoft.OutlookForWindows_8wekyb3d8bbwe!Microsoft.OutlookforWindows",

        "aliases": [
            "outlook",
            "microsoft outlook"
        ]

    },


    # =====================================================
    # BROWSERS
    # =====================================================

    "chrome": {

        "paths": [

            r"C:\Program Files\Google\Chrome\Application\chrome.exe",

            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"

        ],

        "aliases": [
            "chrome",
            "google chrome"
        ]

    },


    "edge": {

        "paths": [

            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",

            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"

        ],

        "aliases": [
            "edge",
            "microsoft edge"
        ]

    },


    # =====================================================
    # WINDOWS UTILITIES
    # =====================================================

    "winrar": {

        "paths": [

            r"C:\Program Files\WinRAR\WinRAR.exe",

            r"C:\Program Files (x86)\WinRAR\WinRAR.exe"

        ],

        "aliases": [
            "winrar",
            "win rar"
        ]

    },


    "notepad": {

        "path":
        r"C:\Windows\System32\notepad.exe",

        "aliases": [
            "notepad"
        ]

    },


    "calculator": {

        "path":
        r"C:\Windows\System32\calc.exe",

        "aliases": [
            "calculator",
            "calc"
        ]

    },


    "explorer": {

        "path":
        r"C:\Windows\explorer.exe",

        "aliases": [
            "file explorer",
            "explorer",
            "windows explorer"
        ]

    },


    "settings": {

        "settings": True,

        "aliases": [
            "settings",
            "windows settings"
        ]

    }

}


# =========================================================
# LAUNCH APPLICATION
# =========================================================

def launch_application(app_name):

    app = APPLICATIONS.get(
        app_name
    )

    if not app:

        return False


    try:

        # -------------------------------------------------
        # WINDOWS SETTINGS
        # -------------------------------------------------

        if app.get("settings"):

            subprocess.Popen(
                "start ms-settings:",
                shell=True
            )

            return True


        # -------------------------------------------------
        # MULTIPLE POSSIBLE PATHS
        # -------------------------------------------------

        if "paths" in app:

            for path in app["paths"]:

                if os.path.exists(path):

                    print(
                        f"Launching: {path}"
                    )

                    subprocess.Popen(
                        [path]
                    )

                    return True

            print(
                f"No valid installation path found for {app_name}"
            )

            return False


        # -------------------------------------------------
        # SINGLE EXE PATH
        # -------------------------------------------------

        if "path" in app:

            path = app["path"]

            if os.path.exists(path):

                print(
                    f"Launching: {path}"
                )

                subprocess.Popen(
                    [path]
                )

                return True


            print(
                f"Application path not found:"
                f"\n{path}"
            )

            return False


        # -------------------------------------------------
        # COMMAND LINE APPLICATION
        # -------------------------------------------------

        if "command" in app:

            subprocess.Popen(
                app["command"],
                shell=True
            )

            return True


        # -------------------------------------------------
        # WINDOWS STORE / UWP APPLICATION
        # -------------------------------------------------

        if "app_id" in app:

            subprocess.Popen(
                [
                    "explorer.exe",
                    f"shell:AppsFolder\\{app['app_id']}"
                ]
            )

            return True


    except Exception as e:

        print(
            "Application launch error:",
            e
        )

        return False


    return False


# =========================================================
# FIND APPLICATION
# =========================================================

def find_application(command):

    command = command.lower().strip()


    # -----------------------------------------------------
    # REMOVE JARVIS AND COMMAND WORDS
    # -----------------------------------------------------

    cleaned = re.sub(

        r"\b("
        r"please|"
        r"can you|"
        r"could you|"
        r"would you|"
        r"will you|"
        r"jarvis|"
        r"open|"
        r"launch|"
        r"start|"
        r"run|"
        r"load|"
        r"bring up|"
        r"bring"
        r")\b",

        " ",

        command

    )


    cleaned = re.sub(
        r"\s+",
        " ",
        cleaned
    ).strip()


    # -----------------------------------------------------
    # EXACT ALIAS
    # -----------------------------------------------------

    for app_name, app in APPLICATIONS.items():

        for alias in app["aliases"]:

            if cleaned == alias:

                return app_name


    # -----------------------------------------------------
    # CONTAINED ALIAS
    # -----------------------------------------------------

    for app_name, app in APPLICATIONS.items():

        for alias in sorted(
            app["aliases"],
            key=len,
            reverse=True
        ):

            if alias in cleaned:

                return app_name


    return None


# =========================================================
# APPLICATION COMMAND HANDLER
# =========================================================

def handle_application_command(command):

    app_name = find_application(
        command
    )

    if not app_name:

        return None


    print(
        f"\nApplication detected: {app_name}"
    )


    if launch_application(
        app_name
    ):

        return (
            "application",
            f"{app_name} opened, sir."
        )


    return (
        "application_error",
        f"I couldn't open {app_name}, sir."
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

            print(
                "Could not find a YouTube video."
            )

            return False


        video_url = valid_links[0][0]


        print(
            f"Found: {valid_links[0][1]}"
        )


        driver.get(
            video_url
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

        media_key(
            0xAF
        )


def volume_down():

    for _ in range(5):

        media_key(
            0xAE
        )


def mute_volume():

    media_key(
        0xAD
    )


def set_volume(percent):

    percent = max(
        0,
        min(
            100,
            int(percent)
        )
    )


    for _ in range(50):

        media_key(
            0xAE
        )


    steps = round(
        percent / 2
    )


    for _ in range(steps):

        media_key(
            0xAF
        )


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
        interval=1
    )


def get_ram_info():

    memory = psutil.virtual_memory()


    return {

        "total":
        memory.total / (1024 ** 3),

        "used":
        memory.used / (1024 ** 3),

        "available":
        memory.available / (1024 ** 3),

        "percent":
        memory.percent

    }


def get_disk_info():

    disk = psutil.disk_usage(
        "C:\\"
    )


    return {

        "total":
        disk.total / (1024 ** 3),

        "used":
        disk.used / (1024 ** 3),

        "free":
        disk.free / (1024 ** 3),

        "percent":
        disk.percent

    }


def get_battery_info():

    battery = psutil.sensors_battery()


    if battery is None:

        return None


    return {

        "percent":
        battery.percent,

        "plugged":
        battery.power_plugged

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

            "name":
            parts[0],

            "usage":
            float(parts[1]),

            "total_vram":
            float(parts[2]),

            "used_vram":
            float(parts[3]),

            "free_vram":
            float(parts[4]),

            "temperature":
            float(parts[5])

        }


    except Exception:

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


    else:

        print(
            "GPU: NVIDIA GPU information unavailable"
        )


    print(
        "===================================\n"
    )


# =========================================================
# SYSTEM STATUS RESPONSE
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
        f"{disk['free']:.1f} gigabytes free. "

    )


    if gpu:

        response += (

            f"GPU usage is "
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
# SYSTEM COMMAND DETECTION
# =========================================================

def handle_system_command(command):

    # -----------------------------------------------------
    # FULL SYSTEM STATUS
    # -----------------------------------------------------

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


    # -----------------------------------------------------
    # CPU
    # -----------------------------------------------------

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


        print(
            f"\nCPU Usage: {cpu:.1f}%"
        )


        return (

            "cpu",
            f"CPU usage is {cpu:.0f} percent, sir."

        )


    # -----------------------------------------------------
    # RAM
    # -----------------------------------------------------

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


        print(

            f"\nRAM: "
            f"{ram['used']:.1f} GB / "
            f"{ram['total']:.1f} GB "
            f"({ram['percent']:.1f}%)"

        )


        return (

            "ram",

            f"You are using "
            f"{ram['percent']:.0f} percent of your RAM, "
            f"with "
            f"{ram['available']:.1f} gigabytes available."

        )


    # -----------------------------------------------------
    # GPU
    # -----------------------------------------------------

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

            print(
                f"\nGPU: {gpu['name']}"
            )


            print(

                f"GPU Usage: "
                f"{gpu['usage']:.1f}%"

            )


            print(

                f"VRAM: "
                f"{gpu['used_vram']:.0f} MB / "
                f"{gpu['total_vram']:.0f} MB"

            )


            print(

                f"Temperature: "
                f"{gpu['temperature']:.0f}°C"

            )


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


    # -----------------------------------------------------
    # STORAGE
    # -----------------------------------------------------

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


        print(

            f"\nC Drive:"
            f" {disk['free']:.1f} GB free / "
            f"{disk['total']:.1f} GB"

        )


        return (

            "storage",

            f"Your C drive has "
            f"{disk['free']:.1f} gigabytes free "
            f"out of {disk['total']:.1f} gigabytes."

        )


    # -----------------------------------------------------
    # BATTERY
    # -----------------------------------------------------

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


    # -----------------------------------------------------
    # GPU TEMPERATURE
    # -----------------------------------------------------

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
# MUSIC COMMAND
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
# SPLIT MULTIPLE COMMANDS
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
# EXECUTE SINGLE COMMAND
# =========================================================

def execute_single_command(command):

    results = []


    # =====================================================
    # APPLICATION LAUNCHER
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
    # SYSTEM MONITORING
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

        if brightness_up():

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

        if brightness_down():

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
# EXECUTE MULTIPLE COMMANDS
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

        response = chat(

            model="phi3:latest",

            messages=[

                {

                    "role":
                    "system",

                    "content":
                    """
You are JARVIS, a personal AI assistant.

Be concise, natural, confident and helpful.

Give only the final answer.

Never reveal your reasoning.

Never say:

The user asked...
Let me think...
I need to think...
As JARVIS...
We are given...

Do not describe your internal reasoning.

Do not repeat the user's question.

Keep normal answers short and conversational.
"""

                },


                {

                    "role":
                    "user",

                    "content":
                    text

                }

            ],


            options={

                "temperature":
                0.3,

                "num_predict":
                80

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
            "goodbye"

        ]:

            print(
                "\nJARVIS: Goodbye, sir."
            )


            jarvis_voice.speak(
                "Goodbye, sir."
            )


            break


        # =================================================
        # DIRECT COMMAND
        # =================================================

        results = execute_command(
            command
        )


        if results:

            system_responses = [

                result[1]

                for result in results

                if isinstance(
                    result,
                    tuple
                )

            ]


            if system_responses:

                response = system_responses[0]


                print(
                    "\nJARVIS:",
                    response
                )


                jarvis_voice.speak(
                    response
                )


            elif "music" in results:

                response = (
                    "Playing your request, sir."
                )


                print(
                    "\nJARVIS:",
                    response
                )


                jarvis_voice.speak(
                    response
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