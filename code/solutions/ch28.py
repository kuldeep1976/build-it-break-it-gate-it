# SPDX-License-Identifier: Apache-2.0
"""Chapter 28 solutions: route SYS-02's intake flags to obligations for counsel; unknown flags go to counsel; one
record evidences several regimes."""
from __future__ import annotations

from aidlc import regmap


def q1_sys02() -> list[str]:
    return [src for src, _ in regmap.obligations({"eu_transparency", "personal_data_eu", "personal_data_in"})]


def q1_unknown() -> list[tuple]:
    return [o for o in regmap.obligations({"biometric_in_store"}) if o[0] == "UNKNOWN FLAG"]


EVIDENCE = {"p4.data_inventory": ["GDPR Art 30 records of processing", "DPDP Act security safeguards",
                                  "EU AI Act Art 10 data governance (high-risk)", "ISO/IEC 42001 Annex A data controls"],
            "p9.ops_plan": ["EU AI Act Art 72 post-market monitoring (high-risk)", "ISO/IEC 42001 clause 9.1",
                            "NIST AI RMF 1.0 MANAGE 4.1"]}


def q2_one_record_many_regimes(record: str) -> list[str]:
    return EVIDENCE.get(record, [])


def watch_entry(instrument: str, provision: str, date: str, source_url: str, checked: str, next_check: str) -> dict:
    """A regulatory watch-list entry is incomplete without its source and the date it was checked."""
    entry = {"instrument": instrument, "provision": provision, "date": date, "source": source_url,
             "checked": checked, "next_check": next_check}
    missing = [k for k, v in entry.items() if not v]
    if missing:
        raise ValueError(f"watch-list entry missing {missing}")
    return entry
