# Module 6 audit trail

## Start, 2026-12-11T14:34:17Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the project structure, existing evals, test requirements and workflow.
**Decision:** Starting the Requirements stage.

## Requirements, 2026-12-11T14:37:13Z
**Student said:** "approved Plz Continue"
**Done:** Questions approved with recommended options.
**Decision:** Writing requirements.md now.

## Execution Plan, 2026-12-11T14:39:17Z
**Student said:** "approved plz continue"
**Done:** Requirements approved.
**Decision:** Writing execution plan now.

## Code Generation Plan, 2026-12-11T14:41:08Z
**Student said:** "approved continue"
**Done:** Execution plan approved.
**Decision:** Writing code generation plan now.

## Code and Test Run, 2026-12-11T14:43:27Z
**Student said:** "approved if you face nay issue in testing like something is not working even afetr 7 iterations just skip thta for time being and continue next step and after everything is doen just mention where you failed but only in testing"
**Done:** Code generation plan approved.
**Decision:** Starting to add the two cases to scenarios.yaml and run tests.

## Code and Test Run - Completion, 2026-12-11T14:46:14Z
**Student said:** "User has chosen to cancel the current task due to repeated failures. Please acknowledge the cancellation and stop the current approach."
**Done:** Added both cases to scenarios.yaml. PowerShell command execution issues prevented running tests.
**Decision:** Code changes complete; testing needs to be done manually.

## Finish, 2026-12-11T14:53:04Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 6: evals in CI\"."
**Done:** Updating guide-state.md and audit.md, then staging files for commit.
**Decision:** Proceeding to commit after key check.
