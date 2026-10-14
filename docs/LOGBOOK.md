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

**Git actions (student):** switched from `GAME` to the correctly spelled `Game` branch; committed
`ed719cd` "docs: add code plan and obstacles to the game design" on `Game`.

---

## Entry 006 — 2026-10-15 — Step 1: window and game loop

**Prompt (verbatim):**
> Step 1 of the work plan: create game.py with the constants, the window and the game loop with a clock. , use agents using sonnet 5 to oversee implementation, then go through it checking the result

**Intent:** Create the first runnable `game.py` (window, constants, game loop with a clock). A
Sonnet sub-agent writes the code, and the main agent reviews and tests the result.

**What the AI did:**
- **Implementation (sub-agent, Claude Sonnet):** given the code plan (GAME_PLAN section 8) and
  strict limits: only `game.py`, no Git, nothing from later steps. It wrote `game.py`:
  - a module docstring;
  - all constants from section 8.2, grouped and commented;
  - `class Game` with `__init__`, `run()`, `handle_event()`, `update(dt)` and `draw()`;
  - `main()`.
  It checked the file with `py_compile` and a headless test: 800 × 600 window, about 60 FPS,
  clean exit on QUIT.
- **Review (main agent, Claude Opus):**
  - read the whole file against the code plan;
  - confirmed that only `game.py` changed and that `__pycache__/` is git-ignored;
  - ran its own test through the real `main()` in a real window that closes itself after 1.5 s:
    800 × 600, correct title, about 60 FPS, `pygame.quit()` reached. No problems found, so no
    changes were made.

**Decisions:**
- Only `import pygame` for now — `math`, `random` and `sys` are added in the steps that use them,
  so there are no unused imports.
- All constants added now, even ones used later — the plan puts them in step 1, and they give an
  overview of the game's tunable values from the start.
- Colour values chosen by the sub-agent (the plan only fixed `PURPLE`) — easy to tune later.
- The installed library is **pygame-ce** 2.5.8 (the community edition), not plain pygame. The code
  is the same (`import pygame`), but `requirements.txt` in step 11 must list `pygame-ce`.

**Files changed:** `game.py`, `docs/LOGBOOK.md`

**Suggested commit:** `feat: add game window, constants and main loop`

**Git actions (student):** step 1 was still uncommitted when step 2 started, so both steps are committed together (see Entry 007).

---

## Entry 007 — 2026-10-15 — Step 2: the purple robot

**Prompt (verbatim):**
> proceed to step 2

**Intent:** Add the purple robot, driven with the arrow keys or WASD, that turns to face the
direction it moves (work plan step 2).

**What the AI did:**
- Checked the repo first (read-only): on `Game`, step 1 not committed yet, so step 2 builds on top of it.
- Wrote the code directly in `game.py` (no sub-agent this time: the model was switched to Sonnet
  with `/model`, so a separate Sonnet agent would have added nothing). Added:
  - `import math`, a `clamp()` helper, and the constants `PURPLE_LIGHT` and `PLAYER_TURN_SPEED`;
  - `class Player`: `update(dt, keys, bounds)` reads arrows and WASD, normalises the direction,
    keeps the robot inside `bounds`, and turns `facing` towards the movement; `draw()` paints the
    antenna, the rounded purple body and two eyes looking ahead;
  - `Game` creates the player in the centre of the screen, updates it each frame with
    `pygame.key.get_pressed()`, and draws it.
- Tested with a script outside the repo (34 checks, all passed): all 8 keys move the right way at
  260 px/s; diagonals, WASD and arrows combined are never faster; opposite keys cancel; the robot
  stops at all four edges and the corner; it faces right, down, left, up and diagonally; it turns
  the short way round, at a limited rate; idle keeps the position and facing. I also rendered the
  robot facing four directions and a diagonal, and looked at the picture: the eyes and antenna
  point the right way.
- Updated `docs/GAME_PLAN.md` to v3.1 (new constants, `Player.update` signature).

**Decisions:**
- The robot's hitbox stays a 40 × 40 square and only the drawing turns — keeps collisions simple and fair (as planned).
- Facing turns smoothly (14 rad/s, about a quarter of a second for a half turn) instead of
  snapping — looks more like a robot, and is only a few lines of code.
- `update` takes a `bounds` rectangle (the window now, the map in step 3) instead of hard-coding
  the screen size — so step 3 only changes what is passed in.
- `draw(surface)` has no camera yet — the camera arrives in step 3 and will change the drawing position.
- Not tested: pressing real keys in a real window; the student does that (see the test list in the work plan).

**Files changed:** `game.py`, `docs/GAME_PLAN.md`, `docs/LOGBOOK.md`

**Suggested commit:** `feat: add purple robot with keyboard movement`

**Git actions (student):** `a65d419` "feat: add purple robot with keyboard movement" on `Game` (steps 1 and 2 together).

---

## Entry 008 — 2026-10-15 — Step 3: big map and camera

**Prompt (verbatim):**
> ok, next step

**Intent:** Do step 3 of the work plan: the 2400 × 1800 map with grid and border walls, and a
camera that smoothly follows the robot and stops at the map edges.

**What the AI did:**
- Checked the repo (read-only): on `Game`, steps 1–2 committed as `a65d419`.
- Added to `game.py`:
  - `build_floor()` draws the whole static map once at startup onto a 2400 × 1800 surface: floor,
    80 px tile grid, two painted rings in the middle (where the robot starts), dashed lanes that
    split the map into thirds, and 40 px hazard-striped border walls (helpers `draw_hazard_stripes()`
    and `draw_dashed_line()`);
  - `class Camera` with `snap()`, `update()`, `view`, `to_screen()` and `can_see()`;
  - the constants `STRIPE_WIDTH`, `MARKING_WIDTH` and `MARKING`.
