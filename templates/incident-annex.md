<!-- SPDX-License-Identifier: Apache-2.0 -->
# AI Incident Annex (one page per system)

_Template from *Build It, Break It, Gate It*, Chapter 26. Copy, fill in, and keep it in the system's repository next to the code it describes. Bind it to the system version and commit._

## Header

- **System:** 
- **Kill-switch owner(s) and command:** 
- **Notification decision owner (DPO / counsel):** 

## Containment

| Step | Command / control | Owner | Measured time |
|---|---|---|---|
|   |   |   |   |

## Evidence to preserve before any change

| Item | Location | Snapshot method | Digest recorded? |
|---|---|---|---|
|   |   |   |   |

## Notification clocks (counsel's configuration)

| Regime / contract | Trigger | Deadline | Recipient |
|---|---|---|---|
|   |   |   |   |

## Exit evidence to restore the mode

| Evidence | Owner |
|---|---|
|   |   |

## Gate checklist

- [ ] Contain (kill switch, revoke, manual mode) before anything else.
- [ ] Preserve and hash evidence before changing prompts, documents or configuration.
- [ ] Clocks start at detection.
- [ ] Recovery goes through the release gate.
- [ ] Every incident ends with a new test.
