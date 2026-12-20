# Getting started

This guide takes you from nothing to your first exercise in about 15 minutes. You need no AI background and no API key.

## 1. What you need

| Tool | Version | Check with |
|---|---|---|
| Python | 3.11 or newer | `python3 --version` |
| Git | any recent | `git --version` |
| A text editor | VS Code, PyCharm or similar | |

No other software, network access or API key is needed for the exercises. (Chapters 4 and 33 have optional real-model sections; they refuse to run without a spend-limited key and a pinned model.)

## 2. Get the code

```bash
git clone https://github.com/<your-account>/build-it-break-it-gate-it.git
cd build-it-break-it-gate-it/code
```

## 3. Create a virtual environment and install the test runner

**macOS / Linux**

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install pytest
```

**Windows (PowerShell)**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install pytest
```

## 4. Check everything works

```bash
python -m pytest -q
```

You should see every test pass (for example `82 passed`). If not, see *Troubleshooting* below.

## 5. Run your first examples

```bash
python -m aidlc.project        # Chapter 32, project A: the vulnerability-triage agent through the lifecycle
python -m aidlc.project_hr     # Chapter 32, project B: the HR policy assistant (RAG)
```

Each prints the record and decision for every lifecycle phase.

## 6. Do your first exercise

Open the book (`dist/build-it-break-it-gate-it.pdf`) at Chapter 5, read "The pattern: the LLM proposes, policy disposes", then run:

```bash
python -c "from solutions import ch05; print(ch05.q1_weakened_floor())"
```

You should see `{'correct': ('P1', 'policy_floor'), 'weakened': ('P4', 'model')}`. Read `code/solutions/ch05.py` to see why: a one-line change to how an unknown asset tier is treated lets an injected "file as P4" through.

**The study loop for every chapter:**

1. Read the chapter in the PDF.
2. Run the *Practical demonstration* commands.
3. Try the *Practical questions* yourself first.
4. Compare with `code/solutions/chNN.py` and Appendix D.
5. Change something and predict the result before you run it.

## Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'aidlc'` or `'solutions'` | Run commands from the `code/` folder with the virtual environment activated |
| `python3: command not found` (Windows) | Use `py` instead of `python3` |
| PowerShell refuses to run `Activate.ps1` | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once |
| Tests fail after you edited a module | Expected: the tests describe the controls. `git diff` shows your change; `git checkout -- <file>` restores it |
| You want to rebuild the PDF | Install pandoc 3 and XeLaTeX (TeX Live), then run `make pdf` at the repository root |

Next: [the learning path](LEARNING_PATH.md).
