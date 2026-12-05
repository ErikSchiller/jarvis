from conftest import FakeClient, text, tool

from jarvis.brain import Brain, normalise
from jarvis.skills.base import Skill


class Echo(Skill):
    name = "echo"
    tools = [{"name": "echo", "description": "echo", "input_schema": {"type": "object", "properties": {}}}]

    def run(self, tool, args, now):
        return f"echoed {args.get('x')}"


def test_plain_reply_is_saved(settings, db):
    brain = Brain(settings, db, [], client=FakeClient(text("Hi Erik")))
    out = brain.reply("hello")
    assert out == {"reply": "Hi Erik", "actions": []}
    assert [m["role"] for m in db.recent_messages()] == ["user", "assistant"]


def test_history_is_sent_back(settings, db):
    client = FakeClient(text("one"), text("two"))
    brain = Brain(settings, db, [], client=client)
    brain.reply("first")
    brain.reply("second")
    sent = client.messages.calls[1]["messages"]
    assert [m["content"] for m in sent] == ["first", "one", "second"]


def test_system_prompt_has_name_and_time(settings, db):
    client = FakeClient(text("ok"))
    Brain(settings, db, [], client=client).reply("hi")
    system = client.messages.calls[0]["system"]
    assert "Erik" in system and "Europe/Madrid" in system


def test_tool_loop(settings, db):
    client = FakeClient(tool("echo", {"x": 5}), text("Done, echoed."))
    out = Brain(settings, db, [Echo(db)], client=client).reply("echo 5")
    assert out["reply"] == "Done, echoed."
    assert out["actions"][0]["result"] == "echoed 5"
    tool_result = client.messages.calls[1]["messages"][-1]["content"][0]
    assert tool_result["type"] == "tool_result" and tool_result["content"] == "echoed 5"


def test_unknown_tool_reports_error(settings, db):
    client = FakeClient(tool("nope", {}), text("sorry"))
    out = Brain(settings, db, [], client=client).reply("x")
    assert out["actions"][0]["result"].startswith("Error")


def test_normalise_merges_and_starts_with_user():
    msgs = [{"role": "assistant", "content": "a"}, {"role": "user", "content": "b"}, {"role": "user", "content": "c"}]
    assert normalise(msgs) == [{"role": "user", "content": "b\n\nc"}]


def test_missing_key_is_clear(settings, db):
    import dataclasses, pytest
    with pytest.raises(RuntimeError, match="ANTHROPIC_API_KEY"):
        Brain(dataclasses.replace(settings, api_key=None), db, [])


def test_assistant_turn_sent_back_has_only_api_fields(settings, db):
    """Regression test for DEF-05: real SDK blocks carry extra None fields the API refuses."""
    from anthropic.types import Message, TextBlock, ToolUseBlock, Usage

    real = Message(
        id="m1", type="message", role="assistant", model="x", stop_reason="tool_use", stop_sequence=None,
        usage=Usage(input_tokens=1, output_tokens=1),
        content=[TextBlock(type="text", text="On it."), ToolUseBlock(type="tool_use", id="t1", name="echo", input={"x": 1})],
    )
    client = FakeClient(real, text("Done."))
    Brain(settings, db, [Echo(db)], client=client).reply("echo 1")
    assistant = client.messages.calls[1]["messages"][-2]["content"]
    assert assistant == [
        {"type": "text", "text": "On it."},
        {"type": "tool_use", "id": "t1", "name": "echo", "input": {"x": 1}},
    ]
