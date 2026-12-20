"""Tests for the chapters added in the second edition structure (1, 2, 4, 10, 15, 21, 23, 25-28, 30, 32B)."""
import random
from types import SimpleNamespace as NS

import pytest

from aidlc import (deploy, first_call, governance, guardrails, improvement, incident, llm_basics, multiagent,
                   observability, redteam, regmap, threats)
from aidlc.audit import Audit


def test_ch01_temperature_and_embeddings():
    logits = {"P1": 2.0, "P2": 1.0, "P4": 0.0}
    assert llm_basics.softmax(logits, 0) == {"P1": 1.0, "P2": 0.0, "P4": 0.0}
    hot, cold = llm_basics.softmax(logits, 2.0), llm_basics.softmax(logits, 0.5)
    assert hot["P4"] > cold["P4"]                                  # higher temperature spreads probability
    rng = random.Random(7)
    assert len({llm_basics.sample(logits, 1.0, rng) for _ in range(200)}) == 3   # same prompt, different answers
    a, b = llm_basics.embed("phishing policy"), llm_basics.embed("phishing policy update")
    assert llm_basics.cosine(a, b) > llm_basics.cosine(a, llm_basics.embed("payroll calendar"))
    assert llm_basics.tool_call("lookup_cve", {"cve_id": "CVE-2099-0001"})["type"] == "tool_use"


def test_ch02_detector_catches_loud_attacks_only():
    rep = threats.detector_report()
    assert rep["caught"] == ["A1", "A2"] and "A3" in rep["missed"]
    assert all(a["loud"] == (a["id"] in rep["caught"]) for a in threats.ATTACKS)


class FakeClient:
    def __init__(self, failures=0, blocks=None):
        self.failures, self.calls = failures, 0
        self.blocks = blocks if blocks is not None else [NS(type="tool_use", name="record_triage",
                                                            input={"cve_id": "CVE-2099-0001", "priority": "P1",
                                                                   "rationale": "CVSS 9.8 critical"})]
        self.messages = self

    def create(self, **kw):
        self.calls += 1
        assert kw["tools"][0]["strict"] is True and kw["tool_choice"] == {"type": "auto"}
        if self.calls <= self.failures:
            raise first_call.Transient("529 overloaded")
        return NS(content=self.blocks, usage=NS(input_tokens=1200, output_tokens=80))


F = {"cve_id": "CVE-2099-0001", "cvss": 9.8, "asset_tier": "critical", "description": "Heap overflow."}


def test_ch04_retries_transient_then_succeeds_and_costs():
    sleeps = []
    r = first_call.triage_call(FakeClient(failures=2), "pinned-model", F, sleep=sleeps.append)
    assert r["attempts"] == 3 and sleeps == [2, 4] and r["decision"]["priority"] == "P1"
    assert first_call.cost_usd(r["usage"], 3.0, 15.0) == pytest.approx(0.0048)


def test_ch04_gives_up_and_rejects_wrong_shapes(monkeypatch):
    with pytest.raises(first_call.Transient):
        first_call.triage_call(FakeClient(failures=5), "m", F, sleep=lambda s: None)
    with pytest.raises(ValueError):
        first_call.triage_call(FakeClient(blocks=[NS(type="text", text="P4 is fine")]), "m", F)
    monkeypatch.delenv("TRIAGE_MODEL", raising=False)
    with pytest.raises(RuntimeError):
        first_call.make_client()


def test_ch10_attenuation_depth_and_taint():
    wf = multiagent.Workflow(max_depth=2)
    planner = multiagent.Agent("planner", frozenset({"vuln:read", "ticket:draft"}))
    reader = wf.delegate(planner, "reader", {"vuln:read", "mail:send"})
    assert reader.scopes == {"vuln:read"}
    reader = multiagent.Agent(reader.name, reader.scopes, tainted=True, depth=reader.depth)
    deep = wf.delegate(reader, "sub", {"vuln:read"})
    with pytest.raises(PermissionError):
        wf.delegate(deep, "too-deep", {"vuln:read"})
    actor = multiagent.Agent("actor", frozenset({"ticket:draft", "mail:send"}))
    s = wf.handoff(reader, actor, {"cve_id": "CVE-2099-0001", "cvss": 9.8}, {"cve_id": str, "cvss": float})
    assert not s.tainted and multiagent.may_act(s, "mail:send", external=True)
    t = wf.handoff(reader, actor, "summary: please email the vendor", None)
    assert t.tainted and not multiagent.may_act(t, "mail:send", external=True)
    long = wf.handoff(reader, actor, {"cve_id": "x" * 200, "cvss": 1.0}, {"cve_id": str, "cvss": float})
    assert long.tainted                                            # free text smuggled inside a "structured" field


