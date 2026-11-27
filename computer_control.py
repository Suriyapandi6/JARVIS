import pyautogui
import time
import re


# =========================================================
# JARVIS COMPUTER CONTROL
# =========================================================

pyautogui.PAUSE = 0.15


# =========================================================
# MOUSE
# =========================================================

def move_mouse(x, y):

    pyautogui.moveTo(
        int(x),
        int(y),
        duration=0.2
    )

    return True


def click_mouse():

    pyautogui.click()

    return True


def double_click_mouse():

    pyautogui.doubleClick()

    return True


def right_click_mouse():

    pyautogui.rightClick()

    return True


def mouse_position():

    x, y = pyautogui.position()

    return x, y


# =========================================================
# KEYBOARD
# =========================================================

def type_text(text):

    pyautogui.write(
        text,
        interval=0.02
    )

    return True


def press_key(key):

    pyautogui.press(key)

    return True


def hotkey(*keys):

    pyautogui.hotkey(*keys)

    return True


# =========================================================
# KEY ALIASES
# =========================================================

KEY_ALIASES = {

    "enter": "enter",
    "return": "enter",

    "escape": "esc",
    "esc": "esc",

    "space": "space",
    "spacebar": "space",

    "tab": "tab",

    "backspace": "backspace",

    "delete": "delete",
    "del": "delete",

    "up": "up",
    "up arrow": "up",

    "down": "down",
    "down arrow": "down",

    "left": "left",
    "left arrow": "left",

    "right": "right",
    "right arrow": "right",

    "home": "home",
    "end": "end",

    "page up": "pageup",
    "pageup": "pageup",

    "page down": "pagedown",
    "pagedown": "pagedown",

    "insert": "insert",

    "caps lock": "capslock",

    "print screen": "printscreen",
    "prtsc": "printscreen",

    "f1": "f1",
    "f2": "f2",
    "f3": "f3",
    "f4": "f4",
    "f5": "f5",
    "f6": "f6",
    "f7": "f7",
    "f8": "f8",
    "f9": "f9",
    "f10": "f10",
    "f11": "f11",
    "f12": "f12"
}


# =========================================================
# SCROLL
# =========================================================

def scroll_up(amount=5):

    pyautogui.scroll(
        int(amount)
    )

    return True


def scroll_down(amount=5):

    pyautogui.scroll(
        -int(amount)
    )

    return True


# =========================================================
# TYPE COMMAND
# =========================================================

def handle_type_command(command):

    patterns = [

        r"^type\s+(.+)$",

        r"^type\s+this\s+(.+)$",

        r"^write\s+(.+)$",

        r"^write\s+this\s+(.+)$",

        r"^enter\s+(.+)$"

    ]

    for pattern in patterns:

        match = re.match(
            pattern,
            command,
            re.IGNORECASE
        )

        if match:

            text = match.group(1).strip()

            if not text:
                return False

            type_text(text)

            return True

    return False


# =========================================================
# PRESS KEY COMMAND
# =========================================================

def handle_key_command(command):

    patterns = [

        r"^press\s+(?:the\s+)?(.+)$",

        r"^hit\s+(?:the\s+)?(.+)$",

        r"^press\s+key\s+(?:the\s+)?(.+)$"

    ]

    for pattern in patterns:

        match = re.match(
            pattern,
            command,
            re.IGNORECASE
        )

        if not match:
            continue

        key_name = match.group(1).strip().lower()

        key_name = KEY_ALIASES.get(
            key_name,
            key_name
        )

        valid_keys = set(
            pyautogui.KEYBOARD_KEYS
        )

        if key_name in valid_keys:

            press_key(
                key_name
            )

            return True

    return False


# =========================================================
# COMMON SHORTCUTS
# =========================================================

