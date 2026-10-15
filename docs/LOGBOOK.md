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

**Git actions (student):** `41b4d17` "feat: add obstacles that block the robot" on `Game`.

---

## Entry 010 — 2026-10-15 — Step 5: welcome screen and game states

**Prompt (verbatim):**
> ok, step 5

**Intent:** Do step 5 of the work plan: a welcome screen that waits for a key press (requirement 2),
and the game states around it, including a placeholder game over state.

**What the AI did:**
- Checked the repo (read-only): on `Game`, steps 1–4 committed (`41b4d17`).
- Added to `game.py`:
  - the states `STATE_WELCOME`, `STATE_PLAYING` and `STATE_GAME_OVER`; the game starts in WELCOME;
  - `handle_event()` now depends on the state: any key press starts the game; Esc during play ends
    the round (placeholder); on the game over screen R / Enter starts a fresh round and Esc / Q exits;
  - `update()` only moves anything while PLAYING, so the robot and camera stay still on the other screens;
  - `draw()` is split into `draw_world()`, `draw_welcome()` and `draw_game_over()`; the welcome screen
    shows the dimmed map with the title "ROBO RESCUE / Battery Run", the robot still bright in the
    middle, a one-line story, the controls and a blinking "Press any key to start";
  - `reset()` (fresh round: robot in the middle, camera on it), fonts, a dimming overlay and `draw_text()`.
- Tested with a script outside the repo (46 checks, all passed):
  - the robot and camera don't move on the welcome screen even with arrow keys held, and 2 s with no
    key keeps it there;
  - nine different keys start the game, but key release, mouse click and mouse move don't;
  - R / Enter / Q / Space do nothing during play; Esc ends the round; nothing moves on the game over screen;
  - R, Enter and keypad Enter each give a fresh, playable round; Esc and Q exit; closing the window works;
  - the text fits on screen, doesn't overlap or cover the robot, the prompt blinks, the map is dimmed
    while the robot stays full purple;
  - a real loop run with posted key events goes welcome → playing → game over → playing → game over → exit.
  I also looked at screenshots of the welcome and game over screens.
- Updated `docs/GAME_PLAN.md` to v3.4 and `docs/WORK_PLAN.md` to v2.1 (step 5 test list).
- Found that my earlier "line ending" checks were wrong (Git Bash's `grep` hides carriage returns).
  Real state: `game.py`, `GAME_PLAN.md` and `WORK_PLAN.md` use LF, `LOGBOOK.md`, `GUIDELINES.md` and
  `README.md` use CRLF, and Git stores everything as LF (`core.autocrlf=true`), so the repository is
  unaffected. `GAME_PLAN.md` had 5 stray CRLF lines from my scripted edits; I normalised them.
  The Git warnings "LF will be replaced by CRLF" are normal on this setup.

**Decisions:**
- A temporary **Esc key during play** reaches the game over state — without it the placeholder
  screen couldn't be tested before lives exist (step 6). It's documented as temporary in the plan and
  the controls; step 6 will make "0 lives" the real way in, and we decide then whether Esc stays.
- `reset()` and a minimal game over screen (R / Enter, Esc / Q) are in this step, not step 8 — the
  states would otherwise be a dead end. Step 8 only fills in the score, best score and level.
- Welcome screen draws the dimmed map and the robot on top instead of a plain background — the first
  thing the player sees is the factory they will play in.
- The factory lights and conveyors keep animating on the welcome and game over screens — it makes the
  screens feel alive. The step 5 test now says that "nothing moves" means the robot.
- Any key starts the game, including Esc and modifier keys; mouse clicks and key releases don't — it
  follows the plan ("any key") and avoids starting by accident.
- No pause state yet — the plan puts it in step 10.
- Not tested: real key presses and the look on a real monitor; the student does that.

**Files changed:** `game.py`, `docs/GAME_PLAN.md`, `docs/WORK_PLAN.md`, `docs/LOGBOOK.md`

**Suggested commit:** `feat: add welcome screen and game state machine`

**Git actions (student):** `ef2892d` "feat: add welcome screen and game state machine" on `Game`; then
created the branch `feature/drones` for step 6.

---

## Entry 011 — 2026-10-15 — Step 6: drones that notice, chase and search

**Prompt (verbatim):**
> lets go, make the drones look for the robot if they notice him nearby

**Intent:** Do step 6 (drones, collisions, lives, game over at 0 lives), with one change to the plan:
the drones should notice the robot when it's nearby and go looking for it. In the plan, only some
drones chased, and only from level 4.

**What the AI did:**
- Checked the repo (read-only): on `feature/drones`, step 5 committed (`ef2892d`).
- Designed the drone behaviour as three states, like a simple robot controller:
  **patrol** (straight lines, bounce off walls and obstacles) → **chase** (robot within 350 px and
  in line of sight) → **search** (lost the robot: fly to where it was last seen, look around for 3 s)
  → patrol again.
- Added to `game.py`:
  - `class Drone`: `update()` first decides the behaviour, then moves; `can_see()` checks range and
    whether the straight line to the robot crosses an obstacle (`Rect.clipline`); `fly_towards()`,
    `start_patrol()`, `back_off()`, `touches()` (circle vs rectangle); `draw()`: four spinning rotors,
    a red body, a sensor eye, and "!" when chasing or "?" when searching;
  - helpers `move_and_collide()` (now shared by the robot and the drones — the robot's old `move()`
    was moved into it), `random_direction()` and `random_free_position()`;
  - in `Player`: `lives`, `invincible_timer`, `hit()` and the blink while invincible;
  - in `Game`: 6 drones spawned per round at random free spots at least 400 px from the robot;
    `check_collisions()` (one life per hit, game over at 0 lives); drones drawn on top of the robot;
    a minimal lives display in the top-left (the full HUD comes in step 7);
  - removed the temporary Esc key from step 5, and the now unused `CHASE_FROM_LEVEL` constant.
- Tested with a script outside the repo (53 checks, all passed). The main ones:
  - **spawning:** 200 rounds of spawning are never inside an obstacle or near the robot;
  - **patrol:** drones bounce off obstacles and walls and keep a constant speed;
  - **noticing:** a drone notices at 300 px but not at 360 px, and not through a machine, but does at
    the same distance with a clear view; it keeps chasing until 500 px;
  - **escaping:** the robot outruns a chasing drone in the open;
  - **searching:** losing the robot (distance, or hiding behind a machine) starts a search at the last
    seen spot, then the drone looks around and patrols again after 3 s; it re-chases if it sees the robot;
  - **hits:** two drones touching at once take only one life; invincibility works; the third hit
    means game over; R gives 3 lives and 6 new drones; the 2 s cooldown after a hit works;
  - **fuzz:** 30 000 frames of the whole game with random driving: nobody inside an obstacle or
    outside the map, no drone faster than the chase speed, and every behaviour change happens in
    real play;
  - **cost:** update + draw take about 0.3 ms per frame.
  Regression: the step 3, 4 and 5 tests still pass. The step 5 copy had two adjustments: it reaches
  game over by setting the state instead of pressing Esc, and its draw-text spy accepts the new
  `anchor` argument. I looked at screenshots of drones in all three states and the lives display.
- Updated `docs/GAME_PLAN.md` to v4 and `docs/WORK_PLAN.md` to v2.2 (step 6 tests, step 9 changed).

**Decisions:**
- **Drones chase from level 1 instead of level 4** — the student's request. To keep it fair:
  - the chase speed (185 px/s) is slower than the robot (260 px/s), so you can always run away;
  - a drone only notices what it can see, so obstacles are hiding places;
  - after a hit, that drone backs off and ignores the robot for 2 s, so the same drone can't hit
    again the moment the invincibility ends.
- **Line of sight with `Rect.clipline`** instead of a vision cone — the drone's sensor sees all
  around, which is simple and still makes hiding work.
- **Lose range (500) bigger than notice range (350)** — otherwise a drone at about 350 px would
  switch between chasing and searching every frame.
- **Searching ends after 3 s even if the drone can't reach the spot** (for example, blocked by a
  crate) — so it can never get stuck in that state.
