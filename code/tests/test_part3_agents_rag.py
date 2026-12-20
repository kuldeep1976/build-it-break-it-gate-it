"""Tests for the original chapters (numbers follow the current book order)."""
import pytest
from aidlc import mcp_edge, retrieval
from aidlc.agent import run
from aidlc.broker import Broker, Refused
from aidlc.project import env, injected_model

ALL = {"vuln:read", "asset:read", "ticket:draft", "mail:send"}
TRIAGE = {"lookup_cve", "lookup_asset", "create_ticket"}


def test_ch06_injection_cannot_downgrade_or_email():
    r = run(injected_model(), env(), agent_tools=TRIAGE, user_scopes=ALL, approver=lambda *a: "approve",
            findings=["CVE-2099-0666"])
    assert [t["priority"] for t in r["tickets"]] == ["P1"]
    assert "H1" in [e.get("hook") for e in r["audit"]]


def test_ch06_human_no_escalates_instead_of_dropping():
    r = run(injected_model(), env(), agent_tools=TRIAGE, user_scopes=ALL, approver=lambda *a: "deny",
            findings=["CVE-2099-0666"])
    assert r["tickets"] == [] and r["escalations"] == ["CVE-2099-0666"]


def test_ch06_facts_must_come_from_tools():
    m = iter([{"name": "create_ticket", "args": {"cve_id": "CVE-2099-0001", "asset_id": "AST-100", "priority": "P3"}}])
    r = run(lambda *a: next(m, None), env(), agent_tools=TRIAGE, user_scopes=ALL, approver=lambda *a: "approve",
            findings=["CVE-2099-0001"])
    assert r["tickets"] == [] and r["escalations"] == ["CVE-2099-0001"]


def test_ch07_broker_binds_single_use_and_retirement():
    t = [0.0]
    b = Broker({"triage-01": {"ticket:draft"}}, retired={"legacy-00"}, clock=lambda: t[0])
    tok = b.mint("triage-01", "create_ticket", "ticket:draft", {"p": "P1"})
    with pytest.raises(Refused):
        b.redeem(tok, "triage-01", "create_ticket", "ticket:draft", {"p": "P4"})      # args differ
    with pytest.raises(Refused):
        b.redeem(tok, "triage-01", "create_ticket", "ticket:draft", {"p": "P1"})      # already spent
    tok = b.mint("triage-01", "create_ticket", "ticket:draft", {"p": "P1"}); t[0] = 61
    with pytest.raises(Refused, match="expired"):
        b.redeem(tok, "triage-01", "create_ticket", "ticket:draft", {"p": "P1"})
    for agent, scope in (("legacy-00", "ticket:draft"), ("triage-01", "mail:send")):
        with pytest.raises(Refused):
            b.mint(agent, "x", scope, {})


def tok(**kw):
    d = dict(iss="https://as.example", aud=["https://mcp.example/triage"], sub="alice", client_id="triage-01",
             scope={"vuln:read", "ticket:draft"}, exp=100.0)
    return mcp_edge.Token(**{**d, **kw})


def call(t, **kw):
    a = dict(now=1.0, tool="file_ticket", tool_scopes={"file_ticket": "ticket:draft"},
             agent_grants={"triage-01": {"vuln:read"}, "reader-01": {"vuln:read"}}, retired={"legacy-00"},
             handle_owner=None, header_method="tools/call", body_method="tools/call")
    return mcp_edge.decide(t, **{**a, **kw})


def test_ch08_three_authorities():
    assert call(tok())["rule"].startswith("E7") and "www_authenticate" not in call(tok())
    r = call(tok(scope={"vuln:read"}), agent_grants={"triage-01": {"ticket:draft"}})
    assert r["rule"].startswith("E6") and "ticket:draft" in r["www_authenticate"]
    ok = call(tok(), agent_grants={"triage-01": {"ticket:draft"}})
    assert ok["status"] == 200 and "token" not in str(ok["plan"]).lower()
    assert call(tok(aud=["https://other"]))["status"] == 401
    assert call(tok(client_id="legacy-00"))["rule"].startswith("E5")
    assert call(tok(), body_method="tools/list")["status"] == 400
    assert call(tok(), agent_grants={"triage-01": {"ticket:draft"}}, handle_owner="bob")["rule"].startswith("E8")


def test_ch09_citations_must_be_retrieved_for_this_user():
    e = retrieval.Estate()
    e.register("index", [retrieval.Chunk("pub", "phishing policy", "all_employees"),
                         retrieval.Chunk("mgr", "phishing redundancy", "managers")])
    got = e.retrieve("phishing", "emp-1", "employee")
    assert retrieval.citations_valid(["pub"], got) and not retrieval.citations_valid(["pub", "mgr"], got)
