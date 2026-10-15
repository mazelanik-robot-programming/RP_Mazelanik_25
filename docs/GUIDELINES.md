# Project Guidelines

**Version:** v1.3 (2026-10-15) · **Status:** active

This document describes *how* the project is built: the goal, the workflow between the
student and the AI agent, the repository and branch structure, and the timeline.
It is a living document — when the strategy changes, update it here, bump the version in
the change log at the bottom, and mention the change in the [logbook](LOGBOOK.md).

---

## 1. Goal

Build a functional Python game **with the help of AI agents**, delivered as a clean,
well-documented GitHub repository that shows not only the final game but also *how* it was
developed (see [LOGBOOK.md](LOGBOOK.md)).

**Deadline:** the game must be functional **before class on Friday 16 October 2026**.

Assignment brief: [`materials/DELIVERABLE.GAME_AI_PR.pdf`](../materials/DELIVERABLE.GAME_AI_PR.pdf)

---

## 2. Deliverables checklist

### Setup (section 01 of the brief)

| Item | Requirement | Status |
|---|---|---|
| A | Repository named `RP_Surname1_Surname2_Surname3_25` — working solo, so `RP_Mazelanik_25` (confirm with the professor) | ☐ |
| B | Branches `Game` and `ROS` exist (plus `main`) | ✓ |
| C | `game.py` is inside the `Game` branch | ✓ |
| D | Repository shared with teammates and with the professor (`sdie@ing.uc3m.es`) | ☐ |
| E | Group registered in Aula Global | ☐ |
| F | `README.md` with game overview + how to install, run and play | ✓ |
| G | Short demo video (`.mp4`) uploaded to Aula Global | ☐ |

### Game features (section 02 of the brief)

| # | Feature | Requirement | Status |
|---|---|---|---|
| 2 | Welcome screen | Start message that waits for a key press | ✓ |
| 3 | Player control | Keyboard movement (arrows, space, …) | ✓ |
| 4 | Obstacles / enemies | Can move automatically; player avoids or interacts | ✓ |
| 5 | Collisions | Lose the game, lose points/lives, or end the game | ✓ |
| 6 | Score system | Score rises for passing obstacles, destroying enemies or collecting items | ✓ |
| 7 | Current score | Score visible on screen during play | ✓ |
| 8 | End game screen | Final score + options to play again or exit | ✓ |
| 9 | Increasing difficulty | Faster enemies / more obstacles / less space; clock for smooth FPS | ✓ |
| 10 | Purple player | Player drawn as a purple shape | ✓ |
| 11 | Screen size | One consistent, defined screen size | ✓ |

---

## 3. Roles

| Who | Responsibilities |
|---|---|
| **Student** (Jakub) | All Git and GitHub work — init, branches, commits, pushes, merges, pull requests, sharing. Writes the prompts, makes design decisions, runs and tests the game, records the demo video. |
| **AI agent** (Claude Code) | Writes and edits code and documentation, explains what it did, keeps the logbook up to date, and *suggests* commit messages and Git commands — but never runs Git commands that change the repository. |

**Exception — cloud sessions (from v1.2).** When the AI runs in a cloud session (Claude Code on
the web), it works on its own copy of the repository, not on the student's folder, so the student
can't commit its changes directly. In that case, and only when the student explicitly allows it in
that session, the AI makes the commits itself (one per feature, with the usual messages) and hands
the student a Git bundle file. The student pulls the commits from it into their local repository
and does all pushing, branching, Pull Requests and merging as before.

The standing instructions for the AI agent are in [`CLAUDE.md`](../CLAUDE.md), so every new AI
session follows the same rules.

---

## 4. Repository layout

```
RP_Surname1_Surname2_Surname3_25/
├── README.md          # developer overview: what the game is, install, run, play
├── game.py            # the game (lives on the Game branch)
├── requirements.txt   # Python dependencies (added together with the game)
├── CLAUDE.md          # standing instructions for AI agents working on the repo
├── .gitignore
├── docs/
│   ├── GUIDELINES.md  # this file — strategy and workflow
│   ├── GAME_PLAN.md   # what the game is: design, controls, requirements mapping
│   ├── WORK_PLAN.md   # how it gets built: step-by-step checklist with prompts and tests
│   └── LOGBOOK.md     # prompt-by-prompt record of how the project was built
└── materials/         # assignment brief and other course material (not edited)
```

New folders (e.g. `assets/` for sounds or images) are added only when needed.

---

## 5. Branching strategy

| Branch | Purpose |
|---|---|
| `main` | **Landing page only.** Holds just a README that explains the course and points to the `Game` branch. `Game` is never merged into it. |
| `Game` | **Required by the brief.** Working branch for the game; `game.py` lives here. |
| `ROS` | **Required by the brief.** Placeholder for a later assignment: created from `main`, left untouched, and never merged with `Game`. |
| `feature/<name>` | *Optional.* Short-lived branches off `Game` for bigger features (e.g. `feature/enemies`), merged back into `Game` through a Pull Request on GitHub. |

