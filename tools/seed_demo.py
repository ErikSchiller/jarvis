"""Fill Jarvis with a few example tasks, a note and memories for a demo or a video (fictional data).

Usage:  python tools/seed_demo.py           (only if you have no tasks yet)
        python tools/seed_demo.py --force   (add them anyway)
Windows: double-click demo-data.bat
"""
from __future__ import annotations

import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from jarvis.config import Settings  # noqa: E402
from jarvis.skills.notes import MemorySkill, NoteSkill  # noqa: E402
from jarvis.skills.tasks import TaskSkill  # noqa: E402
from jarvis.storage import Storage  # noqa: E402


def iso(d: datetime) -> str:
    return d.replace(tzinfo=None, second=0, microsecond=0).isoformat()


def main() -> None:
    s = Settings.load()
    db = Storage(s.db_path)
    tasks = TaskSkill(db, s.timezone, s.user_name)
    if tasks.open_tasks() and "--force" not in sys.argv:
        print("You already have tasks — nothing added. Use --force to add the examples anyway.")
        return
    now = datetime.now(s.timezone)
    created = now - timedelta(days=2)
    today = now.replace(second=0, microsecond=0)
    later_today = max(today + timedelta(hours=2), today.replace(hour=17, minute=0))
    if later_today.date() != today.date():
        later_today = today + timedelta(minutes=30)
    tasks.run("add_task", {"text": "Pay phone bill", "remind_at": iso(now - timedelta(days=1))}, created)
    tasks.run("add_task", {"text": "Finish the Data Visualization slides", "remind_at": iso(later_today)}, created)
    gym = today.replace(hour=18, minute=0) if now.hour < 18 else today.replace(hour=23, minute=30)
    tasks.run("add_task", {"text": "Gym", "remind_at": iso(gym), "repeat": "weekdays"}, created)
    tasks.run("add_task", {"text": "Buy protein"}, created)
    NoteSkill(db).run("save_note", {"title": "Jarvis ideas", "body": "Open it from my phone. Quiz me on my PDFs."}, now)
    MemorySkill(db).run("remember", {"fact": f"{s.user_name} studies at Schiller International University in Madrid"}, now)
    db.set_state("briefing_date", "")   # show the daily briefing on the next start
    print("Example data added. Start Jarvis to see your day.")


if __name__ == "__main__":
    main()
