# SPDX-License-Identifier: Apache-2.0
"""Chapter 26: AI incident response as a checked runbook. Containment first (kill switch, revoke credentials, drop to
manual), then evidence (verify the audit chain and snapshot it before anything changes), then assessment and
notification clocks. Notification deadlines are configuration supplied by counsel, never hard-coded here."""
from __future__ import annotations

from aidlc.audit import Audit

ORDER = ["detected", "contained", "evidence_preserved", "assessed", "notified", "recovered", "reviewed"]


class Incident:
    def __init__(self, iid: str, detected_at: float, deadlines_h: dict):
        self.iid, self.t0, self.deadlines, self.state, self.log = iid, detected_at, deadlines_h, "detected", []

    def advance(self, to: str, at: float, **evidence):
        if ORDER.index(to) != ORDER.index(self.state) + 1:
            raise RuntimeError(f"cannot go from {self.state} to {to}: steps are not skipped")
        need = {"contained": {"kill_switch", "credentials_revoked", "mode"},
                "evidence_preserved": {"audit_chain_ok", "snapshot_sha256"},
                "notified": {"recipients"}}.get(to, set())
        if not need <= set(evidence):
            raise RuntimeError(f"{to} needs evidence {sorted(need - set(evidence))}")
        if to == "contained" and evidence["mode"] != "manual":
            raise RuntimeError("containment means manual mode")
        self.state = to
        self.log.append((to, at, evidence))

    def overdue(self, now: float) -> list[str]:
        if ORDER.index(self.state) >= ORDER.index("notified"):
            return []
        return sorted(k for k, h in self.deadlines.items() if now - self.t0 > h * 3600)


def preserve(entries: list[dict]) -> dict:
    import hashlib, json
    ok = Audit.verify(entries)
    return {"audit_chain_ok": ok, "snapshot_sha256": hashlib.sha256(json.dumps(entries, sort_keys=True).encode()).hexdigest()}
