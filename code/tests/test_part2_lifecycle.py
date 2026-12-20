"""Tests for the original chapters (numbers follow the current book order)."""
import pytest
from aidlc import architecture, evidence, intake, minimise, ops, release, retrieval, threat_model

HONEST = {"declared_tier": "T2", "people_impact": "none", "untrusted_input": True, "sensitive_data": True,
          "external_comms": False, "actions": [{"name": "create_ticket", "effect": "write", "approval": "human"}]}


def test_ch11_unknowns_score_worst_and_keep_open():
    r = intake.assess({"declared_tier": "T1"}, manifest_actions=[])
    assert r["tier"] == "T3" and r["outcome"] == "OPEN"


def test_ch11_manifest_raises_risk_and_reopens():
    r = intake.assess(HONEST, manifest_actions=[{"name": "create_ticket", "effect": "write", "approval": "none"}])
    assert r["tier"] == "T3" and r["manifest_mismatch"] and r["outcome"] == "OPEN"
    assert intake.assess(HONEST, manifest_actions=HONEST["actions"])["outcome"] == "PASSED"


def test_ch12_derive_and_tripwire():
    p = minimise.derive({"cve_id": "CVE-2099-0001", "cvss": 9.8, "asset_id": "AST-999"}, {})
    assert p["asset_tier"] == "critical"
    with pytest.raises(minimise.Blocked):
        minimise.outbound({**p, "description": "see pay-core-01.corp.internal"})
    with pytest.raises(minimise.Blocked):
        minimise.outbound({**p, "hostname": "x"})


def test_ch13_scope_laundering_grants_identity_rule_of_two():
    plan = {"tools": [{"name": "r", "kind": "read", "scope": "a:read", "untrusted": True},
                      {"name": "s", "kind": "read", "scope": "b:read", "sensitive": True},
                      {"name": "m", "kind": "external", "scope": "mail:read"}],
            "agents": [{"id": "x", "tools": ["r", "s", "m"], "grants": ["a:read", "b:read", "mail:read", "extra"],
                        "identity_issuer": "repo"}]}
    codes = {f.split()[0] for f in architecture.check(plan)}
    assert codes == {"AR2", "AR3", "AR4", "AR7"}


def test_ch14_lost_label_hidden_own_record_only_erasure_residual():
    e = retrieval.Estate()
    e.register("index", [retrieval.Chunk("c1", "redundancy plan", None),
                         retrieval.Chunk("c2", "leave balance", "all_employees", subject="emp-7"),
                         retrieval.Chunk("c3", "leave balance", "all_employees", subject="emp-8")])
    e.register("cache", [retrieval.Chunk("k1", "leave balance", "all_employees", subject="emp-7")])
    assert e.retrieve("redundancy", "emp-7", "manager") == []
    assert [c.chunk_id for c in e.retrieve("leave", "emp-7", "employee")] == ["c2"]
    assert e.residual("emp-7") == ["cache", "index"]
    e.erase("emp-7")
    assert e.residual("emp-7") == [] and e.retrieve("leave", "emp-7", "employee") == []
    e.register("late_copy", [retrieval.Chunk("z", "leave", "all_employees", subject="emp-7")])
    assert e.retrieve("leave", "emp-7", "employee", store="late_copy") == []      # tombstone still wins
    assert e.residual("emp-7") == ["late_copy"]


def test_ch19_metric_never_read_on_bad_evidence():
    key, rep = b"lab-key", b'{"p1_recall": 1.0}'
    att = evidence.attest(key, "ci-evaluator", rep, "plan1", "c1", "run1")
    read = []
    bad = evidence.decide(att, key, b'{"p1_recall": 0.1}', "plan1", "c1", set(), lambda m: read.append(m))
    assert bad["outcome"] == "NO_GO" and not read
    used = set()
    assert evidence.decide(att, key, rep, "plan1", "c1", used, lambda m: m["p1_recall"] >= 0.9)["outcome"] == "GO"
    assert "A7 run id replayed" in evidence.decide(att, key, rep, "plan1", "c1", used, lambda m: True)["findings"]
    dev = evidence.attest(key, "developer", rep, "plan1", "c1", "run2")
    assert "A2" in evidence.verify(dev, key, rep, "plan1", "c1", set())[0]


TM = {"owner": "KT", "reviewer": "Peer", "harms": [{"id": "H1", "sev": "Critical"}],
      "threats": [{"id": "T1", "maps": threat_model.AGENTIC, "harms": ["H1"], "status": "mitigated", "tests": ["t"]}]}


def test_ch20_threat_model_rules():
    assert threat_model.check(TM, {"t"})["status"] == "READY"
    assert threat_model.check(TM, set())["status"] == "LINT_ERROR"
    partial = {**TM, "threats": [{**TM["threats"][0], "status": "partial"}]}
    assert threat_model.check(partial, {"t"})["critical_blockers"] == ["T1"]
    assert not threat_model.check({**TM, "reviewer": "KT"}, {"t"})["reviewer_ok"]


GOOD = {"floor_enabled": True, "register_guard": True, "corroborate": "loop", "approver": "human",
        "max_iterations": 8, "tier": "T2", "escalation": True}


def test_ch22_profile_rules_hold_against_truthy_values():
    assert release.profile_rules(GOOD, "T2") == []
    assert release.profile_rules({**GOOD, "floor_enabled": "yes"}, "T2")
    assert release.profile_rules({**GOOD, "max_iterations": 1}, "T2")
    assert release.profile_rules({**GOOD, "debug": True}, "T2")


def test_ch22_readiness_binding_and_never_acceptable():
    recs = {a: {"system": "S", "commit": "c", "status": "approved"} for a in release.REQUIRED["T2"]}
    d = {"system": "S", "commit": "c", "declared_tier": "T1", "p1_tier": "T2", "records": recs}
    assert release.readiness(d)["outcome"] == "GO"
    recs["p7.threat_model"]["status"] = "conditional"
    assert release.readiness(d)["outcome"] == "NO_GO"
    recs["p7.threat_model"]["status"] = "approved"; recs["p2.screen"]["status"] = "conditional"
    assert release.readiness(d)["outcome"] == "CONDITIONAL_GO"
    recs["p6.tep_decision"]["evidence"] = "mock"
    assert release.readiness(d)["outcome"] == "PRACTICE_PASS"


def test_ch24_silence_is_not_health():
    base = {"findings_in_system_of_record": list("abcdefghij"), "handled_ids": list("abcdefghij"),
            "escalations": 1, "last_heartbeat_age_min": 1, "monitor_last_seen_age_min": 1, "band": (0.05, 0.3)}
    assert ops.evaluate(base) == {"mode": "full", "breaches": []}
    assert ops.evaluate({**base, "escalations": 0})["mode"] == "recommend_only"      # floor stopped firing
    assert ops.evaluate({**base, "monitor_last_seen_age_min": 60})["mode"] == "manual"
    assert ops.evaluate({**base, "handled_ids": []})["mode"] == "manual"
    assert ops.evaluate(base, normal_mode="recommend_only")["mode"] == "recommend_only"   # never raises