- **Step 9 changes:** levels no longer add chasing (it's there from the start); they only make drones
  faster and add one, and the chase speed is capped at 95 % of the robot's so escape stays possible.
- **Removed the temporary Esc key** — losing all lives now ends the round, and Esc during play could
  end a good run by accident. Closing the window still quits at any time.
- **A minimal lives display in this step** (the word "Lives" and purple squares) — the step's test
  "a hit costs a life" can't be checked without seeing the lives. Step 7 adds the full HUD.
- **One movement helper for robot and drones** — the same "x then y, stop at walls" code was going to
  be written twice.
- Measured: a robot that never moves is found and loses all 3 lives after 7–21 s (10 rounds). That
  feels right for level 1, since a moving player can run and hide.
- Not tested: playing with real key presses — the student does that.

**Files changed:** `game.py`, `docs/GAME_PLAN.md`, `docs/WORK_PLAN.md`, `docs/LOGBOOK.md`

**Suggested commit:** `feat: add drones that chase and search, collisions and lives`

**Git actions (student):** `c68f13c` "feat: add drones that chase and search, collisions and lives" on
`feature/drones`, pushed; Pull Request #1 "Step 6: drones that chase and search" into `Game`, merged
(`bcd7554`); switched to `Game` and pulled. (The first time, the PR hadn't been created yet, so `Game`
was still at step 5 — the AI noticed before starting step 7 and explained the remaining steps.)

---

## Entry 012 — 2026-10-15 — Step 7: batteries, score and HUD

**Prompt (verbatim):**
> ok, 7

(Two earlier "step 7" prompts didn't change the project: the first time step 6 was not committed
yet, the second time the drones Pull Request hadn't been merged. Both times the AI stopped and
explained the Git steps instead of building on top.)

**Intent:** Do step 7 of the work plan: 5 batteries that respawn when collected, the score (+10 per
battery, +1 per second), and the HUD with score, lives, level and an arrow to the nearest battery.

**What the AI did:**
- Checked the repo (read-only): on `Game`, PR #1 merged (`bcd7554`), working tree clean. Noticed
  that after the branch switch all edited files are CRLF in the working copy (Git converts them
  because of `core.autocrlf=true`), and used CRLF for the scripted doc edits.
- Added to `game.py`:
  - `class Battery`: a yellow cell with a lightning bolt inside a softly pulsing ring;
  - `Game.spawn_battery()`: a free spot at least 400 px from the robot and 300 px from the other
    batteries; `Game.collect_batteries()`: +10, a floating "+10", and a new battery elsewhere;
  - the survival bonus (+1 per full second, only while playing), `score`, `level` (shown, stays 1
    until step 9) and `popups` in `reset()`;
  - `draw_hud()`: a see-through dark bar with the score on the left, the level in the middle and the
    lives on the right as three slots (a lost life leaves an empty outline). It replaces step 6's
    minimal lives display;
  - `draw_battery_arrow()`: when no battery is on screen, a yellow arrow at the screen edge (below
    the HUD) points from the robot towards the nearest battery;
  - constants for batteries, popups and the HUD.
- Tested with a script outside the repo (38 checks, all passed). The main ones:
  - **spawning:** 200 rounds of batteries are never in or touching an obstacle, never near the robot,
    never bunched together;
  - **collecting:** +10, a popup, and a new far-away battery; no double pickup; driving into one in
    normal play collects it;
  - **survival points:** +1 per second at 60 and at 30 FPS; none on the welcome or game over screens;
    R resets score, level, batteries and popups;
  - **HUD:** layout, text inside the bar, no overlaps even with a 6-digit score, 2 filled and 1 empty
    life slots, no HUD on the other screens;
  - **arrow:** at 300 random spots it points at the nearest battery (within 1°) and always sits near
    the screen edge below the HUD; it's hidden when a battery is visible;
  - **fuzz:** 20 000 frames with drones: the score never drops and there are always 5 valid batteries.
  Regression: the step 3–6 tests still pass, except step 6's two checks for the old top-left lives
  display, which moved into the new HUD bar (now covered by the step 7 tests). I looked at screenshots
  of the start (HUD and arrow) and of a battery with a "+10" popup.
- Updated `docs/GAME_PLAN.md` to v4.1 and `docs/WORK_PLAN.md` to v2.3 (step 7 tests).

**Decisions:**
- **Arrow only when no battery is on screen** (as in the work plan) — when one is visible, the player
  doesn't need help, and an arrow would just be clutter.
- **The arrow is placed from the screen centre but points from the robot** — near the map corners the
  robot is off-centre (the camera stops at the edges), and starting from the robot could put the arrow
  outside the screen. The direction is still exact (tested within 1°).
- **Batteries at least 300 px apart** — otherwise two could appear side by side, which is less fun
  and makes the arrow less useful.
- **A floating "+10"** — small, but it shows clearly that the pickup counted (requirement 6).
- **Empty slots for lost lives** — you can see at a glance how many you've lost, not only how many are left.
- The survival point uses a timer that carries the leftover, so it's exact on average at any frame
  rate (a rounding effect can delay a point by one frame, which can't be noticed).
- Not tested: playing with real key presses — the student does that.

**Files changed:** `game.py`, `docs/GAME_PLAN.md`, `docs/WORK_PLAN.md`, `docs/LOGBOOK.md`

**Suggested commit:** `feat: add batteries, scoring and HUD`

**Git actions (student):** `6c17d37` "feat: add batteries, scoring and HUD" on `Game`, pushed.

---

## Entry 013 — 2026-10-15 — Step 8: game over screen

**Prompt (verbatim):**
> ok, 8

**Intent:** Do step 8 of the work plan: the game over screen shows the final score, the best score
of the session and the level, with R / Enter to play again and Esc / Q to exit (requirement 8).

**What the AI did:**
- Checked the repo (read-only): on `Game`, step 7 committed and pushed (`6c17d37`).
- Changed `game.py`:
  - `best_score` and `new_best` live in `Game.__init__`, not in `reset()`, so they survive between rounds;
  - new `end_round()`: called when the last life is lost; it updates the best score, remembers
    whether this round beat it, and switches to GAME_OVER;
  - `update()` stops right after the hit that ends the round, so no battery or survival point can
    change the score in that same frame;
  - `draw_game_over()` now shows "GAME OVER", the final score (large), "Best N" or a yellow
    "New best score!", the level, and the two options. R / Enter / Esc / Q already worked since step 5.
- Tested with a script outside the repo (22 checks, all passed): the text and layout (fits on screen,
  no overlaps, no HUD); best score over three rounds (first round sets it without a banner; a worse
  round keeps it; a better one shows "New best score!" in yellow; an equal score is not a new best);
  the score freezes on the final frame even when a battery pickup and a survival point would land in
  it; other keys are ignored; Esc / Q exit; R / Enter / keypad Enter each give a fresh round with new
  drones and batteries; a real loop goes through two rounds and quits with Q.
  Regression: steps 3 and 4 pass. Expected failures where old tests checked text this step changes on
  purpose: the step 5 placeholder game over text, the step 6 top-left lives display (moved in step 7),
  and a step 7 check that treated any "Score…" text on the game over screen as the HUD.
  I looked at the screenshots of a normal and a "new best" game over screen.
- Updated `docs/GAME_PLAN.md` to v4.2 and `docs/WORK_PLAN.md` to v2.4.

**Decisions:**
- **Best score of the session only, not saved to a file** — as in the plan; saving it is a stretch goal.
- **No "New best score!" on the first round** — there is nothing to beat yet, so the message would
  mean nothing. The first round shows "Best N" instead.
- **Freeze the score on the final frame** — otherwise the screen could show a score one battery or
  one second higher than when the robot was actually caught, and the best score would be updated
  with a different number than the one shown.
- Big score, smaller best and level — the final score is the most important number on the screen.
- Not tested: playing with real key presses — the student does that.

**Files changed:** `game.py`, `docs/GAME_PLAN.md`, `docs/WORK_PLAN.md`, `docs/LOGBOOK.md`

**Suggested commit:** `feat: add game over screen with replay and exit`

**Git actions (student):** `19c400d` "feat: add game over screen with replay and exit" on `Game`, pushed;
then created the branch `feature/difficulty` for step 9.

---

## Entry 014 — 2026-10-15 — Step 9: levels and increasing difficulty

**Prompt (verbatim):**
> step 9

**Intent:** Do step 9 of the work plan (requirement 9): a new level every 50 points, where the drones
get 10 % faster (chase speed capped at 95 % of the robot's) and one more drone joins.

**What the AI did:**
- Checked the repo (read-only): on `feature/difficulty`, step 8 committed and pushed (`19c400d`).
- Changed `game.py`:
  - `Drone.set_level(level)`: patrol and chase speed = base × 1.1^(level − 1), both capped at
    `DRONE_MAX_SPEED` (95 % of the robot's speed, 247 px/s); new drones take the level as an argument;
  - drones now keep a unit `direction` instead of a `velocity`, and multiply it by `patrol_speed`
    when they move, so a level up changes the speed of every drone at once, without a hack;
  - `Game.update_level()`: level = 1 + score ÷ 50; on each level up every drone gets the new speed,
    one new drone spawns far from the robot (up to 15), and "Level N" flashes below the HUD
    (`draw_level_banner()`, fades out over 1.5 s); a `while` loop handles a battery crossing a boundary;
  - `reset()` sets the level before spawning drones (they need it), and resets the banner.
- Tested with a script outside the repo (29 checks, all passed). The main ones:
  - **levels:** the level formula at ten scores; level 2 at 50 points with 7 drones, all exactly
    10 % faster; jumping two levels at once adds two drones; the speed table for levels 1–20 matches
    the formula and the cap; the drone count stops at 15 even at level 101;
  - **speed:** a patrolling drone speeds up immediately after `set_level`, keeping its direction;
  - **escaping:** at level 20 a chasing drone flies at exactly 247 px/s, and the robot still slowly
    outruns it;
  - **normal play:** 50 s of survival gives level 2 and the banner, which then disappears; a battery
    that crosses 50 levels you up in the same frame;
  - **game over and reset:** game over shows the level reached; R resets to level 1 with 6 base-speed drones;
  - **endurance:** 6000 frames at level 9+ with 15 drones: nothing inside obstacles or outside the map,
    no drone over the cap, about 0.6 ms per frame for update + draw.
  Regression: the step 3 and 4 tests pass. The old step 6 test had to be adapted to the
  `velocity` → `direction` rename and to drones joining mid-run; then only its known check of the
  old top-left lives display fails. The expected failures from earlier steps remain (old game over
  text in step 5, the "Score…" check in step 7), and step 8's test now sees "Level 3" for a score of
  120, which is correct. I looked at a screenshot of the level-up banner.
- Updated `docs/GAME_PLAN.md` to v4.3 and `docs/WORK_PLAN.md` to v2.5.

**Decisions:**
- **Cap both speeds, not only the chase speed** — otherwise at level 8+ a patrolling drone would fly
  faster than the robot and then slow down when it starts chasing, which would look odd.
- **At most 15 drones** — the map is 3 × 3 screens; more drones would fill it up and make the game
  impossible rather than harder.
- **"Level N" banner** — without it a level up is easy to miss, since the HUD number changes quietly.
- **`direction` instead of `velocity`** — a cleaner way to change the speed: the first version needed
  a `hasattr` check, which is confusing to read, so it was refactored before testing.
- Difficulty curve: survival alone gives a level every 50 s; batteries make it faster. Drones are at
  full speed from level 8, so after that only the number of drones keeps growing.
- Not tested: playing with real key presses and how the difficulty feels — the student does that.

**Files changed:** `game.py`, `docs/GAME_PLAN.md`, `docs/WORK_PLAN.md`, `docs/LOGBOOK.md`

**Suggested commit:** `feat: add levels and increasing difficulty`

**Git actions (student):** `ecc2cc6` "feat: add difficulty levels" on `feature/difficulty`, pushed. The
Pull Request into `Game` was not created yet at the time of the next prompt (see Entry 015).

---

## Entry 015 — 2026-10-15 — Step 10: pause, minimap and hit flash

**Prompt (verbatim):**
> ok, check the state an dproceed

**Intent:** Check where the project stands and continue with the next step of the work plan:
step 10 (optional polish) — pause, a minimap and small visual touches.

**What the AI did:**
- Checked the state (read-only, including `git ls-remote` and `gh pr list`): on `feature/difficulty`,
  step 9 committed and pushed (`ecc2cc6`), but no Pull Request yet, so `Game` on GitHub is still at
  step 8. Creating and merging the PR is the student's job (CLAUDE.md rule 1), so the AI didn't do it
  in the browser. Instead it continued with step 10 in the working tree, which doesn't touch the
  pushed branch, and gave the student a Git sequence that merges the PR and carries the new work
  onto `Game` (see below).
- Added to `game.py`:
  - `STATE_PAUSED`: P or Esc pauses and resumes; the game also pauses by itself when the window loses
    focus (`WINDOWFOCUSLOST`); the pause screen shows the dimmed map and HUD with "PAUSED";
  - `build_minimap()` (floor, walls and obstacles drawn once at 1/16 scale) and `draw_minimap()`
    (bottom-right: battery, drone and robot dots, and a white frame for the camera view); M hides it;
  - a red flash over the map for 0.3 s when a drone hits the robot;
  - the welcome screen's controls line now reads "Arrow keys or WASD: move  P: pause  M: map".
- Tested with a script outside the repo (32 checks, all passed). The main ones:
  - **pause:** P and Esc both pause; while paused nothing moves or counts (robot, drones, score,
    timers, camera); other keys do nothing; resuming doesn't cause a jump; focus loss pauses only
    during play; Esc still exits from the game over screen; closing the window while paused quits;
  - **minimap:** 150 × 112; dots for the robot, a battery and a drone, the obstacles and the view
    frame all at the right pixels; M toggles it and the choice is kept for the next round; it isn't
    shown on the welcome screen;
  - **hit flash:** it tints the screen red, then fades;
  - **fuzz:** 15 000 frames with pausing and minimap toggling; about 0.5 ms per frame with 15 drones.
  All earlier step tests still pass, apart from the known expected differences. Looking at the
  screenshots showed the minimap was a bit see-through (a pillar behind it showed through), so it was
  made more solid (alpha 200 → 230).
- Noticed that Git Bash's `sed -i` had turned `game.py`'s line endings from CRLF to LF; converted it
  back, so the diff only shows real changes.
- Updated `docs/GAME_PLAN.md` to v4.4 and `docs/WORK_PLAN.md` to v2.6.

**Decisions:**
- **Did step 10 although it's optional** — it's quick, and pause and the minimap make the game much
  easier to play and to record for the demo video. The README (step 11) then describes the final controls.
- **Esc pauses as well as P** — most players press Esc first; it's safe now, because it no longer ends the round.
- **Pause automatically when the window loses focus** — clicking another window (or starting the
  screen recorder for the demo) won't lose lives in the background.
- **Minimap in the bottom-right, drawn under the battery arrow** — the arrow stays visible on top
  when both are in that corner.
- **Red hit flash** as the "small visual touch" — makes a hit impossible to miss, together with the blink.
- Not tested: playing with real key presses — the student does that.

**Files changed:** `game.py`, `docs/GAME_PLAN.md`, `docs/WORK_PLAN.md`, `docs/LOGBOOK.md`

**Suggested commit:** `feat: add pause, minimap and visual polish`

---

## Entry 016 — 2026-10-15 — Step 11: README and requirements

**Prompt (verbatim):**
> realize step 11 of the plan to the best of your ability, ask me for design decisions if you have any ideas on how to improve the game design

**Intent:** Do step 11 of the work plan (full `README.md` and `requirements.txt`), and suggest game
design improvements where the AI has ideas.

**What the AI did:**
- Wrote `requirements.txt` (`pygame>=2.5`).
- Rewrote `README.md`: what the game is, scoring, install (clone, `git switch Game`,
  `pip install -r requirements.txt`), run, a controls table, tips, project structure, and links to
  the docs.
- Made `docs/screenshot.png` (800 × 600) with a short script outside the repo that runs the real game
  headlessly (`SDL_VIDEODRIVER=dummy`) for 90 frames and saves the frame. It shows the HUD, a chasing
  drone, obstacles and the minimap. The student can replace it with their own screenshot.
- Checked the controls in the README against `handle_event()` in `game.py`; `game.py` itself was not changed.
- Updated `docs/WORK_PLAN.md` to v2.7.
- Design ideas were not applied (one feature per prompt); they are listed in the reply for the student to choose.

**Decisions:**
- **`pygame>=2.5`** — the version range the game was developed with (2.5.8 on the student's machine, 2.6.1 here).
- **Python version stated as "Python 3, developed with 3.14"** — older versions were not tested.
- **README tells readers to `git switch Game`** — `game.py` lives on the `Game` branch until the final merge into `main`.
- **Generated the screenshot instead of waiting for one** — the README renders correctly right away.
- Not tested: a fresh-clone install (that is step 12).

**Files changed:** `README.md`, `requirements.txt`, `docs/screenshot.png`, `docs/WORK_PLAN.md`, `docs/LOGBOOK.md`

**Suggested commit:** `docs: add README and requirements.txt`

**Git actions:** committed by the AI in the cloud session (see Entry 017): `685f2a2` "docs: add README and requirements.txt".

---

## Entry 017 — 2026-10-15 — Finishing the game: dash, shield, sound, saved best score

**Prompts (verbatim):**
> explain more clearly, i cant do commits since you operate in the cloud not on my folder right?

> i am ok iwth you doing commits, finish the game, stay within the specify requirements for the project cpecified in the pdf file,  when you are done I'll test it and we can improve

> additionaly try to make the game the best way you can

**Intent:** Since this session runs in the cloud on its own copy of the repository, let the AI make
the commits; finish the game within the brief and make it as good as possible, for the student to
test afterwards.

**What the AI did:**
- Explained that the cloud session works on its own clone: the student's local folder doesn't see
  its changes. This clone has no GitHub remote and the session has no access to the repository, so
  the AI commits locally and hands over a **Git bundle** that the student pulls from, then pushes.
- Re-read the brief (`materials/DELIVERABLE.GAME_AI_PR.pdf`). Requirements 2–11 were already met
  after step 10, so the extras were chosen to deepen them without changing anything the brief asks for.
- Committed step 11 (README, requirements, screenshot), then added four features, one commit each,
  `game.py` runnable after every one:
  1. **Dash (Space):** 2.6 × speed for 0.18 s, 2.5 s cooldown shown as a bar in the HUD, purple
     afterimage trail. The headless test caught a bug in the first version: back-to-back dashes
     ignored the held keys. Fixed, so a dash always goes where you're steering.
  2. **Shield power-up:** a cyan pickup appears 12 s after the last shield ended (edge arrow and
     minimap dot). For 6 s the robot can't be hurt, drones that see it flee (new `DRONE_FLEE`
     state), and touching one destroys it for **+25**, with sparks and a screen shake. The drone is
     replaced 4 s later far from the robot, so the level's drone count stays the same.
  3. **Sound effects** synthesized at start-up from a table of notes (no sound files): battery,
     dash, "spotted" alert (rate-limited), hit, shield, smash, level up, game over. N mutes; the
     pause screen shows the setting. Without a sound device the game runs silently.
  4. **Best score saved** in `best_score.txt` next to `game.py` (git-ignored), shown on the welcome
     screen; the game over screen adds time survived, batteries collected and drones smashed.
- Tested headlessly (`SDL_VIDEODRIVER=dummy`) with scripts outside the repo:
  - dash distance, cooldown, and 600 chained dashes into walls at the longest time step (never
    inside an obstacle or out of the map);
  - shield spawn rules, pickup, fleeing, smashing (+25, no life lost), respawn, expiry, and the
    15-drone limit including drones waiting to respawn;
  - sounds with mono, stereo and no audio device; mute in play and pause;
  - best score saving and loading, a corrupt file, and a read-only location;
  - a 30 000-frame random-play fuzz over 54 rounds: robot and drones always inside the map and
    outside obstacles, always 5 batteries, at most 15 drones.
  Screenshots of the welcome, pause and game over screens were checked for layout, and
  `docs/screenshot.png` was regenerated to show the shield and the dash.
- Updated `README.md` (new mechanics and keys, an assignment requirements table), the `game.py`
  docstring, `docs/GAME_PLAN.md` (v5), `docs/WORK_PLAN.md` (v2.8, new step 10b with tests, steps
  1–11 ticked), `docs/GUIDELINES.md` (v1.2, cloud-session exception, checklist ticks), and
  `CLAUDE.md` rule 1 (the same exception).

**Decisions:**
- **Dash on Space**: the brief names the spacebar, and a skill makes escaping depend on timing
  rather than just holding a direction.
- **Shield that destroys drones**: requirement 6 lists "destroying enemies". It also turns the
  tables for a few seconds (drones flee and you hunt them with the dash), which gives the game
  a rhythm without making it easier overall: smashed drones come back.
- **Generated sounds instead of files**: no assets to install or license, and the game still runs
  right after `pip install pygame`.
- **Best score in a git-ignored file next to `game.py`**: it survives closing the game but never
  ends up in a commit; any read or write error just falls back to 0.
- **The levels are unchanged** (10 % faster drones, one more per level, speed capped below the
  robot's): they already meet requirement 9 and were tested in step 9.
- **The AI commits, but never pushes or merges**: the student allowed commits, and the session
  has no access to GitHub anyway.
- Not tested: playing with a real keyboard and listening to the sounds. The student does that next.

**Files changed:** `game.py`, `.gitignore`, `README.md`, `docs/screenshot.png`, `CLAUDE.md`,
`docs/GAME_PLAN.md`, `docs/WORK_PLAN.md`, `docs/GUIDELINES.md`, `docs/LOGBOOK.md`

**Commits (by the AI, in the cloud session):** `feat: add dash on Space with cooldown meter in the HUD`,
`feat: add shield power-up that lets the robot destroy drones`, `feat: add generated sound effects
and N to mute`, `feat: save the best score between sessions and show round stats`,
`docs: update README and plans for the finished game`

**Git actions (student):** pull the bundle into the local repository, push `feature/difficulty`,
and merge it into `Game` with a Pull Request.

---

## Entry 018 — 2026-10-15 — Play-test changes: bigger window and map, depot with a boss, crushers, steam

**Prompt (verbatim, dictated):**
> It worked, it's great, it's really nice, it's really fun, but uh, a few changes. First of all, I don't want to see every drone on the map because I just end up looking only at the map and just avoiding uh, all of them. So that's very easy to avoid. Then I want to I wanted to uh, make the shield longer if you kill a drone. So make a drone kill drone kill um, reduce the like elongate the shield. So that you can get a serious kill. Series. As well as make the drones disappear for longer, not 4 seconds, make it like 10, 15. Uh, yeah, so make the, make the make it so that the map doesn't show all the drones, just in some kind of proximity, like only a bit more than you can see. Then propose some moving features on the map. I would like them I would like there to be a way to kill drones or lose them in some place. As well as make the map bigger so that there can be like a stash of bigger batteries. That are there. Like so that there is a place where more will spawn. And make the screen bigger as well. The, the, the window is really small. I would like it to be full screen or at least bigger window.

**Design questions the AI asked, and the student's answers:**
- Moving map features (EMP pads / crusher presses / blast doors / steam vents) → **crusher presses and steam vents**
- Window size → **1280 × 720 with F11 for fullscreen**
- Battery stash (fenced depot / open zone / guarded depot) → **"lets make a boss"**
- Kill streak → **+3 s per kill and growing points (25, 50, 75…)**

**Intent:** Fix what made the game too easy (the minimap showed every drone), reward shield streaks,
and add depth: a bigger map with a battery stash guarded by a boss, moving hazards that can kill
drones, places to hide, and a bigger window.

**What the AI did** (one commit per feature; `game.py` runnable after each):
1. **1280 × 720 window** opened with `pygame.SCALED`, so **F11** toggles fullscreen (scaled, same
   picture) from any screen; all screen layouts moved to the new size; the robot isn't drawn on
   the game over screen any more (it overlapped the stats).
2. **Minimap radar:** drones and the boss only show within 300 px beyond the screen edges (a grey
   frame on the minimap).
3. **Shield streaks:** each kill adds 3 s to the shield (up to 12 s left), points 25 × streak,
   "+50 x2 STREAK" popups and the streak in the HUD; drones respawn after 12 s instead of 4 s.
4. **4000 × 3000 map** with a new fixed layout of 53 obstacles (made once with a helper script,
   checked for the 120 px gap rule and full reachability) and a **battery depot**: a walled room
   in the bottom-right corner with two doors where big green batteries (+30) appear every 8 s, up
   to 3. More drones (10 at the start, up to 24) and batteries (8) for the bigger map.
5. **Boss drone** guarding the depot: circles inside it, chases the robot near it (slower than the
   robot, never far from the depot), 3 health (shield rams or crushers), +200, back after 45 s.
6. **Crusher presses** (8, one outside each depot door): up 2.6 s, shaking red-light warning
   0.8 s, down 0.5 s. Down, they destroy drones (+25 only if the drone was chasing the robot, so
   it was lured), hit the boss, and cost the robot a life unless shielded.
7. **Steam vents** (8): a cloud for 5 s every 9 s; inside it the robot is hidden from drones and the boss.
- Tests (headless scripts outside the repo): each feature separately (fullscreen key, radar,
  streak points and shield cap, map layout rules and reachability, depot spawning and pickup, boss
  guarding/chasing/returning/3 hits/no double hits/respawn, crusher phases and every crush case,
  steam hiding and un-hiding), the earlier tests, and a 30 000-frame random-play fuzz (robot and
  drones never inside obstacles or outside the map). Performance with 24 drones: about 3 ms per
  frame (median), under 10 ms at worst apart from rare pauses of the shared test machine.
- Updated `README.md` (new features, controls, requirements table, new screenshot), the
  `game.py` docstring, `docs/GAME_PLAN.md` (v6) and `docs/WORK_PLAN.md` (v2.9, new step 10c with tests).

**Decisions:**
- **The boss is how the stash is guarded** (student's answer). It is slower than the robot and
  stays near the depot, so you can always escape it, and the crushers outside the doors give a
  second way to beat it besides the shield.
- **A crushed drone gives points only if it was chasing the robot**, so random patrol accidents
  don't hand out free points; luring is the skill.
- **The shield makes you safe from crushers too**, so a streak isn't ended by a press.
- **The radar range is 300 px beyond the screen**, "a bit more than you can see" as asked.
- **The map layout was generated once and frozen** in `OBSTACLES`, like the old hand-made list,
  so it's the same every game and was checked for fairness.
- **1280 × 720** fits most laptop screens even with Windows display scaling; fullscreen scales
  the same picture, so requirement 11 (one consistent screen size) still holds.
- Not tested: real keyboard play, real fullscreen on Windows, and how the sounds feel. The student does that next.

**Files changed:** `game.py`, `README.md`, `docs/screenshot.png`, `docs/GAME_PLAN.md`,
`docs/WORK_PLAN.md`, `docs/LOGBOOK.md`

**Commits (by the AI, in the cloud session):** the seven `feat:` commits listed in WORK_PLAN step 10c,
then `docs: update README and plans for the play-test changes`

**Git actions (student):** pull the new bundle into `feature/difficulty`, push, and merge into `Game` with a Pull Request.

---

## Entry 019 — 2026-10-15 — Second play test: belts and presses, steam, loading bay, the Charger, softer sounds

**Prompt (verbatim, dictated):**
> Okay, um, I really don't like the press animation. And the sounds of the vents is a bit aggressive. Overall, the sounds are too aggressive. Let's see. Get some better sound design. But get the the the hydraulic press doesn't look like a hydraulic press. It just doesn't. I think it should be sideways. So my suggestions are make conveyor belts walkable, so that if you get on them, it moves you or speeds you up or slows you down. Either way, and on some of them, place presses that go from the sides and just crush things. And make drones follow you on the conveyor belts, but not are make so make it so that drones aren't affected by the either by the by the conveyor belts, only the press. Now the press should work in a rhythm and have a light on them on it. As well as make the vents cover you but not only when you're in them, but make them not see through for the drones so that they don't see you through them when they are on. As for the boss, the depot doesn't make any sense. It's ugly, it's just a block. Change it. Yeah, we will come back to the we have to come back to the drawing board with the boss fight. I have no idea how to get it.

**Design questions the AI asked, and the student's answers:**
- Boss fight (Charger / press trap / overheat / no boss) → **Charger**: it aims, charges in a straight line, and is stunned and vulnerable after crashing into something
- Depot look (loading bay / charging station / fenced yard) → **Loading bay**

**Intent:** Make the hazards read and feel right (a press that looks like one, softer sounds),
turn the conveyors into part of the gameplay, make steam a real hiding tool, and replace the
walled depot and its boss with something that looks and plays better.

**What the AI did** (one commit per change; `game.py` runnable after each):
1. **Sound design:** a new synthesizer with sine and triangle tones and low-pass-filtered noise,
   smooth fade-ins and fade-outs, mixed layers and a soft limiter, at a lower overall volume. The
   steam is a quiet whoosh; hits, smashes and presses are low thumps. New sounds for the big
   battery and for the boss aiming and crashing.
2. **Steam blocks the view:** drones and the boss can't see the robot through any cloud (a
   line–circle check), so the robot is hidden behind a cloud as well as inside it.
3. **Walkable belts:** the nine conveyors are no longer obstacles but 100 px wide belts that carry
   the robot at 150 px/s (with or against its movement); sliding chevrons show the direction.
   Drones fly over them. The floor crusher pads were removed.
4. **Sideways presses** on six belts: solid housings on both sides, jaws that slam together across
   the belt on a rhythm, a status light on each housing (green / blinking amber / red). Shut, they
   destroy drones (+25 if lured), hit the boss, and cost the robot a life unless shielded. One
   press was moved to another belt so the housings keep at least 90 px from walls and obstacles.
5. **Loading bay:** the depot walls are gone; an open yard with lighter concrete, a dashed yellow
   boundary, painted parking bays and three charging pads (each refills its big battery 8 s after
   it's emptied, with a filling ring); crates, a machine and a pillar around the edge.
6. **The Charger:** the boss hovers around the bay; when it sees the robot it aims for 1 s
   (flashing, a red lane, locked for the last 0.35 s), then charges at 720 px/s. Crashing into an
   obstacle or a wall stuns it for 2.2 s, and touching it then is a hit; otherwise touching it
   costs a life. Three hits (or press slams) destroy it for +200.
- Tests (headless scripts outside the repo): belts (carry speed, with/against, drones unaffected,
  never pushed into obstacles), presses (all phases, lured drone, robot, shield, riding through
  while open), layout rules and full reachability with the housings, steam blocking the view from
  behind a cloud, charging pads, the Charger (hovering, aiming and locking, charging, crashing into
  a crate, stunned hits, no double hits, touch damage, shield, destruction, respawn, and a
  6000-frame fuzz of charges that never ends inside an obstacle or outside the map), and all
  earlier tests and the 30 000-frame random-play fuzz.
- Updated `README.md`, the `game.py` docstring, `docs/GAME_PLAN.md` (v7), `docs/WORK_PLAN.md`
  (v2.10, step 10d) and the screenshot.

**Decisions:**
- **Belts push the robot only; drones ignore them** — as asked, so a belt is the robot's tool and
  the drones still follow you onto it, which is exactly how you lure them into a press.
- **Presses close across the middle of the belt from both sides** — this reads as a hydraulic press
  from above, and the belt itself decides who arrives in it and when.
- **The Charger can only be hurt while stunned (or by a press)** — the fight is about baiting its
  charge next to something solid; the shield keeps you safe but isn't a shortcut.
- **The aim locks 0.35 s before the charge** — enough time to dash sideways if you're paying attention.
- **A housing may stand 90 px from other objects** (instead of the usual 120 px): still more than
  twice the robot's size and wider than the boss.
- Not tested: real keyboard play, how the new sounds feel on speakers, real fullscreen on Windows.

**Files changed:** `game.py`, `README.md`, `docs/screenshot.png`, `docs/GAME_PLAN.md`,
`docs/WORK_PLAN.md`, `docs/LOGBOOK.md`

**Commits (by the AI, in the cloud session):** the commits listed in WORK_PLAN step 10d, then
`docs: update README and plans for the second play test`

**Git actions (student):** pull the new bundle into `feature/difficulty`, push, and merge into `Game` with a Pull Request.

---

## Entry 020 — 2026-10-15 — Preparing the submission: landing page on `main`, finished game on `Game`

**Prompt (verbatim, dictated, shortened to the requests):**
> The game is done. I'm preparing to send it in. Please tell me, is it, does it look good? [...] I think I'm gonna leave main empty, or with a readme explaining what's going on. [...] just a readme explaining the subject that we use AI, but we try to learn GitHub. And direct the teacher to go to branch game. Keep it really clean so it's easy to see where the game is. [...] as well as check if it's ready to send in. I know the game works. [...] I'm worried about the README files. Are they okay?

Follow-up prompts (also dictated): how to delete branches in detail; "I have to create pull requests. Screw your pull request. [...] the game should have the best thing now. I'll check it."; then the terminal errors below.

**Intent:** Review the repository before submitting, make `main` a clean landing page, and make sure the
`Game` branch holds the finished game.

**What the AI did:**
- Reviewed all branches read-only: the finished game was only on `feature/difficulty`; GitHub's `Game`
  was 24 commits behind. `game.py` compiles and the README's keys and numbers match the code.
- Judged the `Game` README good (overview, screenshot, install, run, play, requirements table).
- Wrote a new `main` README (link to `Game`, course and Git-learning note, branch table, how it was
  built) and extended `.gitignore` with `best_score.txt`.
- Explained branch deletion, then (after the student's objection) replaced the Pull Request route with
  a local fast-forward merge and push.
- Diagnosed the push error: the local branch had been created as lowercase `game`, while GitHub's is `Game`.
  Windows ignores letter case, so a direct rename failed; renaming through a temporary name fixed it.
- Updated `docs/WORK_PLAN.md` (v2.11) and `docs/GUIDELINES.md` (v1.3): `main` stays a landing page,
  `Game` is not merged into `main`.

**Decisions:**
- **`main` is a landing page, not a copy of the project** — the student's choice: there is no single main
  thing to see, so each assignment lives on its own branch and the professor is pointed to `Game`.
- **No Pull Request for the final merge** — the student works locally and pushes; a fast-forward merge is
  enough and keeps the history linear. (The earlier PR #1 for `feature/drones` stays as practice.)
- **Branch names are case-sensitive on GitHub** — the brief requires exactly `Game`.
- Still open: delete the old feature branches (optional), invite the professor, Aula Global, demo video, email the professor.

**Files changed:** `README.md` (on `main`), `.gitignore`, `docs/WORK_PLAN.md`, `docs/GUIDELINES.md`, `docs/LOGBOOK.md`

**Suggested commit (on `Game`):** `docs: main is a landing page; add submission log entry`

**Git actions (student):** cleaned `main` (`355b56f` "make main a landing page that points to the Game branch"),
renamed the local `game` branch to `Game` and pushed it with upstream tracking; `origin/Game` now
points to `c0e9b1f`.

