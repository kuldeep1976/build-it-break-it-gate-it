"""Tests for the original chapters (numbers follow the current book order)."""
import pytest
from aidlc import anchors, live, pins, testref

REG = {"MANAGE 1.1", "MANAGE 2.4", "MAP 4.2"}
REV = [{"artefact": "release_profile", "id": "MANAGE 2.4", "verdict": "mismatch"},
       {"artefact": "release_profile", "id": "MANAGE 1.1", "verdict": "fits"},
       {"artefact": "guardrails", "id": "MAP 4.2", "verdict": "partial"}]


def test_ch29_anchor_lint():
    f = anchors.lint({"release_profile": ["NIST MANAGE 2.4"], "guardrails": ["NIST AI RMF 1.0 MAP 4.2"]}, REG, REV)
    assert [x.split()[0] for x in f] == ["A2", "A5", "A6"]
    assert anchors.lint({"release_profile": ["NIST AI RMF 1.0 MANAGE 1.1"]}, REG, REV) == []
    assert anchors.lint({}, REG, REV + REV[:1])[0].startswith("A0")


def test_ch31_testref_ast_not_regex(tmp_path):
    (tmp_path / "t").mkdir()
    (tmp_path / "t" / "test_a.py").write_text('"""\ndef test_in_doc():\n"""\nclass TestK:\n    def test_m(self):\n        pass\n')
    assert testref.ref_ok("repo:t::TestK::test_m", tmp_path)
    assert not testref.ref_ok("repo:t::test_in_doc", tmp_path)
    (tmp_path / "root").mkdir()
    assert testref.ref_ok("repo:t::TestK::test_m", tmp_path)
    assert not testref.ref_ok("repo:../t::TestK::test_m", tmp_path / "root")          # sibling folder: escape


def test_ch31_pins_and_write_policy():
    good = b"bundle"
    p = {"b.md": pins.check_source("b.md", good, {}, tofu=True)}
    assert pins.check_source("b.md", good, p)
    for args in (("b.md", b"edited", p), ("c.md", good, p)):
        with pytest.raises(pins.Refused):
            pins.check_source(*args)
    assert not pins.may_write("tools/assemble.py", "x", ["tools/"])
    assert pins.may_write("tools/registry.yaml", "x", ["tools/registry.yaml"])
    assert not pins.may_write("tools/registry.yamlx", "x", ["tools/registry.yaml"])
    assert not pins.may_write("labs/other/a.py", "x", [])


def test_ch32_project_end_to_end():
    from aidlc.project import main
    r = main()
    assert r["P1"]["tier"] == "T2" and r["P3"] == "READY" and r["P6"]["gate"]["verdict"] == "PASS"
    assert [t["priority"] for t in r["P5"]["tickets"]] == ["P1"] and r["P5"]["escalations"] == ["CVE-2099-0002"]
    assert r["P8"]["outcome"] == "PRACTICE_PASS" and r["P9"]["mode"] == "manual"


def test_ch33_live_adapter_refuses_without_pinned_model_or_key():
    with pytest.raises(live.NotConfigured, match="pinned"):
        live.adapter_from_env({"VENDOR_API_KEY": "x"})
    with pytest.raises(live.NotConfigured, match="key"):
        live.adapter_from_env({"TRIAGE_MODEL": "m"})
    with pytest.raises(live.NotConfigured, match="factory"):           # vendor neutral: no SDK is assumed
        live.adapter_from_env({"TRIAGE_MODEL": "m", "VENDOR_API_KEY": "x"})
    with pytest.raises(ValueError):
        live.run_manifest("m", b"d", 1, "v1")
    assert live.run_manifest("m", b"d", 3, "v1")["evidence"] == "live"
