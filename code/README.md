# Companion code

Small, readable Python modules that implement each chapter's controls on synthetic data, with tests and worked solutions. Standard library only; Python 3.11+.

```bash
python -m venv .venv && . .venv/bin/activate
pip install pytest
python -m pytest -q          # all tests should pass
```

## Layout

| Path | What it is |
|---|---|
| `aidlc/` | The chapter modules (see the chapter map in `docs/LEARNING_PATH.md`) |
| `aidlc/project.py`, `aidlc/project_hr.py` | Chapter 32's end-to-end projects: `python -m aidlc.project` |
| `solutions/chNN.py` | Worked solutions to Chapter NN's practical questions |
| `tests/` | Tests for the modules (`test_part*.py`, `test_new_chapters.py`) and the solutions (`test_solutions.py`) |

## Reading a module

Every module starts with a docstring naming its chapter and the controls it implements. The book's *annotated listing* for each chapter explains the important lines one by one. Good first reads: `triage.py` (Chapter 5) and `agent.py` (Chapter 6).

## Running a solution

```bash
python -c "from solutions import ch06; print(ch06.q3_approver_down())"
```

## Design rules you will see everywhere

1. **The model proposes; code disposes.** Models are plain callables, so tests can use scripted worst-case ("obedient") models.
2. **Unknown means worst.** Missing tiers, labels, answers and tests fail to their safe value.
3. **A claim is not evidence.** A control counts when a test shows what it catches.

## Real models (optional)

Install your model provider's SDK and pass its client constructor as the `factory` argument, then set a spend-limited `VENDOR_API_KEY` and an exact `TRIAGE_MODEL`. The code is vendor neutral. Only `first_call.py` (Chapter 4) and `live.py` (Chapter 33) call a real model; both refuse to run without both variables. Use synthetic data only.

## Security note

All data in this repository is synthetic (`CVE-2099-*`, `AST-*`, fictional organisations). The modules are teaching implementations: use their *patterns* in production, on your own platforms, after your own review.
