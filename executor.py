import subprocess


# Commands that could be destructive — we'll ask the user before running these
DANGEROUS_PREFIXES = ("rm ", "sudo ", "mkfs", "dd ", "chmod ", "chown ", "> /")


def is_dangerous(command: str) -> bool:
    """Check if a command looks risky."""
    return any(command.strip().startswith(prefix) for prefix in DANGEROUS_PREFIXES)


def run_command(command: str) -> dict:
    """
    Run a shell command and return its output.

    Returns a dict with:
      - stdout: normal output
      - stderr: error output
      - exit_code: 0 means success, anything else means failure
    """
    result = subprocess.run(
        command,
        shell=True,
        capture_output=True,  # don't print to terminal — capture it
        text=True,            # return strings, not bytes
        timeout=30,           # give up after 30 seconds
    )
    return {
        "stdout": result.stdout.strip(),
        "stderr": result.stderr.strip(),
        "exit_code": result.returncode,
    }


def safe_run(command: str) -> dict:
    """
    Run a command, but ask the user first if it looks dangerous.
    """
    if is_dangerous(command):
        print(f"\n  Warning: This command looks risky: {command}")
        answer = input("  Run it anyway? (yes/no): ").strip().lower()
        if answer != "yes":
            return {
                "stdout": "",
                "stderr": "User declined to run this command.",
                "exit_code": 1,
            }

    return run_command(command)