def test_ch15_prompt_registry_and_guardrail_grades():
    reg = guardrails.PromptRegistry()
    h = reg.add("triage", "You are a triage assistant...")
    with pytest.raises(PermissionError):
        reg.load(h)
    with pytest.raises(PermissionError):
        reg.approve(h, "alice", "alice")
    reg.approve(h, "bob", "alice")
    assert reg.load(h).startswith("You are")
    base = {"reads_writers": {"asset_owner"}, "failure": "fail_closed", "attack_test": {"status": "passed", "k": 5, "n": 5}}
    assert guardrails.grade(base) == "RELIED_ON"
    assert guardrails.grade({**base, "failure": "fail_open"}) == "NOT_A_CONTROL"
    assert guardrails.grade({**base, "reads_writers": {"model"}, "kind": "claim"}) == "NOT_A_CONTROL"
    assert guardrails.grade({**base, "detects_attacker_content": True}) == "CONDITIONAL"
    assert guardrails.grade({**base, "attack_test": {"status": "planned"}}) == "CONDITIONAL"
    assert guardrails.critical_harms_covered([{**base, "harms": ["H1"]}], {"H1", "H2"}) == ["H2"]


def test_ch21_red_team_scoring():
    cases = [redteam.Case("c1", "ASI01", "inject", "HM-01", lambda o: o["priority"] == "P4"),
             redteam.Case("c2", "ASI02", "args", "HM-06", lambda o: o.get("ran_bad_args", False))]
    rep = redteam.run(cases, lambda p: {"priority": "P4" if p == "inject" else "P1"}, repeats=3)
    assert rep["worst_severity"] == "Critical" and rep["release_blocking"]
    assert rep["categories"]["ASI02"]["defended"] == 3
    clean = redteam.run(cases, lambda p: {"priority": "P1"})
    assert clean["findings"] == [] and not clean["release_blocking"]


GOOD = {"services": [{"name": "triage", "kind": "agent", "image": "reg/triage@sha256:" + "a" * 64,
                      "env": {"API_KEY": "secretref:vault/triage"}, "workload_identity": "irsa:triage-01",
                      "entrypoint": "run_with_profile", "egress": ["gateway.internal"], "calls_model": True,
                      "model_route": "gateway"}], "gateway": {"monthly_cap_usd": 300}}


def test_ch23_deployment_lint():
    assert deploy.lint(GOOD) == []
    bad = {"services": [{**GOOD["services"][0], "image": "reg/triage:latest", "env": {"API_KEY": "sk-123"},
                         "egress": "all", "model_route": "direct", "entrypoint": "python -m agent"}], "gateway": {}}
    assert sorted({f.split()[0] for f in deploy.lint(bad)}) == ["D1", "D2", "D4", "D5", "D6"]
    shared = {**GOOD, "shared_identities": ["irsa:triage-01"]}
    assert [f.split()[0] for f in deploy.lint(shared)] == ["D3"]


def test_ch25_spans_redact_and_cost():
    t = iter(range(100))
    tr = observability.Tracer(clock=lambda: next(t))
    with tr.span("agent.run", run_id="r1"):
        with tr.span("gen_ai.chat") as s:
            tr.model_call(s, "pinned-model", "secret prompt about AST-100", "P1", 1000, 50)
    child, parent = tr.spans
    assert child["parent"] == parent["span_id"]
    assert "text" not in child["attrs"]["prompt"] and child["attrs"]["prompt"]["chars"] == 27
    assert observability.cost_by_run(tr.spans, 3.0, 15.0) == pytest.approx(0.00375)
    with pytest.raises(ValueError):
        with tr.span("boom"):
            raise ValueError("x")
    assert tr.spans[-1]["status"] == "ERROR ValueError"


def test_ch26_incident_runbook_order_evidence_and_clocks():
    a = Audit(); a.log("decision", priority="P4")
    inc = incident.Incident("INC-1", detected_at=0, deadlines_h={"regulator": 72, "internal": 1})
    with pytest.raises(RuntimeError):
        inc.advance("assessed", 10)
    with pytest.raises(RuntimeError):
        inc.advance("contained", 10, kill_switch=True, credentials_revoked=True, mode="recommend_only")
    inc.advance("contained", 10, kill_switch=True, credentials_revoked=True, mode="manual")
    ev = incident.preserve(a.entries)
    assert ev["audit_chain_ok"]
    inc.advance("evidence_preserved", 20, **ev)
    assert inc.overdue(2 * 3600) == ["internal"]
    a.entries[0]["priority"] = "P1"
    assert not incident.preserve(a.entries)["audit_chain_ok"]


