"""scripts/llm_bench.py: the cost from `usage`, the budget stop from the ledger, the checks and the table – with a
stand-in for the API client (no network, no key)."""
import importlib.util
import json
import os
import types

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("llm_bench", os.path.join(ROOT, "scripts", "llm_bench.py"))
bench = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bench)

GOOD = {"prompt": "glowing paper lanterns drifting over a dark lake, warm amber light, slow ripples",
        "calm": "still water, faint mist", "wild": "storm gusts, lanterns tumbling", "world": "aurora", "fx": "",
        "fx_amt": 0.2, "strength": 0.3, "zoom": 0.004, "rot": 0.1, "hue": 1.0, "drift": 0.3, "beat_snap": "phrase",
        "hold_bars": 16}


class FakeStream:
    def __init__(self, text, usage):
        self.text, self.usage = text, usage

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def __iter__(self):
        yield types.SimpleNamespace(type="content_block_start")
        yield types.SimpleNamespace(type="content_block_delta", delta=types.SimpleNamespace(type="text_delta"))

    def get_final_message(self):
        return types.SimpleNamespace(content=[types.SimpleNamespace(type="text", text=self.text)],
                                     usage=types.SimpleNamespace(**self.usage), stop_reason="end_turn")


class FakeClient:
    def __init__(self):
        self.calls = []
        self.messages = types.SimpleNamespace(stream=self.stream)

    def stream(self, **kw):
        self.calls.append(kw)
        if "ratings" in json.dumps(kw["output_config"]["format"]["schema"]):
            n = len(json.loads(kw["messages"][0]["content"])["answers"])
            text = json.dumps({"ratings": [{"id": f"a{i}", "fit": 4, "imagery": 3, "control": 5} for i in range(n)]})
        else:
            text = json.dumps(GOOD)
        return FakeStream(text, {"input_tokens": 1000, "output_tokens": 200, "cache_read_input_tokens": 0,
                                 "cache_creation_input_tokens": 0})


def test_cost_from_usage():
    u = {"input_tokens": 1_000_000, "output_tokens": 1_000_000, "cache_read_input_tokens": 1_000_000,
         "cache_creation_input_tokens": 1_000_000}
    assert bench.cost("claude-haiku-5-5", u) == pytest.approx(0.10 + 0.50 + 0.01 + 0.125)
    assert bench.cost("claude-sonnet-5-5", u) == pytest.approx(2 + 10 + 0.10 + 2.5)
    assert bench.cost("claude-opus-5-5", u) == pytest.approx(4 + 20 + 0.20 + 5)


def test_ledger_counts_earlier_runs_and_stops(tmp_path):
    path = tmp_path / "ledger.jsonl"
    led = bench.Ledger(str(path), budget=1.0)
    led.add("r1", "x", "claude-opus-5-5", {"input_tokens": 0, "output_tokens": 45_000})  # 0.90 $
    again = bench.Ledger(str(path), budget=1.0)
    assert again.spent == pytest.approx(0.9)
    assert again.allows(0.1) and not again.allows(0.11)


def test_checks():
    case = bench.SCENES[0]
    ok = bench.check(json.dumps(GOOD), case, [])
    assert ok["valid"] and ok["in_range"] and ok["words_ok"] and ok["new"] and ok["auto"] == 1
    assert bench.check("not json", case, [])["auto"] == 0
    out = bench.check(json.dumps({**GOOD, "zoom": 0.5}), case, [])
    assert out["valid"] and not out["in_range"]
    assert not bench.check(json.dumps(GOOD), case, [GOOD["prompt"]])["new"]


def test_run_budget_stop_and_report(tmp_path, capsys):
    client = FakeClient()
    led = bench.Ledger(str(tmp_path / "ledger.jsonl"), budget=30)
    args = types.SimpleNamespace(runs=2, no_judge=False)
    configs = bench.CONFIGS[:2]
    scenes = bench.SCENES[:2]
    out = tmp_path / "run1"
    out.mkdir()
    bench.run(args, client, led, str(out), configs, scenes, ["short"])
    calls = bench.load(str(out / "calls.jsonl"))
    assert len(calls) == 8 and all(c["valid"] for c in calls)
    assert len(bench.load(str(out / "judge.jsonl"))) == 8           # 2 scenes × 2 rounds, 2 answers each
    req = client.calls[0]
    assert req["output_config"]["effort"] == "low" and "temperature" not in req
    text = bench.report(str(out))
    assert "haiku-low" in text and "4.00" in text                   # (4 + 3 + 5) / 3
    # a budget below the first worst case: nothing is asked
    tiny = bench.Ledger(str(tmp_path / "l2.jsonl"), budget=0.0001)
    out2 = tmp_path / "run2"
    out2.mkdir()
    n = len(client.calls)
    bench.run(args, client, tiny, str(out2), configs, scenes, ["short"])
    assert len(client.calls) == n and "Budget stop" in capsys.readouterr().out


def test_key_from_dream_env(monkeypatch, tmp_path):
    monkeypatch.delenv("DREAM_ANTHROPIC_API_KEY", raising=False)
    env = tmp_path / "dream.env"
    env.write_text("DREAM_PORT=7860\nDREAM_ANTHROPIC_API_KEY='abc'\n")
    monkeypatch.setenv("DREAM_ENV", str(env))
    assert bench.read_key() == "abc"
    env.write_text("DREAM_PORT=7860\n")
    assert bench.read_key() == ""
