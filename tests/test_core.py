from jarvis.core import Jarvis
from jarvis.skills import HelpSkill, TaskSkill


def make(tmp_path):
    j = Jarvis()
    j.register(HelpSkill(j))
    j.register(TaskSkill(tmp_path / "tasks.json"))
    return j


def test_unknown_message(tmp_path):
    assert "don't know" in make(tmp_path).respond("make me a sandwich")


def test_empty_message(tmp_path):
    assert "help" in make(tmp_path).respond("   ")


def test_help_lists_skills(tmp_path):
    out = make(tmp_path).respond("help")
    assert "add task" in out


def test_task_flow(tmp_path):
    j = make(tmp_path)
    assert "Added task 1" in j.respond("add task write D3")
    assert "1. write D3" in j.respond("list tasks")
    assert "Done: write D3" in j.respond("done 1")
    assert "No open tasks" in j.respond("list tasks")


def test_tasks_persist(tmp_path):
    make(tmp_path).respond("add task remember me")
    assert "remember me" in make(tmp_path).respond("list tasks")


def test_done_out_of_range(tmp_path):
    assert "no task 5" in make(tmp_path).respond("done 5")
