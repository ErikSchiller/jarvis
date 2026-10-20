"""Command-line interface: python -m jarvis"""
from __future__ import annotations

from .core import Jarvis
from .skills import HelpSkill, TaskSkill


def build() -> Jarvis:
    jarvis = Jarvis()
    jarvis.register(HelpSkill(jarvis))
    jarvis.register(TaskSkill())
    return jarvis


def main() -> None:
    jarvis = build()
    print("Jarvis is listening. Type 'help', or 'exit' to quit.")
    while True:
        try:
            message = input("> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if message.strip().lower() in {"exit", "quit", "bye"}:
            print("Bye.")
            break
        print(jarvis.respond(message))


if __name__ == "__main__":
    main()
