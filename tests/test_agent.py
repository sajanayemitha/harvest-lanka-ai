"""Agent tests. A fake LLM returns fixed tool choices, so no network and no key."""
import json

import pytest

from agent import graph as g


class FakeLLM:
    """Returns the next scripted reply each time it is called."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.calls = 0

    def __call__(self, messages):
        self.calls += 1
        if self.replies:
            return self.replies.pop(0)
        return json.dumps({"tool": "finish", "args": {}})


@pytest.fixture(autouse=True)
def traces_in_tmp(tmp_path, monkeypatch):
    """Keep test runs out of the real traces/ folder."""
    monkeypatch.setattr(g, "TRACE_DIR", tmp_path / "traces")


def test_runs_one_tool_then_finishes(tmp_path):
    llm = FakeLLM([
        json.dumps({"tool": "fertiliser_calculator",
                    "args": {"rate_kg_per_acre": 50, "field_size": 2, "unit": "acres"}}),
        json.dumps({"tool": "finish", "args": {}}),
    ])
    out = g.run_agent("How much urea for two acres at 50 kg per acre?", llm=llm)

    assert len(out["tool_results"]) == 1
    assert out["tool_results"][0]["total_kg"] == 100.0
    assert out["trace"][-1]["step"] == "finish"


def test_trace_file_is_written(tmp_path):
    llm = FakeLLM([json.dumps({"tool": "finish", "args": {}})])
    g.run_agent("anything", llm=llm)

    written = list((tmp_path / "traces").glob("run-*.json"))
    assert len(written) == 1
    record = json.loads(written[0].read_text(encoding="utf-8"))
    assert record["question"] == "anything"


def test_step_limit_stops_a_looping_llm():
    # This LLM never says finish. Only MAX_STEPS stops it.
    llm = FakeLLM([json.dumps({"tool": "fertiliser_calculator",
                               "args": {"rate_kg_per_acre": 1, "field_size": 1}})] * 50)
    out = g.run_agent("loop forever", llm=llm)

    assert out["step_count"] <= g.MAX_STEPS + 1
    assert len(out["tool_results"]) < 50


def test_bad_arguments_are_rejected_not_run():
    llm = FakeLLM([
        json.dumps({"tool": "fertiliser_calculator",
                    "args": {"rate_kg_per_acre": "fifty", "field_size": 2}}),
        json.dumps({"tool": "finish", "args": {}}),
    ])
    out = g.run_agent("a bad call", llm=llm)

    assert "error" in out["tool_results"][0]
    assert "must be a number" in out["tool_results"][0]["error"]


def test_unreadable_reply_ends_the_run():
    llm = FakeLLM(["sorry, I cannot do that"])
    out = g.run_agent("a broken reply", llm=llm)

    assert out["trace"][0]["step"] == "decide"
    assert "error" in out["trace"][0]


def test_officer_request_is_only_a_draft(tmp_path, monkeypatch):
    monkeypatch.setattr(g.tools.config, "DB_PATH", str(tmp_path / "test.sqlite"))
    llm = FakeLLM([
        json.dumps({"tool": "officer_request",
                    "args": {"summary": "SYNTHETIC test",
                             "details": "SYNTHETIC fictional request"}}),
        json.dumps({"tool": "finish", "args": {}}),
    ])
    out = g.run_agent("send an officer request", llm=llm)

    draft = out["pending_confirmation"]
    assert draft is not None
    assert draft["status"] == "awaiting_confirmation"

    # Nothing is saved until the user confirms, and that happens outside the graph.
    assert g.confirm_officer_request(draft, approved=False)["saved"] is False
    assert g.confirm_officer_request(draft, approved=True)["saved"] is True
