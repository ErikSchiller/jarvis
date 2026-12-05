"""Setup wizard: writes .env correctly and never accepts a malformed key. The API check is faked."""
import pytest

from jarvis import setup_wizard as wiz


def test_set_value_replaces_commented_line():
    lines = ["# JARVIS_DB=~/x", "A=1"]
    assert wiz.set_value(lines, "JARVIS_DB", "/data") == ["JARVIS_DB=/data", "A=1"]


def test_set_value_appends_when_missing():
    assert wiz.set_value(["A=1"], "B", "2") == ["A=1", "B=2"]


def test_current_reads_value():
    assert wiz.current(["X=1", "ANTHROPIC_API_KEY= sk-ant-abc "], "ANTHROPIC_API_KEY") == "sk-ant-abc"
    assert wiz.current([], "X") == ""


@pytest.fixture
def folder(tmp_path, monkeypatch):
    monkeypatch.setattr(wiz, "ENV", tmp_path / ".env")
    monkeypatch.setattr(wiz, "EXAMPLE", tmp_path / ".env.example")
    (tmp_path / ".env.example").write_text("ANTHROPIC_API_KEY=sk-ant-...\nJARVIS_USER_NAME=Erik\n")
    return tmp_path


def run(monkeypatch, answers, key_ok=True):
    feed = iter(answers)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(feed))
    monkeypatch.setattr(wiz, "check_key", lambda key: (key_ok, "ok" if key_ok else "the key was refused"))
    wiz.main()


def test_first_run_rejects_bad_format_then_saves_good_key(folder, monkeypatch):
    run(monkeypatch, ["not-a-key", "sk-ant-api03-goodgoodgoodgood"])
    env = (folder / ".env").read_text()
    assert "ANTHROPIC_API_KEY=sk-ant-api03-goodgoodgoodgood" in env and "JARVIS_USER_NAME=Erik" in env


def test_refused_key_not_saved_unless_user_insists(folder, monkeypatch):
    run(monkeypatch, ["sk-ant-api03-refusedrefusedrefused", "y"], key_ok=False)
    assert "refusedrefused" in (folder / ".env").read_text()


def test_working_saved_key_is_kept_without_asking(folder, monkeypatch):
    (folder / ".env").write_text("ANTHROPIC_API_KEY=sk-ant-api03-alreadyalreadyalready\nJARVIS_USER_NAME=Erik\n")
    run(monkeypatch, [])                     # no input needed at all
    assert "alreadyalready" in (folder / ".env").read_text()


def test_asks_for_name_when_missing(folder, monkeypatch):
    (folder / ".env.example").write_text("ANTHROPIC_API_KEY=sk-ant-...\n")
    run(monkeypatch, ["Ana", "sk-ant-api03-goodgoodgoodgood"])
    assert "JARVIS_USER_NAME=Ana" in (folder / ".env").read_text()


def test_check_key_reports_refused_key(monkeypatch):
    import anthropic

    class Refuse:
        def __init__(self, api_key):
            pass

        class models:
            @staticmethod
            def list(limit=1):
                raise anthropic.AuthenticationError("bad", response=__import__("httpx").Response(401, request=__import__("httpx").Request("GET", "https://x")), body=None)

    monkeypatch.setattr(anthropic, "Anthropic", Refuse)
    ok, why = wiz.check_key("sk-ant-x")
    assert not ok and "refused" in why