```
main     ●─────────────────────────────────────●   ← landing-page README only
          \                                   /
Game       ●───●───●───────────●───●───●───●─
                    \         /
feature/x            ●───●───●                     ← optional, via Pull Request
ROS      ●                                         ← placeholder for later
```

Given the short deadline, feature branches are recommended for 1–2 larger features (to practise
the Pull Request workflow), not for every small change.

> Branch names are case-sensitive: use exactly `Game` and `ROS`.

---

## 6. Development loop

Each feature goes through the same short cycle:

1. **Pick** the next step from [WORK_PLAN.md](WORK_PLAN.md).
2. **Prompt** the AI — one feature per prompt, referencing the requirement number when relevant.
3. **AI implements** the change, explains it, appends a logbook entry, and suggests a commit message.
4. **Student tests** — run `python game.py` and check the feature works.
5. **Student commits** (and pushes) if it works; otherwise the next prompt describes the problem.

Rule: the game must stay runnable after every step — never commit a broken `game.py` to `Game`.

---

## 7. Commit conventions

- One logical change per commit; commit after every working step; push at least at the end of each session.
- Message format: `<type>: <short summary in imperative mood>`

| Type | Use for | Example |
|---|---|---|
| `feat` | new game feature | `feat: add welcome screen that waits for a key press` |
| `fix` | bug fix | `fix: stop player from leaving the screen` |
| `docs` | README, logbook, guidelines | `docs: add logbook entry for enemy movement` |
| `refactor` | restructure code without changing behaviour | `refactor: move enemy logic into Enemy class` |
| `chore` | setup, config, dependencies | `chore: add .gitignore and requirements.txt` |

---

## 8. Logbook rules

- Every prompt that changes the project gets one entry in [LOGBOOK.md](LOGBOOK.md).
- The prompt is recorded **verbatim** (dictated prompts are kept as spoken), followed by a short
  summary of the intent.
- Each entry records: what the AI did, decisions and their reasons, files changed, and the Git
  actions done by the student.

---

## 9. Roadmap

High-level phases; the detailed steps are in [WORK_PLAN.md](WORK_PLAN.md).

| Phase | When | Content |
|---|---|---|
| 0 · Setup | 14 Oct | Folder structure, guidelines, logbook, GitHub repo, `Game` and `ROS` branches, sharing. ← *current* |
| 1 · Game plan | 14 Oct | Concept chosen and planned in [GAME_PLAN.md](GAME_PLAN.md). |
| 2 · Core | 14–15 Oct | Window with fixed size, game loop with clock/FPS, purple player with keyboard control, game states (welcome → playing → game over). |
| 3 · Gameplay | 15 Oct | Enemies/obstacles, collisions, score system and on-screen score, increasing difficulty. |
| 4 · Polish & docs | 15 Oct | End screen with play again / exit, `README.md`, `requirements.txt`, test against the checklist from a fresh clone. |
| 5 · Delivery | by 16 Oct, before class | Keep `main` as a landing page pointing to `Game`, check sharing, record and upload the demo video, register the group in Aula Global. |

---

## 10. Technical choices (proposed — to confirm in the game plan)

- **Python 3 + pygame.** Available on the development machine: Python 3.14.7, pygame 2.5.8.
- **Single file `game.py`** as the brief requires, organised with constants at the top
  (screen size, FPS, colours including the player's purple) and clear sections/classes.
- **Game states:** `WELCOME → PLAYING → GAME_OVER → (PLAYING | exit)`.
- **No external asset files** in the first version — shapes are drawn with pygame, so the game
  runs right after `pip install pygame`.

---

## 11. Definition of done

- Every box in section 2 is ticked.
- The game runs from a fresh clone following only the README instructions.
- The logbook covers every prompt that shaped the project.
- `main` (landing page) and `Game` (the project) are pushed and the repository is shared with the team and the professor.

---

## 12. Open questions

- Solo repo name `RP_Mazelanik_25` — confirm the professor accepts it.
- Which game concept to build (Snake, Frogger, maze chase, Space Invaders, flying game,
  brick breaker, or an original idea).
- Repository visibility — **private** is recommended, with teammates and the professor invited
  as collaborators.

---

## Change log

| Version | Date | Change |
|---|---|---|
| v1 | 2026-10-14 | Initial version: goal, checklist, roles, layout, branching, workflow, roadmap. |
| v1.1 | 2026-10-14 | Solo project (`RP_Mazelanik_25`), `ROS` never merged, links to GAME_PLAN.md and WORK_PLAN.md. |
| v1.2 | 2026-10-15 | Cloud-session exception: with the student's explicit permission the AI commits locally and delivers the commits as a Git bundle; pushing and merging stay with the student. Checklist items B and F ticked. |
| v1.3 | 2026-10-15 | `main` is a landing page that points to `Game`; `Game` is not merged into `main`. |
