# Instructions for AI agents

UC3M Robot Programming — first assessment: build a Python game with AI.
Brief: `materials/DELIVERABLE.GAME_AI_PR.pdf` · Strategy and workflow: `docs/GUIDELINES.md`

## Rules

1. **The student does all Git work.** Never run Git commands that change the repository
   (`init`, `add`, `commit`, `switch`/`checkout`, `branch -c/-d`, `merge`, `rebase`, `reset`,
   `stash`, `push`, `pull`) or GitHub operations. Read-only commands (`status`, `log`, `diff`,
   `branch --list`) are fine. After each change, suggest a commit message and the exact commands.
   Exception: in a cloud session, if the student explicitly allows it, commit locally and hand over
   a Git bundle (see `docs/GUIDELINES.md`, section 3). Never push, branch or merge.
2. **Keep the logbook.** After every prompt that changes the project, append an entry to
   `docs/LOGBOOK.md` using its template: the prompt verbatim, intent, what was done, decisions
   with reasons, files changed, suggested commit.
3. **Strategy changes** go into `docs/GUIDELINES.md` with a version bump in its change log.
4. **Small steps.** One feature per prompt; `game.py` must stay runnable after every step.
5. The game lives in a single `game.py` (assignment requirement); the player is purple.
6. `materials/` holds course material — store new material there and do not edit it.
