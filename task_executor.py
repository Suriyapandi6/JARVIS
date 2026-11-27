import time
import re


# =========================================================
# JARVIS TASK EXECUTOR
# =========================================================
#
# Executes a sequence of already-understood JARVIS commands.
#
# Example:
#
#   Open Chrome, then open YouTube
#
# becomes:
#
#   1. open chrome
#   2. open youtube
#
# The actual computer/application actions are handled by
# main.py through its existing execute_command() function.
# =========================================================


# =========================================================
# SETTINGS
# =========================================================

TASK_DELAY = 0.5


# =========================================================
# SPLIT TASK INTO COMMANDS
# =========================================================

def split_task(task):

    if not task:
        return []

    task = str(task).strip().lower()

    # Normalize common spoken phrases
    task = re.sub(
        r"\s+",
        " ",
        task
    ).strip()

    # Remove JARVIS wake word
    task = re.sub(
        r"\bjarvis\b",
        "",
        task
    ).strip()

    # -----------------------------------------------------
    # Split on "and then"
    # -----------------------------------------------------

    parts = re.split(
        r"\s+(?:and then|then)\s+",
        task
    )

    final_parts = []

    for part in parts:

        part = part.strip()

        if not part:
            continue

        # -------------------------------------------------
        # Commands that commonly contain "and"
        # -------------------------------------------------

        protected_commands = [

            "remember ",
            "remember that ",
            "type ",
            "write ",
            "play ",
            "listen to ",
            "put on "

        ]

        if any(
            part.startswith(prefix)
            for prefix in protected_commands
        ):

            final_parts.append(
                part
            )

            continue

        # -------------------------------------------------
        # Split ordinary command chains using "and"
        # -------------------------------------------------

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
# CHECK WHETHER THIS IS A MULTI-STEP TASK
# =========================================================

def is_multi_step_task(text):

    commands = split_task(
        text
    )

    return len(commands) > 1


# =========================================================
# CREATE TASK PLAN
# =========================================================

def create_task_plan(text):

    commands = split_task(
        text
    )

    return commands


# =========================================================
# EXECUTE TASK
# =========================================================

def execute_task(
    text,
    command_executor=None,
    delay=TASK_DELAY
):

    commands = create_task_plan(
        text
    )

    if not commands:

        return {
            "success": False,
            "completed": [],
            "failed": [],
            "commands": []
        }

    completed = []
    failed = []

    for command in commands:

        try:

            print(
                f"\nTask step {len(completed) + len(failed) + 1}:"
                f" {command}"
            )

            # -------------------------------------------------
            # If main.py supplied its command executor,
            # use it.
            # -------------------------------------------------

            if command_executor is None:

                # We cannot execute computer actions directly
                # without main.py's command system.
                failed.append(
                    command
                )

                continue

            result = command_executor(
                command
            )

            # -------------------------------------------------
            # Determine whether the command was handled
            # -------------------------------------------------

            if result:

                completed.append(
                    command
                )

            else:

                failed.append(
                    command
                )

            time.sleep(
                delay
            )

        except Exception as e:

            print(
                f"Task step error: {e}"
            )

            failed.append(
                command
            )

    return {

        "success":
            len(failed) == 0,

        "completed":
            completed,

        "failed":
            failed,

        "commands":
            commands
    }


# =========================================================
# EXECUTE MULTIPLE COMMANDS
# =========================================================

def execute_steps(
    commands,
    command_executor=None,
    delay=TASK_DELAY
):

    if not commands:

        return {

            "success": False,

            "completed": [],

            "failed": [],

            "commands": []

        }

    completed = []
    failed = []

    for command in commands:

        command = str(
            command
        ).strip()

        if not command:
            continue

        try:

            print(
                f"\nTask step:"
                f" {command}"
            )

            if command_executor is None:

                failed.append(
                    command
                )

                continue

            result = command_executor(
                command
            )

            if result:

                completed.append(
                    command
                )

            else:

                failed.append(
                    command
                )

            time.sleep(
                delay
            )

        except Exception as e:

            print(
                f"Task execution error: {e}"
            )

            failed.append(
                command
            )

    return {

        "success":
            len(failed) == 0,

        "completed":
            completed,

        "failed":
            failed,

        "commands":
            list(commands)

    }


# =========================================================
# SIMPLE TASK STATUS
# =========================================================

def task_summary(result):

    if not result:

        return "No task was executed."

    completed = result.get(
        "completed",
        []
    )

    failed = result.get(
        "failed",
        []
    )

    if failed:

        return (
            f"Completed {len(completed)} "
            f"step(s), but "
            f"{len(failed)} step(s) failed."
        )

    return (
        f"Task completed successfully "
        f"with {len(completed)} step(s)."
    )


# =========================================================
# MODULE TEST
# =========================================================

if __name__ == "__main__":

    print(
        "\nJARVIS Task Executor"
    )

    print(
        "===================="
    )

    test_command = (
        "open chrome and then "
        "open youtube and then "
        "open calculator"
    )

    print(
        "\nTest command:"
    )

    print(
        test_command
    )

    print(
        "\nDetected steps:"
    )

    steps = create_task_plan(
        test_command
    )

    for index, step in enumerate(
        steps,
        start=1
    ):

        print(
            f"{index}. {step}"
        )

    print(
        "\nTask executor module OK."
    )