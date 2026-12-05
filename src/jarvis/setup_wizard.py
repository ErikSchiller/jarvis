"""First-time setup: ask for the user's name and Claude API key, check the key works, write .env.

Run with:  python -m jarvis.setup_wizard   (the install scripts do this for you)
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ENV = Path.cwd() / ".env"
EXAMPLE = Path.cwd() / ".env.example"
KEY_URL = "https://console.anthropic.com/settings/keys"


def read_env(path: Path) -> list[str]:
    if path.exists():
        return path.read_text(encoding="utf-8").splitlines()
    if EXAMPLE.exists():
        return EXAMPLE.read_text(encoding="utf-8").splitlines()
    return []


def set_value(lines: list[str], key: str, value: str) -> list[str]:
    """Replace KEY=... (commented or not) or append it."""
    out, done = [], False
    for line in lines:
        bare = line.lstrip("# ").strip()
        if not done and bare.startswith(f"{key}="):
            out.append(f"{key}={value}")
            done = True
        else:
            out.append(line)
    if not done:
        out.append(f"{key}={value}")
    return out


def current(lines: list[str], key: str) -> str:
    for line in lines:
        if line.startswith(f"{key}="):
            return line.split("=", 1)[1].strip()
    return ""


def check_key(key: str) -> tuple[bool, str]:
    """Make one tiny, free call (list models) to see if the key is accepted."""
    try:
        import anthropic

        anthropic.Anthropic(api_key=key).models.list(limit=1)
        return True, "ok"
    except Exception as exc:  # wrong key, no internet, no credit…
        name = exc.__class__.__name__
        if "Authentication" in name or "PermissionDenied" in name:
            return False, "the key was refused — check you copied all of it"
        if "Connection" in name:
            return False, "no internet connection to api.anthropic.com"
        return False, f"{name}: {exc}"[:160]


def main() -> None:
    print("\n  Jarvis setup\n  ------------")
    lines = read_env(ENV)

    name = current(lines, "JARVIS_USER_NAME")
    if not name or name == "there":
        name = input("  Your first name (Jarvis will call you this): ").strip() or "there"
        lines = set_value(lines, "JARVIS_USER_NAME", name)

    key = current(lines, "ANTHROPIC_API_KEY")
    if key.startswith("sk-ant-") and len(key) > 20:
        ok, why = check_key(key)
        if ok:
            print("  Your API key is already set and works.")
        else:
            print(f"  The saved API key doesn't work: {why}")
            key = ""
    else:
        key = ""

    while not key:
        print(f"\n  Paste your Claude API key. Create one at {KEY_URL}")
        print("  (it starts with sk-ant-  — right-click to paste in this window)")
        entered = input("  API key: ").strip().strip('"').strip("'")
        if not entered.startswith("sk-ant-"):
            print("  That doesn't look like a Claude API key (it should start with sk-ant-). Try again.")
            continue
        print("  Checking the key…")
        ok, why = check_key(entered)
        if ok:
            key = entered
            print("  Key works.")
        else:
            print(f"  Problem: {why}")
            if input("  Save it anyway? (y/N): ").strip().lower() == "y":
                key = entered

    lines = set_value(lines, "ANTHROPIC_API_KEY", key)
    ENV.write_text("\n".join(lines) + "\n", encoding="utf-8")
    if os.name != "nt":
        ENV.chmod(0o600)
    print(f"\n  Saved settings to {ENV.name}. You're ready — start Jarvis with the start script.\n")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n  Setup cancelled.")
        sys.exit(1)
