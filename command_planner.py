import re


# =========================================================
# JARVIS NATURAL COMMAND PLANNER
# =========================================================

def clean_text(text):
    """Normalize punctuation and whitespace."""

    text = text.lower().strip()

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# =========================================================
# PROTECTED COMMANDS
# =========================================================

def is_protected_command(text):
    """
    Do not split commands containing internal 'and'
    that belong to a single request.
    """

    protected_starts = (

        "remember ",

        "remember that ",

        "please remember ",

        "to remember ",

        "i want you to remember ",

        "what do you remember",

        "what do you know"

    )

    return text.startswith(
        protected_starts
    )


# =========================================================
# SPLIT BY STRONG CONNECTORS
# =========================================================

def split_strong_connectors(text):

    # Strong connectors are safe to split.
    parts = re.split(

        r"\s+(?:and then|then)\s+",

        text,

        flags=re.IGNORECASE

    )

    output = []

    for part in parts:

        part = part.strip()

        if part:

            output.append(
                part
            )

    return output


# =========================================================
# SPLIT BY COMMAS
# =========================================================

def split_comma_commands(text):

    parts = [

        part.strip()

        for part in text.split(",")

        if part.strip()

    ]

    return parts


# =========================================================
# SPLIT SIMPLE "AND"
# =========================================================

def split_simple_and(text):

    if is_protected_command(
        text
    ):

        return [
            text
        ]

    # Don't split normal phrases containing "and".
    #
    # We mainly split when "and" is followed by
    # a recognizable action verb.

    pattern = re.compile(

        r"\s+and\s+"
        r"(?=(?:"
        r"open|"
        r"launch|"
        r"start|"
        r"run|"
        r"close|"
        r"quit|"
        r"stop|"
        r"terminate|"
        r"restart|"
        r"relaunch|"
        r"minimize|"
        r"minimise|"
        r"maximize|"
        r"restore|"
        r"switch|"
        r"go to|"
        r"bring up|"
        r"search|"
        r"play|"
        r"listen to|"
        r"put on|"
        r"check|"
        r"show|"
        r"find|"
        r"create|"
        r"make|"
        r"set|"
        r"increase|"
        r"decrease|"
        r"mute|"
        r"unmute|"
        r"refresh|"
        r"reload"
        r")\b)",

        flags=re.IGNORECASE

    )

    return [
        part.strip()
        for part in pattern.split(text)
        if part.strip()
    ]


# =========================================================
# PLAN COMMANDS
# =========================================================

def plan_commands(text):

    text = clean_text(
        text
    )

    if not text:

        return []


    # First split strong connectors.
    first_level = split_strong_connectors(
        text
    )


    final_commands = []


    for part in first_level:

        # Memory and conversational requests must stay intact.
        if is_protected_command(
            part
        ):

            final_commands.append(
                part
            )

            continue


        # Split comma-separated actions.
        comma_parts = split_comma_commands(
            part
        )


        for comma_part in comma_parts:

            # Split simple "and" only when the next
            # phrase looks like another command.
            and_parts = split_simple_and(
                comma_part
            )


            for command in and_parts:

                command = command.strip()

                if command:

                    final_commands.append(
                        command
                    )


    return final_commands


# =========================================================
# COMMAND DESCRIPTION
# =========================================================

def describe_plan(commands):

    if not commands:

        return "No commands detected."

    if len(commands) == 1:

        return (
            f"1 command detected: "
            f"{commands[0]}"
        )

    return (
        f"{len(commands)} commands detected:\n"
        +
        "\n".join(
            f"  {i + 1}. {command}"
            for i, command
            in enumerate(commands)
        )
    )


# =========================================================
# TEST
# =========================================================

if __name__ == "__main__":

    examples = [

        "open chrome and then open downloads",

        "close chrome, open vs code, and search google for esp32",

        "open calculator and open notepad",

        "remember that my favorite color is black",

        "play cinematic music and then open youtube",

        "open photoshop, then open my projects folder"

    ]


    for example in examples:

        commands = plan_commands(
            example
        )

        print(
            "\nInput:",
            example
        )

        print(
            describe_plan(
                commands
            )
        )