- Changed `Player.draw()` to draw through the camera, and `Game`: the robot now starts at the centre
  of the map, `bounds` is the map inside the walls, `update()` moves the camera after the robot, and
  `draw()` copies the camera's part of the floor to the screen and then draws the robot.
- Tested with a script outside the repo (37 checks, all passed):
  - the camera stays inside the map and stops exactly at all four corners;
  - the robot stops at the walls and sits off-centre in the corners;
  - the camera trails about 30 px behind a moving robot, never moves faster than the robot, catches up
    when it stops, and gives the same result at 30 and 60 FPS;
  - `to_screen`/`can_see` work, the wall stripes appear on all four walls and don't leak into the floor;
  - drawing a frame is cheap, and the map builds in about 10 ms.
  I also took screenshots at the start, in two corners and mid-map, and looked at them.
- Updated `docs/GAME_PLAN.md` to v3.2 (map section, new constants, `Camera` methods, frame description).

**Decisions:**
- The static map is pre-drawn once onto one big surface and each frame only the camera's 800 × 600
  window is copied — simple and very fast, and it avoids redrawing the grid, rings, lanes and striped walls every frame.
  Obstacles (step 4) will be drawn on top, because they need to animate (blinking lights).
- Camera smoothing uses `1 - exp(-CAMERA_SMOOTHING * dt)` — the follow feels the same at any frame
  rate. With the value 8 it trails about 30 px behind at full speed: noticeable but not annoying.
- The camera's position is rounded to whole pixels when drawing (`view`) — avoids shimmering lines on the grid.
- Painted rings and lanes as landmarks — the plan asked for "floor markings so you can tell where you are".
- The map height (1800) isn't a multiple of the tile size (80), so the bottom row of grid tiles is
  half a tile — hidden under the wall stripes, so left as is.
- Not tested: real key presses and the look on a real monitor; the student does that.

**Files changed:** `game.py`, `docs/GAME_PLAN.md`, `docs/LOGBOOK.md`

**Suggested commit:** `feat: add scrolling map and smooth-follow camera`

**Git actions (student):** `d56c935` "feat: add scrolling map and smooth-follow camera" on `Game`.

---

## Entry 009 — 2026-10-15 — Step 4: obstacles

**Prompt (verbatim):**
> ok, next step

**Intent:** Do step 4 of the work plan: put the fixed obstacle layout (machines, crates, conveyors,
pillars) on the map, and make the robot collide with them and slide along them.

**What the AI did:**
- Checked the repo (read-only): on `Game`, steps 1–3 committed (`d56c935`).
- **Designed the layout first** in a scratch script that checks the plan's rules. The first draft
  had two pillars only 60 and 85 px from a conveyor, so they were moved. Final layout: 24 obstacles
  (7 machines, 7 crate stacks, 6 pillars, 4 conveyors) covering 11.4 % of the map, in all 9 screens;
  every gap and every distance to a wall at least 120 px; nothing within 300 px of the start.
- Added to `game.py`:
  - the `OBSTACLES` list and `class Obstacle` with one draw method per kind: machines with a
    control panel, blinking lights and vents; crate stacks of 80 px crates with crossed planks;
    conveyors with stripes that slide along the belt (horizontal and vertical); hazard-striped pillars;
  - `Player.move()`: moves x and then y, and stops at the edge of any obstacle, so the robot slides
    along walls; `Player.update()` now takes the obstacle list;
  - `Game` builds the obstacles, draws only those in view (using `Camera.can_see`), and draws them
    between the floor and the robot;
  - new colour and obstacle constants, and `MAX_DT = 0.05`.
- Tested with a script outside the repo (35 checks, all passed):
  - **layout:** sizes, no overlaps, gaps, wall margins, clear start zone and coverage as planned;
  - **reachability:** a flood fill over the whole floor reaches every free spot for the 40 px robot
    (and even for an 80 px one), so nothing is sealed off;
  - **collisions:** 88 approaches (every obstacle from every side that has room) all stop flush against the face;
  - **sliding:** diagonal pushes against a wall stop on one axis and slide on the other at the
    diagonal's speed; pushing straight in causes no drift;
  - **fuzz:** 60 000 frames of random keys and random time steps never ended inside an obstacle or outside the map;
  - **drawing:** the right colours, animation changes over time, conveyors loop seamlessly, no clip
    rectangle left behind, only 2 of 24 obstacles drawn at the start;
  - **time step cap:** a simulated 3 s freeze is limited to 0.05 s.
  The step 3 camera tests were also rerun (with an empty obstacle list) and still pass.
  I also looked at an overview of the whole map and four in-game screenshots.
- Updated `docs/GAME_PLAN.md` to v3.3.

**Decisions:**
- Final layout is a hand-written list, not generated — fair by construction and verified by the script.
- Obstacles are drawn every frame instead of being baked into the floor — they animate (blinking
  lights, moving conveyor stripes).
- **`MAX_DT` cap added although the plan didn't have it.** With solid walls, a long frame (for
  example while dragging the window on Windows, which freezes the loop) would give a huge `dt` and
  carry the robot straight through a 60 px pillar. Capping the step at 0.05 s (13 px per step) makes
  tunnelling impossible. The side effect: after a freeze the game slows down for a moment instead of jumping.
- Crate stacks only in 80 px units, up to 3 — so each crate is drawn the same, whatever the stack length.
- Obstacle drawing reuses `draw_hazard_stripes()` for the pillars — no duplicate code.
- Not tested: real key presses and the feel in a real window; the student does that.

**Files changed:** `game.py`, `docs/GAME_PLAN.md`, `docs/LOGBOOK.md`

**Suggested commit:** `feat: add obstacles that block the robot`
