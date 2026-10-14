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

**Git actions (student):** created the GitHub repository (first as `AI_game_repo`, then renamed to
`RP_Mazelanik_25` and updated the remote URL), initial commit `930851d` "first commit" pushed to `main`.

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

**Git actions (student):** committed together with Entry 003 in `da1d53d`.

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

**Git actions (student):** `da1d53d` "docs: add game plan and solo project setup" pushed to `main`.

---

## Entry 004 — 2026-10-14 — Big map, camera, movement and the work plan

**Prompt (verbatim, dictated):**
> Let's talk about the game first. I want to make sure we get the same page. So basically, do I get it right that the game is going to be about moving around on a map and gathering batteries that will be dropped randomly throughout it, avoiding security drones? Good. I could get behind that. add a plan of work to the repository and try to make one that can be easily followed. I think the map should be at least somewhat big. And how, how is it going, how is the camera going to move? How is the robot going to move around? Is there going to be like a direction thing or just up and down with arrows and camera following him?

**Intent:** Confirm the concept, make the map bigger than the screen, decide how the camera and the
robot move, and add an easy-to-follow work plan to the repository.

**What the AI did:**
- Updated `docs/GAME_PLAN.md` to v2: 2400 × 1800 map (3 × 3 screens), smooth-follow camera clamped
  to the map edges, 8-direction movement with the robot facing its direction, 5 batteries at once,
  edge arrow to the nearest battery, optional minimap, tank controls as an alternative.
- Created `docs/WORK_PLAN.md`: overview table with checkboxes, a routine for every step, and for each
  of the 12 steps the goal, a ready-to-use prompt, a test list and the commit message, including Git
  commands for branches and Pull Requests.
- Moved the build steps out of the game plan into the work plan; linked both from the guidelines and README.

**Decisions:**
- Map 3 × 3 screens — "somewhat big" but still easy to explore and test.
- Smooth-follow camera clamped to the map — feels good and never shows outside the map.
- 8-direction movement with facing, rather than tank controls — easier to dodge drones while
  still showing direction; tank controls stay a stretch goal (pending the student's confirmation).
- Battery arrow in the HUD — with a big map, batteries are often off-screen.
- Game design (GAME_PLAN) separated from the build schedule (WORK_PLAN) — each is easier to follow and update.

**Files changed:** `docs/GAME_PLAN.md`, `docs/WORK_PLAN.md`, `docs/GUIDELINES.md`, `README.md`, `docs/LOGBOOK.md`

**Suggested commit:** `docs: add work plan, big map and camera design`

**Git actions (student):** `70f47fa` "docs: add work plan, big map and camera design" on `main`; created the
`Game` and `ROS` branches and pushed both to GitHub (step 0 of the work plan).

---

## Entry 005 — 2026-10-14 — Code plan and obstacles on the map

**Prompt (verbatim):**
> OK lets start on step one, make a plan of the code. i would like  the map to have some obstacles instead of being empty

**Intent:** Before writing any code, plan the structure of `game.py` in detail, and add solid
obstacles to the map so the factory floor isn't empty.

**What the AI did:**
- Checked the repo state (read-only): `Game` and `ROS` exist locally and on GitHub, so step 0 is
  done. Found that `HEAD` points to `GAME` (upper case) instead of `Game`, and told the student how to fix it.
- Updated `docs/GAME_PLAN.md` to v3:
  - added obstacles (machines, crates, conveyor belts, pillars) to the concept, world, gameplay and
    requirements mapping, and removed them from the stretch goals;
  - expanded section 8 into a full code plan: file layout, conventions, constants, obstacle design
    and collision approach, classes with their data and methods, one frame of the game loop, and
    which work-plan step adds which code.
- Updated `docs/WORK_PLAN.md` to v2: new step 4 "Obstacles" with its prompt, tests and commit;
  later steps renumbered 5–12; obstacle checks added to the drone, battery, difficulty and minimap
  tests; step 0 ticked.

**Decisions:**
- Obstacles become part of the core game instead of a stretch goal — the student wants a map
  that isn't empty, and they make the big map more interesting to explore.
- Fixed, hand-designed layout instead of random placement — it's always fair (no trapped areas),
  gives landmarks for finding your way, and is easy to test.
- Gaps of at least 120 px between obstacles — the robot (40 px) and drones (32 px) never get stuck.
- "Move one axis, then fix it" collision — simple, and the robot slides along walls instead of sticking.
- Drones bounce off obstacles and chasing drones are blocked by them — hiding behind machines
  becomes a tactic without any path-finding.
- Obstacles get their own step (4) instead of being added to step 3 — one feature per prompt, and
  `game.py` stays runnable after each step.
- No code yet — the student asked for a plan first; step 1 is written in the next prompt.

**Files changed:** `docs/GAME_PLAN.md`, `docs/WORK_PLAN.md`, `docs/LOGBOOK.md`

**Suggested commit:** `docs: add code plan and obstacles to the game design`