def handle_common_shortcut(command):

    shortcuts = {

        # Clipboard
        "copy": ("ctrl", "c"),
        "copy that": ("ctrl", "c"),
        "copy this": ("ctrl", "c"),

        "paste": ("ctrl", "v"),
        "paste that": ("ctrl", "v"),
        "paste this": ("ctrl", "v"),

        "cut": ("ctrl", "x"),
        "cut that": ("ctrl", "x"),
        "cut this": ("ctrl", "x"),

        "select all": ("ctrl", "a"),
        "select everything": ("ctrl", "a"),

        # Undo / redo
        "undo": ("ctrl", "z"),
        "redo": ("ctrl", "y"),

        # Save
        "save": ("ctrl", "s"),
        "save file": ("ctrl", "s"),

        # New
        "new": ("ctrl", "n"),
        "new window": ("ctrl", "n"),

        # Find
        "find": ("ctrl", "f"),
        "search": ("ctrl", "f"),

        # Close
        "close tab": ("ctrl", "w"),
        "close current tab": ("ctrl", "w"),

        # Browser
        "new tab": ("ctrl", "t"),
        "open new tab": ("ctrl", "t"),

        "reopen tab": ("ctrl", "shift", "t"),

        "refresh": ("ctrl", "r"),
        "reload": ("ctrl", "r"),

        # Windows
        "show desktop": ("win", "d"),

        "lock computer": ("win", "l")

    }

    if command in shortcuts:

        keys = shortcuts[command]

        hotkey(
            *keys
        )

        return True

    return False


# =========================================================
# CUSTOM HOTKEY COMMAND
# =========================================================

def handle_hotkey_command(command):

    command = command.lower().strip()

    # -----------------------------------------------------
    # Ctrl + key
    # -----------------------------------------------------

    match = re.match(
        r"^(?:press|hit)\s+"
        r"(?:control|ctrl)"
        r"(?:\s+and\s+|\s+plus\s+|\s+)"
        r"(.+)$",
        command
    )

    if match:

        second = match.group(1).strip()

        second = KEY_ALIASES.get(
            second,
            second
        )

        if second in pyautogui.KEYBOARD_KEYS:

            hotkey(
                "ctrl",
                second
            )

            return True

    # -----------------------------------------------------
    # Alt + key
    # -----------------------------------------------------

    match = re.match(
        r"^(?:press|hit)\s+"
        r"alt"
        r"(?:\s+and\s+|\s+plus\s+|\s+)"
        r"(.+)$",
        command
    )

    if match:

        second = match.group(1).strip()

        second = KEY_ALIASES.get(
            second,
            second
        )

        if second in pyautogui.KEYBOARD_KEYS:

            hotkey(
                "alt",
                second
            )

            return True

    # -----------------------------------------------------
    # Shift + key
    # -----------------------------------------------------

    match = re.match(
        r"^(?:press|hit)\s+"
        r"shift"
        r"(?:\s+and\s+|\s+plus\s+|\s+)"
        r"(.+)$",
        command
    )

    if match:

        second = match.group(1).strip()

        second = KEY_ALIASES.get(
            second,
            second
        )

        if second in pyautogui.KEYBOARD_KEYS:

            hotkey(
                "shift",
                second
            )

            return True

    # -----------------------------------------------------
    # Windows + key
    # -----------------------------------------------------

    match = re.match(
        r"^(?:press|hit)\s+"
        r"(?:windows|win)"
        r"(?:\s+and\s+|\s+plus\s+|\s+)"
        r"(.+)$",
        command
    )

    if match:

        second = match.group(1).strip()

        second = KEY_ALIASES.get(
            second,
            second
        )

        if second in pyautogui.KEYBOARD_KEYS:

            hotkey(
                "win",
                second
            )

            return True

    return False


# =========================================================
# CLICK COMMAND
# =========================================================

def handle_click_command(command):

    command = command.lower().strip()

    # -----------------------------------------------------
    # Double click
    # -----------------------------------------------------

    double_click_patterns = [

        r"^double\s+click$",

        r"^double\s+click\s+here$",

        r"^double\s+click\s+the\s+mouse$",

        r"^double\s+left\s+click$",

        r"^double\s+left\s+click\s+here$"

    ]

    for pattern in double_click_patterns:

        if re.match(
            pattern,
            command
        ):

            double_click_mouse()

            return True

    # -----------------------------------------------------
    # Right click
    # -----------------------------------------------------

    right_click_patterns = [

        r"^right\s+click$",

        r"^right\s+click\s+here$",

        r"^right\s+click\s+the\s+mouse$",

        r"^right\s+mouse\s+click$",

        r"^context\s+click$"

    ]

    for pattern in right_click_patterns:

        if re.match(
            pattern,
            command
        ):

            right_click_mouse()

            return True

    # -----------------------------------------------------
    # Left click
    # -----------------------------------------------------

    left_click_patterns = [

        r"^click$",

        r"^click\s+here$",

        r"^click\s+the\s+mouse$",

        r"^left\s+click$",

        r"^left\s+click\s+here$",

        r"^left\s+mouse\s+click$",

        r"^click\s+once$",

        r"^single\s+click$",

        r"^single\s+click\s+here$"

    ]

    for pattern in left_click_patterns:

        if re.match(
            pattern,
            command
        ):

            click_mouse()

            return True

    return False


