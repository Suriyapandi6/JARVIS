import os
import re
import subprocess
from pathlib import Path
from datetime import datetime


# =========================================================
# JARVIS FILE & FOLDER CONTROL
# =========================================================

HOME = Path.home()

KNOWN_FOLDERS = {

    "downloads": HOME / "Downloads",

    "download": HOME / "Downloads",

    "documents": HOME / "Documents",

    "document": HOME / "Documents",

    "desktop": HOME / "Desktop",

    "pictures": HOME / "Pictures",

    "photos": HOME / "Pictures",

    "videos": HOME / "Videos",

    "music": HOME / "Music",

    "onedrive": HOME / "OneDrive",

    "downloads folder": HOME / "Downloads",

    "documents folder": HOME / "Documents",

    "desktop folder": HOME / "Desktop",

    "pictures folder": HOME / "Pictures",

    "videos folder": HOME / "Videos",

    "music folder": HOME / "Music",
}


# =========================================================
# CLEAN NAME
# =========================================================

def clean_name(text):

    text = text.lower().strip()

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# =========================================================
# GET KNOWN FOLDER
# =========================================================

def get_known_folder(name):

    name = clean_name(name)

    if name in KNOWN_FOLDERS:

        path = KNOWN_FOLDERS[name]

        if path.exists():

            return path

    return None


# =========================================================
# OPEN PATH
# =========================================================

def open_path(path):

    try:

        path = Path(path)

        if not path.exists():

            return False

        os.startfile(
            str(path)
        )

        return True

    except Exception as e:

        print(
            "Open path error:",
            e
        )

        return False


# =========================================================
# OPEN FOLDER
# =========================================================

def open_folder(name):

    name = clean_name(name)

    known = get_known_folder(name)

    if known:

        return open_path(
            known
        )

    # JARVIS project folder

    if name in [
        "jarvis",
        "jarvis folder",
        "jarvis project",
        "jarvis project folder"
    ]:

        path = Path(
            r"D:\JARVIS"
        )

        return open_path(
            path
        )

    # Absolute Windows path

    if re.match(
        r"^[a-zA-Z]:\\",
        name
    ):

        return open_path(
            name
        )

    return False


# =========================================================
# CREATE FOLDER
# =========================================================

def create_folder(name):

    name = name.strip()

    if not name:

        return False

    # Prevent obvious path traversal
    name = name.replace(
        "..",
        ""
    )

    path = Path(
        r"D:\JARVIS"
    ) / name

    try:

        path.mkdir(
            parents=True,
            exist_ok=True
        )

        return True

    except Exception as e:

        print(
            "Create folder error:",
            e
        )

        return False


# =========================================================
# CREATE TEXT FILE
# =========================================================

def create_text_file(name):

    name = name.strip()

    if not name:

        return False

    name = re.sub(
        r"[\\/:*?\"<>|]",
        "",
        name
    ).strip()

    if not name:

        return False

    if not name.lower().endswith(
        ".txt"
    ):

        name += ".txt"

    path = (
        Path(r"D:\JARVIS")
        /
        name
    )

    try:

        if not path.exists():

            path.write_text(
                "",
                encoding="utf-8"
            )

        return open_path(
            path
        )

    except Exception as e:

        print(
            "Create text file error:",
            e
        )

        return False


# =========================================================
# SEARCH FILES
# =========================================================

def search_files(
    extension=None,
    root=None
):

    if root is None:

        root = Path(
            r"D:\JARVIS"
        )

    else:

        root = Path(root)

    if not root.exists():

        return []

    results = []

    try:

        for path in root.rglob("*"):

            if not path.is_file():

                continue

            if extension:

                if not path.name.lower().endswith(
                    extension.lower()
                ):

                    continue

            results.append(
                path
            )

            if len(results) >= 50:

                break

    except Exception as e:

        print(
            "Search error:",
            e
        )

    return results


# =========================================================
# FIND PDF FILES
# =========================================================

def find_pdfs():

    return search_files(
        ".pdf"
    )


# =========================================================
# RECENT FILES
# =========================================================

def get_recent_files(
    root=None,
    limit=10
):

    if root is None:

        root = Path(
            r"D:\JARVIS"
        )

    else:

        root = Path(root)

    if not root.exists():

        return []

    files = []

    try:

        for path in root.rglob("*"):

            if not path.is_file():

                continue

            try:

                modified = path.stat().st_mtime

                files.append(
                    (
                        modified,
                        path
                    )
                )

            except:

                continue

    except Exception as e:

        print(
            "Recent files error:",
            e
        )

        return []

    files.sort(
        reverse=True,
        key=lambda x: x[0]
    )

    return [
        item[1]
        for item in files[:limit]
    ]


# =========================================================
# FILE INFORMATION
# =========================================================

def file_info(path):

    try:

        path = Path(path)

        if not path.exists():

            return None

        stat = path.stat()

        return {

            "name":
                path.name,

            "path":
                str(path),

            "size":
                stat.st_size,

            "modified":
                datetime.fromtimestamp(
                    stat.st_mtime
                )

        }

    except:

        return None


