import subprocess
import re
import time
import json
import psutil
import ctypes


_app_cache = None
_cache_time = 0

CACHE_SECONDS = 30


def normalize_name(name):

    name = str(name).lower().strip()

    name = re.sub(
        r"\b(the|app|application|program|software)\b",
        "",
        name
    )

    name = re.sub(
        r"\s+",
        " ",
        name
    )

    return name.strip()


ALIASES = {

    "google": "google chrome",
    "chrome": "google chrome",
    "browser": "google chrome",

    "vs code": "microsoft visual studio code",
    "vscode": "microsoft visual studio code",
    "visual studio code": "microsoft visual studio code",

    "arduino": "arduino ide",
    "arduino ide 2": "arduino ide",

    "cube ide": "stm32cubeide",
    "stm": "stm32cubeide",

    "ms word": "word",
    "microsoft word": "word",

    "ms excel": "excel",
    "microsoft excel": "excel",

    "ms powerpoint": "powerpoint",
    "microsoft powerpoint": "powerpoint",
    "power point": "powerpoint",

    "nvidia": "nvidia control panel",

    "pi imager": "raspberry pi imager",
    "raspberry pi": "raspberry pi imager",

    "file explorer": "file explorer",
    "explorer": "file explorer"
}


def get_start_apps():

    global _app_cache
    global _cache_time

    now = time.time()

    if (
        _app_cache is not None
        and
        now - _cache_time < CACHE_SECONDS
    ):
        return _app_cache

    try:

        powershell_command = (
            "Get-StartApps | "
            "Select-Object Name,AppID | "
            "ConvertTo-Json -Compress"
        )

        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-Command",
                powershell_command
            ],
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode != 0:
            return []

        output = result.stdout.strip()

        if not output:
            return []

        data = json.loads(output)

        if isinstance(data, dict):
            data = [data]

        apps = []

        for item in data:

            if not isinstance(item, dict):
                continue

            name = str(
                item.get("Name", "")
            ).strip()

            app_id = str(
                item.get("AppID", "")
            ).strip()

            if not name or not app_id:
                continue

            apps.append(
                {
                    "name": name,
                    "appid": app_id
                }
            )

        _app_cache = apps
        _cache_time = now

        print(
            f"Universal launcher: found "
            f"{len(apps)} Start-menu apps."
        )

        return apps

    except Exception as e:

        print(
            "Application discovery error:",
            e
        )

        return []


def find_application(requested_name):

    requested_name = normalize_name(
        requested_name
    )

    requested_name = ALIASES.get(
        requested_name,
        requested_name
    )

    apps = get_start_apps()

    if not apps:
        return None

    for app in apps:

        app_name = normalize_name(
            app["name"]
        )

        if app_name == requested_name:
            return app

    candidates = []

    for app in apps:

        app_name = normalize_name(
            app["name"]
        )

        if requested_name in app_name:
            candidates.append(app)

    if candidates:

        candidates.sort(
            key=lambda item: len(
                item["name"]
            )
        )

        return candidates[0]

    candidates = []

    for app in apps:

        app_name = normalize_name(
            app["name"]
        )

        if app_name in requested_name:
            candidates.append(app)

    if candidates:

        candidates.sort(
            key=lambda item: len(
                item["name"]
            )
        )

        return candidates[0]

    requested_words = set(
        requested_name.split()
    )

    best_app = None
    best_score = 0

    for app in apps:

        app_name = normalize_name(
            app["name"]
        )

        app_words = set(
            app_name.split()
        )

        score = len(
            requested_words &
            app_words
        )

        if score > best_score:

            best_score = score
            best_app = app

    if best_score > 0:
        return best_app

    return None


