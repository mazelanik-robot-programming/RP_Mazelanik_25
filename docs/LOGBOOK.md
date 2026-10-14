# Development Logbook

A chronological record of how this project was built with AI: every prompt that shaped the
project, what the AI did in response, the decisions made, and the Git actions done by the student.
It exists so the development process can be reviewed (by teachers) and revisited (by us) when the
strategy changes. The working rules are in [GUIDELINES.md](GUIDELINES.md).

**AI tool:** Claude Code (desktop app), model Claude Opus 5.5

---

## Entry template

```markdown
## Entry NNN — YYYY-MM-DD — <short title>

**Prompt (verbatim):**
> ...

**Intent:** one-sentence summary of what was asked.

**What the AI did:**
- ...

**Decisions:**
- <decision> — <reason>

**Files changed:** `path`, `path`

**Suggested commit:** `type: summary`

**Git actions (student):** what was actually committed / branched / pushed.
```

---

## Entry 001 — 2026-10-14 — Project kickoff and repository structure

**Prompt (verbatim, dictated):**
> Okay, this is the first prompt of new project consisting of one assignment, which is to make a game. The assignment is from a subject called robot programming, in which we focus on learning how to use AI agents and chatbots to create projects. In the folder, you will find material describing the assignment. And I would like you to create the first version of a plan how to of guidelines for this project, roughly the method of, of doing it. Propose a strategy strategy to realize the main goal of creating a nice GitHub repository and set uh, Keep in mind that I would like to make commits and branches myself, as I want to learn it. My first request would be to create a kind of logbook where we keep my prompts and the whole and the roughly how the product was developed for ease of implementing changes to the whole strategy of making a project and for the ease of evaluation for my teachers. I would also ask you to create another folder and place the materials I will send to you there so we don't get a mess inside it. Okay. Please remind me how to start a repository on GitHub, and I will do so. And then we will proceed to make a plan.

**Intent:** Set up the project foundations — a first version of the development guidelines, a
logbook of prompts, a folder for course materials — and get instructions for creating the GitHub
repository; the detailed game plan follows in the next step.

**What the AI did:**
- Read the assignment brief and extracted the setup requirements (A–G) and game requirements (2–11).
- Created `materials/` and moved the brief `DELIVERABLE.GAME_AI_PR.pdf` into it.
- Wrote `docs/GUIDELINES.md` v1: goal, deliverables checklist, roles, repository layout,
  branching strategy, development loop, commit conventions, roadmap, technical choices, open questions.
- Created this logbook (`docs/LOGBOOK.md`).
- Created `CLAUDE.md` with standing rules for AI agents (no Git changes by the AI, keep the logbook updated).
- Created a Python `.gitignore` and a placeholder `README.md`.
- Checked the environment: Git 2.55 with identity configured and default branch `main`,
  Python 3.14.7, pygame 2.5.8, GitHub CLI installed.
- Explained in chat how to create the GitHub repository, push the first commit, and create the
  `Game` and `ROS` branches.

**Decisions:**
- The student performs all Git operations; the AI only suggests commands — learning Git is a goal of the student.
- Prompts are logged verbatim — an honest record for evaluation.
- Course material lives in `materials/`, project documentation in `docs/` — keeps the root clean.
- Python + pygame proposed as the stack — standard for 2D games and already installed.
- Demo videos are git-ignored — they are uploaded to Aula Global and GitHub rejects files over 100 MB.

**Files changed:** `materials/DELIVERABLE.GAME_AI_PR.pdf` (moved), `docs/GUIDELINES.md`,
`docs/LOGBOOK.md`, `CLAUDE.md`, `.gitignore`, `README.md`

**Suggested commit:** `chore: add project structure, guidelines and logbook`

**Git actions (student):** created the GitHub repository (as `AI_game_repo`, rename to
`RP_Mazelanik_25` pending), initial commit `930851d` "first commit" pushed to `main`.

---

## Entry 002 — 2026-10-14 — Solo project and the ROS branch

**Prompt (verbatim):**
> ok, I dont have a group and there is no time so ill do it alone, as to the ros branch, how would that work? do we just never merge them?

**Intent:** Record the decision to work alone, and clarify how the `ROS` branch is handled.

**What the AI did:**
- Updated `docs/GUIDELINES.md`: repo name `RP_Mazelanik_25`, removed group questions, defined `ROS` as a never-merged placeholder.
- Updated `README.md`: title `RP_Mazelanik_25`, single author.

**Decisions:**
- Solo project, repo `RP_Mazelanik_25` — no group and a short deadline; to confirm with the professor.
- `ROS` is created from `main` and never merged with `Game` — it is only a starting point for a later assignment.

**Files changed:** `docs/GUIDELINES.md`, `README.md`, `docs/LOGBOOK.md`

**Suggested commit:** `docs: switch to solo project and define ROS branch`

---

## Entry 003 — 2026-10-14 — Game plan

**Prompt (verbatim):**
> ok repo is created, lets make the game plan, propose a game to code based on the requirements and my user info

**Intent:** Choose a game concept and write a step-by-step plan that covers every requirement.

**What the AI did:**
- Checked the repo state (read-only): one commit on `main`, remote named `AI_game_repo`, no `Game`/`ROS` branches yet.
- Proposed *Robo Rescue: Battery Run*, a robot-themed game where you collect batteries and dodge drones.
- Wrote `docs/GAME_PLAN.md`: concept, gameplay, controls, game states, requirements mapping,
  code structure, 10 build steps with suggested branches, stretch goals, testing checklist.

**Decisions:**
- Robot theme — fits the Robot Programming course and is original rather than a clone of the examples.
- Collect + dodge with lives and levels — covers requirements 2–11 naturally and is small enough for the deadline.
- Shapes only, no asset files — the game runs after a single `pip install`.
- Two features planned as feature branches with Pull Requests — to practise the PR workflow.

**Files changed:** `docs/GAME_PLAN.md`, `docs/LOGBOOK.md`

**Suggested commit:** `docs: add game plan for Robo Rescue: Battery Run`