# =========================================================
# FILE CONTROL HANDLER
# =========================================================

def handle_file_command(command):

    command = command.lower().strip()


    # =====================================================
    # OPEN KNOWN FOLDER
    # =====================================================

    open_patterns = [

        r"^open (?:my )?(.+?)(?: folder)?$",

        r"^open the (.+?)(?: folder)?$",

        r"^go to (?:my )?(.+?)(?: folder)?$",

        r"^show me (?:my )?(.+?)(?: folder)?$"

    ]

    for pattern in open_patterns:

        match = re.match(
            pattern,
            command
        )

        if not match:

            continue

        target = clean_name(
            match.group(1)
        )

        # Avoid stealing browser/application
        # commands such as "open chrome"

        if target in [
            "chrome",
            "google chrome",
            "edge",
            "microsoft edge",
            "youtube",
            "gmail",
            "chatgpt",
            "instagram",
            "facebook",
            "whatsapp",
            "github",
            "spotify"
        ]:

            return None

        if open_folder(
            target
        ):

            pretty = target.title()

            return (
                "file",
                f"Opening {pretty}, sir."
            )


    # =====================================================
    # OPEN JARVIS FOLDER
    # =====================================================

    if command in [

        "open jarvis folder",

        "open the jarvis folder",

        "open jarvis project",

        "open my jarvis project",

        "go to jarvis folder"

    ]:

        if open_folder(
            "jarvis"
        ):

            return (
                "file",
                "Opening your JARVIS folder, sir."
            )


    # =====================================================
    # CREATE FOLDER
    # =====================================================

    create_patterns = [

        r"^create (?:a )?folder called (.+)$",

        r"^create (?:a )?folder named (.+)$",

        r"^make (?:a )?folder called (.+)$",

        r"^make (?:a )?folder named (.+)$"

    ]

    for pattern in create_patterns:

        match = re.match(
            pattern,
            command
        )

        if match:

            name = match.group(1).strip()

            if create_folder(
                name
            ):

                return (
                    "file",
                    f"Created the folder {name}, sir."
                )

            return (
                "file",
                f"I couldn't create the folder {name}, sir."
            )


    # =====================================================
    # CREATE TEXT FILE
    # =====================================================

    text_patterns = [

        r"^create (?:a )?text file called (.+)$",

        r"^create (?:a )?text file named (.+)$",

        r"^make (?:a )?text file called (.+)$",

        r"^make (?:a )?text file named (.+)$"

    ]

    for pattern in text_patterns:

        match = re.match(
            pattern,
            command
        )

        if match:

            name = match.group(1).strip()

            if create_text_file(
                name
            ):

                return (
                    "file",
                    f"Created the text file {name}, sir."
                )

            return (
                "file",
                f"I couldn't create the text file {name}, sir."
            )


    # =====================================================
    # FIND PDF FILES
    # =====================================================

    if command in [

        "find my pdf files",

        "find pdf files",

        "search for pdf files",

        "search my pdf files",

        "show my pdf files"

    ]:

        files = find_pdfs()

        if not files:

            return (
                "file",
                "I couldn't find any PDF files in the JARVIS folder, sir."
            )

        print(
            "\n========== PDF FILES =========="
        )

        for path in files:

            print(
                path
            )

        print(
            "===============================\n"
        )

        first = files[:5]

        names = ", ".join(
            p.name
            for p in first
        )

        return (
            "file",
            f"I found {len(files)} PDF file"
            f"{'s' if len(files) != 1 else ''}. "
            f"The first ones are {names}, sir."
        )


    # =====================================================
    # RECENT FILES
    # =====================================================

    if command in [

        "show recent files",

        "show my recent files",

        "what are my recent files",

        "list recent files"

    ]:

        files = get_recent_files()

        if not files:

            return (
                "file",
                "I couldn't find any recent files, sir."
            )

        print(
            "\n========== RECENT FILES =========="
        )

        for path in files:

            print(
                path
            )

        print(
            "==================================\n"
        )

        names = ", ".join(
            p.name
            for p in files[:5]
        )

        return (
            "file",
            f"Your recent files include {names}, sir."
        )


    # =====================================================
    # OPEN PDF / FILE BY NAME
    # =====================================================

    match = re.match(
        r"^open (.+\.(?:pdf|txt|docx?|xlsx?|pptx?|jpg|jpeg|png|mp4|zip|rar))$",
        command
    )

    if match:

        filename = match.group(1).strip()

        root = Path(
            r"D:\JARVIS"
        )

        try:

            for path in root.rglob(
                "*"
            ):

                if (
                    path.is_file()
                    and
                    path.name.lower()
                    ==
                    filename.lower()
                ):

                    if open_path(
                        path
                    ):

                        return (
                            "file",
                            f"Opening {path.name}, sir."
                        )

                    return (
                        "file",
                        f"I couldn't open {filename}, sir."
                    )

        except Exception as e:

            print(
                "File search error:",
                e
            )


    return None