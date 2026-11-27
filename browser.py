import webbrowser
import urllib.parse
import time
import ctypes
import pyautogui


WEBSITES = {

    "google": "https://www.google.com",

    "youtube": "https://www.youtube.com",

    "gmail": "https://mail.google.com",

    "instagram": "https://www.instagram.com",

    "facebook": "https://www.facebook.com",

    "whatsapp": "https://web.whatsapp.com",

    "chatgpt": "https://chatgpt.com",

    "github": "https://github.com",

    "google drive": "https://drive.google.com",

    "google maps": "https://maps.google.com",

    "amazon": "https://www.amazon.in",

    "flipkart": "https://www.flipkart.com",

    "spotify": "https://open.spotify.com",

    "netflix": "https://www.netflix.com",

    "linkedin": "https://www.linkedin.com",

    "reddit": "https://www.reddit.com",

    "discord": "https://discord.com"

}


# =========================================================
# BROWSER WINDOW FOCUS
# =========================================================

user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

EnumWindows = user32.EnumWindows

EnumWindowsProc = ctypes.WINFUNCTYPE(
    ctypes.c_bool,
    ctypes.c_void_p,
    ctypes.c_void_p
)

IsWindowVisible = user32.IsWindowVisible
IsIconic = user32.IsIconic
GetWindowTextLengthW = user32.GetWindowTextLengthW
GetWindowTextW = user32.GetWindowTextW
GetWindowThreadProcessId = user32.GetWindowThreadProcessId
GetForegroundWindow = user32.GetForegroundWindow
GetWindowThreadProcessId = user32.GetWindowThreadProcessId
ShowWindow = user32.ShowWindow
SetForegroundWindow = user32.SetForegroundWindow
AttachThreadInput = user32.AttachThreadInput
keybd_event = user32.keybd_event

SW_RESTORE = 9

BROWSER_KEYWORDS = [
    "chrome",
    "edge",
    "msedge",
    "mozilla firefox",
    "firefox"
]


def _get_visible_windows():

    windows = []

    def callback(hwnd, lparam):

        if IsWindowVisible(hwnd):

            length = GetWindowTextLengthW(hwnd)

            if length > 0:

                buffer = ctypes.create_unicode_buffer(length + 1)

                GetWindowTextW(hwnd, buffer, length + 1)

                title = buffer.value.strip()

                if title:

                    windows.append((hwnd, title))

        return True

    EnumWindows(EnumWindowsProc(callback), 0)

    return windows


def _find_browser_window():

    windows = _get_visible_windows()

    for hwnd, title in windows:

        title_lower = title.lower()

        for keyword in BROWSER_KEYWORDS:

            if keyword in title_lower:

                return hwnd, title

    return None, None


def _force_foreground(hwnd):

    """
    Windows blocks SetForegroundWindow from
    background processes unless the calling
    thread is attached to the foreground
    thread's input queue, or the foreground
    lock is released. Tapping ALT is the
    standard workaround.
    """

    try:

        foreground_hwnd = GetForegroundWindow()

        current_thread_id = kernel32.GetCurrentThreadId()

        foreground_thread_id = GetWindowThreadProcessId(
            foreground_hwnd,
            0
        )

        if foreground_thread_id != current_thread_id:

            AttachThreadInput(
                foreground_thread_id,
                current_thread_id,
                True
            )

            SetForegroundWindow(hwnd)

            AttachThreadInput(
                foreground_thread_id,
                current_thread_id,
                False
            )

        else:

            SetForegroundWindow(hwnd)

        if GetForegroundWindow() != hwnd:

            # ALT-tap trick releases Windows'
            # foreground lock restriction
            keybd_event(0x12, 0, 0, 0)
            keybd_event(0x12, 0, 2, 0)

            SetForegroundWindow(hwnd)

    except Exception as e:

        print(
            "Foreground focus error:",
            e
        )


def focus_browser_window(retries=3, delay=0.15):

    """
    Finds and focuses a browser window.
    Returns True if a browser window was
    successfully brought to the foreground,
    False if no browser window exists or
    focus could not be confirmed.
    """

    hwnd, title = _find_browser_window()

    if not hwnd:

        print("No browser window found.")

        return False

    if IsIconic(hwnd):

        ShowWindow(hwnd, SW_RESTORE)

        time.sleep(delay)

    for attempt in range(retries):

        _force_foreground(hwnd)

        time.sleep(delay)

        if GetForegroundWindow() == hwnd:

            return True

    print(
        f"Could not confirm focus on: {title}"
    )

    return False


# =========================================================
# OPEN WEBSITE
# =========================================================

def open_website(name):

    name = name.lower().strip()

    if name in WEBSITES:

        webbrowser.open(
            WEBSITES[name]
        )

        return True


    if "." in name:

        if not name.startswith("http"):

            name = "https://" + name

        webbrowser.open(
            name
        )

        return True


    return False


# =========================================================
# GOOGLE SEARCH
# =========================================================