def launch_start_app(app):

    if not app:
        return False

    app_id = app["appid"]

    try:

        subprocess.Popen(
            [
                "explorer.exe",
                f"shell:AppsFolder\\{app_id}"
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

        return True

    except Exception as e:

        print(
            "Application launch error:",
            e
        )

        return False


def launch_application(requested_name):

    app = find_application(
        requested_name
    )

    if not app:

        print(
            f"Application not found: "
            f"{requested_name}"
        )

        return False, None

    print(
        f"Universal launcher found: "
        f"{app['name']}"
    )

    if launch_start_app(app):

        return True, app["name"]

    return False, app["name"]


PROCESS_ALIASES = {

    "google chrome": [
        "chrome.exe"
    ],

    "chrome": [
        "chrome.exe"
    ],

    "microsoft edge": [
        "msedge.exe"
    ],

    "edge": [
        "msedge.exe"
    ],

    "notepad": [
        "notepad.exe"
    ],

    "calculator": [
        "calculatorapp.exe",
        "calc.exe"
    ],

    "vs code": [
        "code.exe"
    ],

    "microsoft visual studio code": [
        "code.exe"
    ],

    "arduino ide": [
        "arduino.exe"
    ],

    "stm32cubeide": [
        "stm32cubeide.exe"
    ],

    "telegram": [
        "telegram.exe"
    ],

    "whatsapp": [
        "whatsapp.exe"
    ],

    "notion": [
        "notion.exe"
    ],

    "audacity": [
        "audacity.exe"
    ],

    "davinci resolve": [
        "resolve.exe"
    ],

    "after effects": [
        "afterfx.exe"
    ],

    "photoshop": [
        "photoshop.exe"
    ],

    "premiere pro": [
        "adobe premiere pro.exe"
    ],

    "lightroom": [
        "lightroom.exe"
    ],

    "cinema 4d": [
        "cinema 4d.exe"
    ],

    "winrar": [
        "winrar.exe"
    ],

    "ollama": [
        "ollama.exe",
        "ollama app.exe"
    ],

    "spotify": [
        "spotify.exe"
    ],

    "teams": [
        "teams.exe",
        "ms-teams.exe"
    ],

    "handbrake": [
        "handbrake.exe"
    ],

    "tailscale": [
        "tailscale-ipn.exe"
    ],

    "itunes": [
        "itunes.exe"
    ],

    "musehub": [
        "musehub.exe"
    ],

    "raspberry pi imager": [
        "rpi-imager.exe"
    ],

    "nvidia control panel": [
        "nvcplui.exe"
    ]
}


def get_running_processes():

    processes = []

    for process in psutil.process_iter(
        [
            "pid",
            "name",
            "exe"
        ]
    ):

        try:

            info = process.info

            process_name = info.get(
                "name"
            )

            if not process_name:
                continue

            processes.append(
                {
                    "pid":
                        info.get("pid"),

                    "name":
                        process_name,

                    "exe":
                        info.get("exe")
                }
            )

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess
        ):

            continue

    return processes


def find_processes_for_app(
    app_name
):

    app_name = normalize_name(
        app_name
    )

    app_name = ALIASES.get(
        app_name,
        app_name
    )

    processes = get_running_processes()

    aliases = PROCESS_ALIASES.get(
        app_name,
        []
    )

    alias_set = {
        name.lower()
        for name in aliases
    }

    matches = []

    for process in processes:

        process_name = (
            process["name"].lower()
        )

        if process_name in alias_set:

            matches.append(
                process
            )

    if matches:
        return matches

    words = [
        word
        for word in app_name.split()
        if word
    ]

    for process in processes:

        process_name = (
            process["name"].lower()
        )

        process_base = (
            process_name
            .replace(".exe", "")
        )

        if (
            words
            and
            all(
                word in process_base
                for word in words
            )
        ):

            matches.append(
                process
            )

    return matches


def close_file_explorer():

    try:

        user32 = ctypes.windll.user32

        EnumWindows = user32.EnumWindows

        EnumWindowsProc = ctypes.WINFUNCTYPE(
            ctypes.c_bool,
            ctypes.c_void_p,
            ctypes.c_void_p
        )

        IsWindowVisible = (
            user32.IsWindowVisible
        )

        GetWindowTextLengthW = (
            user32.GetWindowTextLengthW
        )

        GetWindowTextW = (
            user32.GetWindowTextW
        )

        GetWindowThreadProcessId = (
            user32.GetWindowThreadProcessId
        )

        SendMessageW = (
            user32.SendMessageW
        )

        WM_CLOSE = 0x0010

        windows_to_close = []

        def callback(hwnd, lparam):

            try:

                if not IsWindowVisible(hwnd):
                    return True

                length = GetWindowTextLengthW(
                    hwnd
                )

                title = ""

                if length > 0:

                    buffer = (
                        ctypes.create_unicode_buffer(
                            length + 1
                        )
                    )

                    GetWindowTextW(
                        hwnd,
                        buffer,
                        length + 1
                    )

                    title = buffer.value.strip()

                if not title:
                    return True

                process_id = ctypes.c_ulong()

                GetWindowThreadProcessId(
                    hwnd,
                    ctypes.byref(
                        process_id
                    )
                )

                pid = process_id.value

                try:

                    process = psutil.Process(
                        pid
                    )

                    process_name = (
                        process.name().lower()
                    )

                except:

                    return True

                if process_name != "explorer.exe":
                    return True

                windows_to_close.append(
                    (
                        hwnd,
                        title
                    )
                )

            except:

                pass

            return True

        EnumWindows(
            EnumWindowsProc(callback),
            0
        )

        if not windows_to_close:

            print(
                "No File Explorer window found."
            )

            return False

        closed = False

        for hwnd, title in windows_to_close:

            try:

                print(
                    f"Closing File Explorer: "
                    f"{title}"
                )

                SendMessageW(
                    hwnd,
                    WM_CLOSE,
                    0,
                    0
                )

                closed = True

            except Exception as e:

                print(
                    "Explorer close error:",
                    e
                )

        return closed

    except Exception as e:

        print(
            "File Explorer control error:",
            e
        )

        return False


def terminate_process(
    process
):

    try:

        pid = process["pid"]

        psutil_process = psutil.Process(
            pid
        )

        print(
            f"Closing {process['name']} "
            f"(PID {pid})"
        )

        psutil_process.terminate()

        try:

            psutil_process.wait(
                timeout=3
            )

        except psutil.TimeoutExpired:

            psutil_process.kill()

        return True

    except (
        psutil.NoSuchProcess,
        psutil.AccessDenied,
        psutil.ZombieProcess
    ):

        return False

    except Exception as e:

        print(
            "Process close error:",
            e
        )

        return False


def close_application(
    requested_name
):

    requested_name = normalize_name(
        requested_name
    )

    requested_name = ALIASES.get(
        requested_name,
        requested_name
    )

    if requested_name == "file explorer":

        if close_file_explorer():

            return True, "File Explorer"

        return False, "File Explorer"

    processes = find_processes_for_app(
        requested_name
    )

    if not processes:

        return False, None

    closed = False

    for process in processes:

        if terminate_process(
            process
        ):

            closed = True

    return (
        closed,
        requested_name.title()
    )


def restart_application(
    requested_name
):

    closed, actual_name = (
        close_application(
            requested_name
        )
    )

    time.sleep(
        1
    )

    opened, opened_name = (
        launch_application(
            requested_name
        )
    )

    if opened:

        return True, opened_name

    return False, actual_name


def handle_universal_app_command(
    command
):

    command = normalize_name(
        command
    )


    close_patterns = [

        r"^close (.+)$",

        r"^quit (.+)$",

        r"^terminate (.+)$",

        r"^stop (.+)$"

    ]

    for pattern in close_patterns:

        match = re.match(
            pattern,
            command
        )

        if not match:
            continue

        app_name = match.group(
            1
        ).strip()

        if app_name in [
            "jarvis",
            "yourself"
        ]:

            return (
                "universal_application",
                "I can't close myself, sir."
            )

        success, actual_name = (
            close_application(
                app_name
            )
        )

        if success:

            return (
                "universal_application",
                f"{actual_name} has been closed, sir."
            )

        return None


    restart_patterns = [

        r"^restart (.+)$",

        r"^relaunch (.+)$"

    ]

    for pattern in restart_patterns:

        match = re.match(
            pattern,
            command
        )

        if not match:
            continue

        app_name = match.group(
            1
        ).strip()

        success, actual_name = (
            restart_application(
                app_name
            )
        )

        if success:

            return (
                "universal_application",
                f"{actual_name} has been restarted, sir."
            )

        return None


    open_patterns = [

        r"^open (.+)$",

        r"^launch (.+)$",

        r"^start (.+)$",

        r"^run (.+)$"

    ]

    excluded = [

        "youtube",
        "gmail",
        "instagram",
        "facebook",
        "whatsapp",
        "chatgpt",
        "github",
        "google",
        "google drive",
        "google maps",
        "spotify",
        "netflix",
        "linkedin",
        "reddit",
        "discord",

        "downloads",
        "download",
        "documents",
        "document",
        "desktop",
        "pictures",
        "photos",
        "videos",
        "video",
        "music",

        "file explorer",
        "explorer",

        "jarvis folder",
        "jarvis project",

        "new tab"
    ]

    for pattern in open_patterns:

        match = re.match(
            pattern,
            command
        )

        if not match:
            continue

        app_name = match.group(
            1
        ).strip()

        if app_name in excluded:

            return None

        success, actual_name = (
            launch_application(
                app_name
            )
        )

        if success:

            return (
                "universal_application",
                f"Opening {actual_name}, sir."
            )

        return None

    return None