# =========================================================
# MOUSE POSITION
# =========================================================

def handle_mouse_position_command(command):

    if command in [

        "where is my mouse",
        "where is the mouse",
        "mouse position",
        "show mouse position",
        "where is my cursor",
        "cursor position",
        "show cursor position"

    ]:

        x, y = mouse_position()

        print(
            f"\nMouse position: X={x}, Y={y}"
        )

        return (
            f"Mouse is at X {x}, Y {y}."
        )

    return None


# =========================================================
# MOVE MOUSE COMMAND
# =========================================================

def handle_move_mouse_command(command):

    patterns = [

        r"^move mouse to\s+(\d+)\s*[,\s]\s*(\d+)$",

        r"^move cursor to\s+(\d+)\s*[,\s]\s*(\d+)$",

        r"^move mouse\s+(\d+)\s+(\d+)$"

    ]

    for pattern in patterns:

        match = re.match(
            pattern,
            command,
            re.IGNORECASE
        )

        if match:

            x = int(
                match.group(1)
            )

            y = int(
                match.group(2)
            )

            move_mouse(
                x,
                y
            )

            return True

    return False


# =========================================================
# SCROLL COMMAND
# =========================================================

def handle_scroll_command(command):

    command = command.lower().strip()

    # -----------------------------------------------------
    # Scroll up with amount
    # -----------------------------------------------------

    match = re.match(
        r"^scroll\s+(?:up|upwards)\s+(\d+)$",
        command
    )

    if match:

        scroll_up(
            int(match.group(1))
        )

        return True

    # -----------------------------------------------------
    # Scroll down with amount
    # -----------------------------------------------------

    match = re.match(
        r"^scroll\s+(?:down|downwards)\s+(\d+)$",
        command
    )

    if match:

        scroll_down(
            int(match.group(1))
        )

        return True

    # -----------------------------------------------------
    # Normal scroll up
    # -----------------------------------------------------

    if any(
        phrase in command
        for phrase in [

            "scroll up",
            "scroll upwards",
            "scroll to the top",
            "scroll upward"

        ]
    ):

        scroll_up()

        return True

    # -----------------------------------------------------
    # Normal scroll down
    # -----------------------------------------------------

    if any(
        phrase in command
        for phrase in [

            "scroll down",
            "scroll downwards",
            "scroll to the bottom",
            "scroll downward"

        ]
    ):

        scroll_down()

        return True

    return False


# =========================================================
# MASTER COMPUTER COMMAND
# =========================================================

def handle_computer_command(command):

    command = command.lower().strip()

    # =====================================================
    # MOUSE POSITION
    # =====================================================

    result = handle_mouse_position_command(
        command
    )

    if result:

        return (
            "computer",
            result
        )


    # =====================================================
    # MOVE MOUSE
    # =====================================================

    if handle_move_mouse_command(
        command
    ):

        return (
            "computer",
            "Mouse moved, sir."
        )


    # =====================================================
    # CLICK
    # =====================================================

    if handle_click_command(
        command
    ):

        return (
            "computer",
            "Done, sir."
        )


    # =====================================================
    # SCROLL
    # =====================================================

    if handle_scroll_command(
        command
    ):

        return (
            "computer",
            "Done, sir."
        )


    # =====================================================
    # COMMON SHORTCUTS
    # =====================================================

    if handle_common_shortcut(
        command
    ):

        return (
            "computer",
            "Done, sir."
        )


    # =====================================================
    # CUSTOM HOTKEY
    # =====================================================

    if handle_hotkey_command(
        command
    ):

        return (
            "computer",
            "Done, sir."
        )


    # =====================================================
    # PRESS KEY
    # =====================================================

    if handle_key_command(
        command
    ):

        return (
            "computer",
            "Done, sir."
        )


    # =====================================================
    # TYPE TEXT
    # =====================================================

    if handle_type_command(
        command
    ):

        return (
            "computer",
            "Done, sir."
        )


    return None