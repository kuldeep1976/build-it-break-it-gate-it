# SPDX-License-Identifier: Apache-2.0
"""Chapter 29 solutions: the anchor lint on a small spine. Version-less citations, reviewed mismatches, all-partial
artefacts and duplicate reviews are all findings. IDs and verdicts are illustrative."""
from __future__ import annotations

from aidlc import anchors

REGISTRY = {"MANAGE 1.1", "MANAGE 2.4", "MAP 4.1", "MAP 4.2", "GOVERN 6.1", "MEASURE 2.7"}
REVIEW = [{"artefact": "release_profile", "id": "MANAGE 2.4", "verdict": "mismatch"},
          {"artefact": "release_profile", "id": "MANAGE 1.1", "verdict": "fits"},
          {"artefact": "rollback_plan", "id": "MANAGE 2.4", "verdict": "fits"},
          {"artefact": "identity_grants", "id": "GOVERN 6.1", "verdict": "partial"},
          {"artefact": "identity_grants", "id": "MAP 4.1", "verdict": "fits"},
          {"artefact": "guardrail_register", "id": "MEASURE 2.7", "verdict": "partial"}]


def q_lint_old() -> list[str]:
    spine = {"release_profile": ["NIST MANAGE 2.4"], "identity_grants": ["NIST AI RMF 1.0 GOVERN 6.1"],
             "guardrail_register": ["NIST AI RMF 1.0 MEASURE 2.7"]}
    return anchors.lint(spine, REGISTRY, REVIEW)


def q_lint_fixed() -> list[str]:
    spine = {"release_profile": ["NIST AI RMF 1.0 MANAGE 1.1"], "rollback_plan": ["NIST AI RMF 1.0 MANAGE 2.4"],
             "identity_grants": ["NIST AI RMF 1.0 MAP 4.1"]}
    return anchors.lint(spine, REGISTRY, REVIEW)


def q_duplicate() -> list[str]:
    return anchors.lint({}, REGISTRY, REVIEW + [REVIEW[0]])
