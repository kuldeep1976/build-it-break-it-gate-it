<!-- SPDX-License-Identifier: Apache-2.0 -->
# Phase 6: Test and Evaluation Plan (TEP)

_Template from *Build It, Break It, Gate It*, Chapter 19. Copy, fill in, and keep it in the system's repository next to the code it describes. Bind it to the system version and commit._

## Header

- **System, version, tier:** 
- **Golden set version and SHA-256:** 
- **Pinned model, prompt hash, policy version:** 
- **Judge model and calibration report:** 
- **Approver (not the owner) and date - approved BEFORE evaluation runs:** 

## Criteria

| Criterion | Slice | Threshold | Method (Clopper-Pearson / Wilson) | Repeats | Hard rule? |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

## Tier floors (non-lowerable)

| Floor | Tier requirement | This plan |
|---|---|---|
|   |   |   |

## Evidence

| Run ID | Attestation signer role | Commit | Plan hash | Harness digest | Outcome |
|---|---|---|---|---|---|
|   |   |   |   |   |   |

## Gate checklist

- [ ] Critical slice sized from the threshold (14 / 29 / 59).
- [ ] Severe misses hard-block.
- [ ] Raw and system runs both reported.
- [ ] Evidence verified A1-A7 before any metric is read.
- [ ] Every attempt recorded in the ledger.
