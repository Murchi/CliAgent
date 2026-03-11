import json
import sys
import anthropic
from executor import safe_run

# ANSI color codes — these make terminal text colored
GRAY   = "\033[90m"
GREEN  = "\033[32m"
RED    = "\033[31m"
YELLOW = "\033[33m"
RESET  = "\033[0m"

SYSTEM_PROMPT = """You are a CLI agent. The user gives you a plain English task.
Your job is to break it down into shell commands and execute them step by step.

Rules:
- Each response must be valid JSON — nothing else, no explanation outside the JSON.
- If you need to run a command, respond with:
  {"action": "run", "command": "<shell command>", "reason": "<why you're running this>"}
- If the task is complete, respond with:
  {"action": "done", "summary": "<what you did>"}
- If something went wrong and you cannot recover, respond with:
  {"action": "error", "message": "<what went wrong>"}

Keep commands simple and unix-compatible. One command at a time."""


class Agent:
    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.messages = []

    def _ask_claude(self) -> dict:
        response = self.client.messages.create(
            model="claude-opus-4-6",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=self.messages,
        )
        raw_text = response.content[0].text
        try:
            return json.loads(raw_text)
        except json.JSONDecodeError:
            return {"action": "error", "message": f"Claude returned unexpected output: {raw_text}"}

    def _add_message(self, role: str, content: str):
        self.messages.append({"role": role, "content": content})

    def run(self, task: str):
        print()
        self._add_message("user", task)

        while True:
            decision = self._ask_claude()
            action = decision.get("action")

            if action == "run":
                command = decision["command"]
                reason = decision.get("reason", "")

                # Print the command like a terminal prompt would show it
                print(f"{GRAY}$ {command}{RESET}")
                if reason:
                    print(f"{GRAY}# {reason}{RESET}")

                result = safe_run(command)

                # Print stdout directly — just like running the command yourself
                if result["stdout"]:
                    print(result["stdout"])

                # Print stderr to stderr, in red
                if result["stderr"]:
                    print(f"{RED}{result['stderr']}{RESET}", file=sys.stderr)

                # Show a small indicator if the command failed
                if result["exit_code"] != 0:
                    print(f"{RED}exited with code {result['exit_code']}{RESET}")

                output_summary = (
                    f"Command: {command}\n"
                    f"Exit code: {result['exit_code']}\n"
                    f"Stdout: {result['stdout']}\n"
                    f"Stderr: {result['stderr']}"
                )
                self._add_message("assistant", json.dumps(decision))
                self._add_message("user", output_summary)
                print()

            elif action == "done":
                print(f"{GREEN}✓ {decision.get('summary', 'Done.')}{RESET}")
                break

            elif action == "error":
                print(f"{RED}✗ {decision.get('message')}{RESET}", file=sys.stderr)
                break

            else:
                print(f"{YELLOW}? Unknown response: {decision}{RESET}")
                break