def google_search(query):

    query = query.strip()

    if not query:

        return False

    url = (

        "https://www.google.com/search?q="

        +
        urllib.parse.quote_plus(
            query
        )

    )

    webbrowser.open(
        url
    )

    print(
        f"Google search: {query}"
    )

    return True


# =========================================================
# YOUTUBE SEARCH
# =========================================================

def youtube_search(query):

    query = query.strip()

    if not query:

        return False

    url = (

        "https://www.youtube.com/results?search_query="

        +
        urllib.parse.quote_plus(
            query
        )

    )

    webbrowser.open(
        url
    )

    print(
        f"YouTube search: {query}"
    )

    return True


# =========================================================
# NEW TAB
# =========================================================

def new_tab():

    if not focus_browser_window():

        return False

    pyautogui.hotkey(
        "ctrl",
        "t"
    )

    return True


# =========================================================
# CLOSE TAB
# =========================================================

def close_tab():

    if not focus_browser_window():

        return False

    pyautogui.hotkey(
        "ctrl",
        "w"
    )

    return True


# =========================================================
# GO BACK
# =========================================================

def go_back():

    if not focus_browser_window():

        return False

    pyautogui.hotkey(
        "alt",
        "left"
    )

    return True


# =========================================================
# GO FORWARD
# =========================================================

def go_forward():

    if not focus_browser_window():

        return False

    pyautogui.hotkey(
        "alt",
        "right"
    )

    return True


# =========================================================
# REFRESH
# =========================================================

def refresh_page():

    if not focus_browser_window():

        return False

    pyautogui.press(
        "f5"
    )

    return True


# =========================================================
# BROWSER COMMAND HANDLER
# =========================================================

def handle_browser_command(command):

    command = command.lower().strip()


    # =====================================================
    # GOOGLE SEARCH
    # =====================================================

    google_patterns = [

        "search google for ",

        "search google ",

        "google search for ",

        "google search ",

        "search for "

    ]

    for pattern in google_patterns:

        if command.startswith(pattern):

            query = command[
                len(pattern):
            ].strip()

            if query:

                google_search(
                    query
                )

                return (
                    "browser",
                    f"Searching Google for {query}, sir."
                )


    # =====================================================
    # YOUTUBE SEARCH
    # =====================================================

    youtube_patterns = [

        "search youtube for ",

        "search youtube ",

        "youtube search for ",

        "youtube search "

    ]

    for pattern in youtube_patterns:

        if command.startswith(pattern):

            query = command[
                len(pattern):
            ].strip()

            if query:

                youtube_search(
                    query
                )

                return (
                    "browser",
                    f"Searching YouTube for {query}, sir."
                )


    # =====================================================
    # NEW TAB
    # =====================================================

    if command in [

        "new tab",

        "open new tab",

        "open a new tab",

        "create new tab"

    ]:

        if new_tab():

            return (
                "browser",
                "New tab opened, sir."
            )

        return (
            "browser",
            "I couldn't find an open browser window, sir."
        )


    # =====================================================
    # CLOSE TAB
    # =====================================================

    if command in [

        "close tab",

        "close this tab",

        "close current tab",

        "close the tab"

    ]:

        if close_tab():

            return (
                "browser",
                "Tab closed, sir."
            )

        return (
            "browser",
            "I couldn't find an open browser window, sir."
        )


    # =====================================================
    # BACK
    # =====================================================

    if command in [

        "go back",

        "back",

        "previous page",

        "go to previous page"

    ]:

        if go_back():

            return (
                "browser",
                "Going back, sir."
            )

        return (
            "browser",
            "I couldn't find an open browser window, sir."
        )


    # =====================================================
    # FORWARD
    # =====================================================

    if command in [

        "go forward",

        "forward",

        "next page",

        "go to next page"

    ]:

        if go_forward():

            return (
                "browser",
                "Going forward, sir."
            )

        return (
            "browser",
            "I couldn't find an open browser window, sir."
        )


    # =====================================================
    # REFRESH
    # =====================================================

    if command in [

        "refresh",

        "refresh page",

        "refresh the page",

        "reload",

        "reload page",

        "reload the page"

    ]:

        if refresh_page():

            return (
                "browser",
                "Page refreshed, sir."
            )

        return (
            "browser",
            "I couldn't find an open browser window, sir."
        )


    # =====================================================
    # OPEN WEBSITE
    # =====================================================

    open_patterns = [

        "open ",

        "launch ",

        "go to "

    ]

    for pattern in open_patterns:

        if command.startswith(pattern):

            site = command[
                len(pattern):
            ].strip()

            if site.startswith(
                "the "
            ):

                site = site[
                    4:
                ].strip()


            if site in WEBSITES:

                open_website(
                    site
                )

                return (
                    "browser",
                    f"Opening {site.title()}, sir."
                )


            if "." in site:

                if open_website(
                    site
                ):

                    return (
                        "browser",
                        f"Opening {site}, sir."
                    )


    return None