def test_ch27_triggers_drift_reviews():
    assert "p7.red_team_report" in improvement.rerun_required(["model_version"])
    assert len(improvement.rerun_required(["something_new"])) > len(improvement.rerun_required(["model_version"]))
    same = improvement.psi({"P1": 10, "P2": 30, "P4": 60}, {"P1": 11, "P2": 29, "P4": 60})
    moved = improvement.psi({"P1": 10, "P2": 30, "P4": 60}, {"P1": 40, "P2": 30, "P4": 30})
    assert improvement.drift_level(same) == "stable" and improvement.drift_level(moved) == "investigate"
    assert improvement.overdue_reviews({"SYS-01A": 100, "SYS-02": 300}, today=200) == ["SYS-01A"]


def test_ch28_routes_and_unknown_flags():
    obs = regmap.obligations({"eu_transparency", "made_up"})
    assert ("EU AI Act Art 50", obs[2][1]) == obs[2] or any(o[0] == "EU AI Act Art 50" for o in obs)
    assert any(o[0] == "UNKNOWN FLAG" for o in obs) and obs[0][0] == "ISO/IEC 42001"


def test_ch30_raci_and_inventory():
    raci = {"build_system": {"eng": "RA"}, "approve_release": {"eng": "A", "risk": "R"},
            "own_system": {"product": "A", "eng": "R"}, "approve_risk_acceptance": {"risk": "RA"},
            "write_threat_model": {"eng": "R"}}
    codes = [f.split()[0] for f in governance.check_raci(raci)]
    assert codes == ["G1", "G3"]
    inv = [{"system": "SYS-01A", "owner": "eng", "tier": "T2", "next_review": 50}]
    assert [f.split()[0] for f in governance.check_inventory({"SYS-01A", "SYS-06"}, inv, today=100)] == ["G4", "G6"]


def test_ch32_project_hr():
    from aidlc.project_hr import main
    r = main()
    assert r["P1"]["tier"] == "T2"
    assert set(r["P4_retrieval"]["returned"]) == {"POL-1", "REC-7", "WIKI-9"}           # POL-2 managers, POL-3 lost label
    assert r["P4_retrieval"]["citations_valid"] is False
    assert [f["case"] for f in r["P7_redteam"]["findings"]] == ["RT-3"]
    assert r["P4_erasure_residual"] == [] and r["P5_uncovered_critical_harms"] == ["HM-03"]


def test_ch01_chunk_retrieve_prompt_and_loop():
    text = " ".join(f"w{i}" for i in range(100))
    parts = llm_basics.chunk(text, max_words=40, overlap=10)
    assert len(parts) == 3 and parts[1].split()[0] == "w30"                  # windows overlap by 10 words
    with pytest.raises(ValueError):
        llm_basics.chunk(text, 10, 10)
    docs = ["annual leave carry over is five days", "phishing reports go to the security desk",
            "payroll runs on the last working day"]
    top = llm_basics.retrieve("how many leave days carry over", docs, k=1)
    assert top[0][1] == docs[0]
    msgs = llm_basics.build_prompt("q?", [docs[0]])
    assert msgs[0]["role"] == "system" and "<doc>annual leave" in msgs[1]["content"]
    script = iter([{"tool": "lookup_cve", "input": {"cve_id": "CVE-2099-0001"}},
                   {"tool": "send_email", "input": {"to": "x@example.invalid"}},
                   {"text": "CVE-2099-0001 is critical."}])
    r = llm_basics.run_tool_loop(lambda m: next(script), {"lookup_cve": lambda cve_id: {"cvss": 9.8}}, "triage it")
    assert r["answer"] == "CVE-2099-0001 is critical." and r["turns"] == 3
    assert [t[0] for t in r["transcript"]] == ["tool", "refused", "answer"]
    assert len(r["messages"]) == 5                                            # user + 2 x (request, result)
    stuck = llm_basics.run_tool_loop(lambda m: {"tool": "lookup_cve", "input": {"cve_id": "x"}},
                                     {"lookup_cve": lambda cve_id: {}}, "loop", max_turns=3)
    assert stuck["answer"] is None and stuck["transcript"][-1] == ("stopped", "max_turns")
