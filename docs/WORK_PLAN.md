# Work Plan

**Version:** v2.11 (2026-10-15) · **Deadline:** game working before class on **Friday 16 October 2026**

A step-by-step route from an empty `game.py` to the delivered project. Follow the steps in order
and tick each box when it's done. The game design itself is in [GAME_PLAN.md](GAME_PLAN.md).

---

## Overview

| ✓ | Step | What you get | Branch | Session |
|---|---|---|---|---|
| ✓ | 0 | `Game` and `ROS` branches on GitHub | — | Wed 14 |
| ✓ | 1 | A window with a working game loop | `Game` | Wed 14 |
| ✓ | 2 | Purple robot that moves and faces its direction | `Game` | Wed 14 |
| ✓ | 3 | Big map and a camera that follows the robot | `Game` | Wed 14 |
| ✓ | 4 | Obstacles that block the robot | `Game` | Wed 14 |
| ✓ | 5 | Welcome screen and game states | `Game` | Thu 15 |
| ✓ | 6 | Drones, collisions and lives | `feature/drones` → PR | Thu 15 |
| ✓ | 7 | Batteries, score and HUD | `Game` | Thu 15 |
| ✓ | 8 | End screen: play again or exit | `Game` | Thu 15 |
| ✓ | 9 | Levels and increasing difficulty | `feature/difficulty` → PR | Thu 15 |
| ✓ | 10 | *(optional)* Pause, minimap, polish | `Game` | Thu 15 |
| ✓ | 10b | *(extra)* Dash, shield, sound, saved best score | `feature/difficulty` | Thu 15 |
| ✓ | 10c | *(extra)* Bigger window and map, depot and boss, crushers, steam vents | `feature/difficulty` | Thu 15 |
| ✓ | 10d | *(extra)* Belts and side presses, loading bay, the Charger boss, softer sounds | `feature/difficulty` | Thu 15 |
| ✓ | 11 | `README.md` and `requirements.txt` | `Game` | Thu 15 |
| ☐ | 12 | Final test, `main` landing page, demo video, submission | `Game` / `main` | Thu 15 / Fri 16 |

Steps 1–9, 11 and 12 are required. Step 10 is only if there's time.
If you fall behind, cut step 10 first, then simplify step 9 to "faster drones only".
The code behind each step is planned in [GAME_PLAN.md, section 8](GAME_PLAN.md#8-code-plan-gamepy).

---

## The routine for every step

```
1. Prompt   →  ask the AI for the step (the suggested prompt is below each step)
2. Read     →  skim what the AI changed and its explanation
3. Test     →  python game.py  — go through the step's test list
4. Commit   →  git add .
               git commit -m "<message from the step>"
               git push
5. Tick     →  mark the step ✓ in the overview table above
```

The AI writes the logbook entry for each step. If a test fails, don't commit; tell the AI what
went wrong in the next prompt.

---

## Step 0 — Branches

**Goal:** the branch structure the brief requires.

```bash
git switch -c Game
```
```bash
git push -u origin Game
```
```bash
git switch main
```
```bash
git switch -c ROS
```
```bash
git push -u origin ROS
```
```bash
git switch Game
```

**Check:** on GitHub, the branch dropdown shows `main`, `Game` and `ROS`; `git branch` shows `* Game`.

---

## Step 1 — Window and game loop

**Goal:** `game.py` opens an 800 × 600 window running at 60 FPS and closes cleanly.

**Prompt:** *"Step 1 of the work plan: create game.py with the constants, the window and the game loop with a clock."*

**Test:**
- [ ] `python game.py` opens a dark 800 × 600 window with a title
- [ ] Closing the window ends the program without errors in the terminal

**Commit:** `feat: add game window, constants and main loop`

---

## Step 2 — The purple robot

**Goal:** a purple robot you drive with the keyboard.

**Prompt:** *"Step 2: add the purple robot with 8-direction movement (arrows and WASD) that turns to face where it moves."*

**Test:**
- [ ] The robot is purple and sits in the middle of the screen
- [ ] Arrow keys and WASD move it; diagonals aren't faster than straight lines
- [ ] Its eyes/antenna point in the direction of movement
- [ ] It can't leave the screen (later: the map)

**Commit:** `feat: add purple robot with keyboard movement`

---

## Step 3 — Big map and camera

**Goal:** a 2400 × 1800 map with the camera following the robot.

**Prompt:** *"Step 3: add the big map with floor grid and border walls, and a camera that smoothly follows the robot and stops at the map edges."*

**Test:**
- [ ] The floor scrolls as the robot moves; the camera trails smoothly behind it
- [ ] In the corners, the camera stops and the robot moves towards the screen edge
- [ ] The robot can't drive through the border walls

**Commit:** `feat: add scrolling map and smooth-follow camera`

---

## Step 4 — Obstacles

**Goal:** the factory floor isn't empty: machines, crates, conveyors and pillars block the robot
(design in [GAME_PLAN.md, section 8.3](GAME_PLAN.md#83-obstacles)).

**Prompt:** *"Step 4: add the fixed obstacle layout (machines, crates, conveyors, pillars) and make the robot collide with them and slide along them."*

**Test:**
- [ ] Obstacles are spread over the whole map and the area around the start is clear
- [ ] The robot can't drive through any obstacle
- [ ] Driving diagonally into an obstacle makes the robot slide along it instead of sticking
- [ ] Every part of the map can be reached; no gap is too narrow for the robot

**Commit:** `feat: add obstacles that block the robot`

---

## Step 5 — Welcome screen and game states

**Goal:** the game starts on a welcome screen (requirement 2).

**Prompt:** *"Step 5: add the game states with a welcome screen that waits for a key, and a placeholder game-over state."*

**Test:**
- [ ] The game opens on a title screen with instructions and "Press any key to start"
- [ ] Pressing any key starts the game
- [ ] The robot doesn't move before you press a key, even if you hold an arrow key (the factory lights and conveyors keep animating behind the title)
- [ ] While playing, **Esc** shows the placeholder GAME OVER screen (a temporary way to reach it until lives exist in step 6 — removed in step 6)
- [ ] On it, **R** or **Enter** starts a fresh round with the robot back in the middle; **Esc** or **Q** closes the game

**Commit:** `feat: add welcome screen and game state machine`

---

## Step 6 — Drones, collisions, lives *(feature branch + Pull Request)*

**Goal:** enemies that cost lives (requirements 4 and 5), built on a separate branch for PR practice.

**Before prompting**, create the branch:
```bash
git switch -c feature/drones
```

**Prompt:** *"Step 6: add security drones that bounce off walls and obstacles, collisions that cost a life with a short invincibility blink, and game over at 0 lives."*

As actually used: *"lets go, make the drones look for the robot if they notice him nearby"* — see logbook entry 011.

**Test:**
- [ ] Drones are spread over the map, none starts next to the robot or inside an obstacle
- [ ] They bounce off the map walls and off obstacles
- [ ] A drone that sees you nearby chases you (yellow "!"), and you can outrun it
- [ ] Hiding behind a machine or crate breaks its view: it flies to where it last saw you and looks around (white "?"), then patrols again
- [ ] A hit costs a life (the purple squares top-left), the robot blinks, and one touch never takes two lives
- [ ] After the third hit the game goes to game over; R starts a fresh round with 3 lives

**Commit:** `feat: add drones, collisions and lives`, then push the branch:
```bash
git push -u origin feature/drones
```

**Merge through a Pull Request:** on GitHub, click **Compare & pull request**, set **base: `Game`** and
**compare: `feature/drones`**, write a short description, then **Create pull request → Merge pull request**.
Then update your local copy:
```bash
git switch Game
```
```bash
git pull
```

---

## Step 7 — Batteries, score, HUD

**Goal:** something to collect and a visible score (requirements 6 and 7).

**Prompt:** *"Step 7: add 5 batteries on the map that respawn when collected, the score system (+10 per battery, +1 per second) and the HUD with score, lives, level and an arrow to the nearest battery."*

**Test:**
- [ ] 5 batteries are on the map; collecting one adds 10, a "+10" floats up, and a new one appears elsewhere
- [ ] No battery ever appears inside or touching an obstacle
- [ ] The score also rises by 1 every second
- [ ] The HUD stays fixed while the map scrolls: score left, level middle, lives right (a lost life leaves an empty square)
- [ ] The edge arrow points to the nearest battery when none is on screen, and disappears when one is visible

**Commit:** `feat: add batteries, scoring and HUD`

---

## Step 8 — End screen

**Goal:** a proper game-over screen (requirement 8).

**Prompt:** *"Step 8: make the game-over screen show final score, best score and level, with R/Enter to play again and Esc/Q to exit."*

**Test:**
- [ ] Final score, best score of the session and level are shown
- [ ] Play a second round: a worse score keeps the old best; a better one shows a yellow "New best score!"
- [ ] R or Enter starts a fresh game: score 0, 3 lives, level 1, new drones and batteries
- [ ] Esc or Q closes the game without errors

**Commit:** `feat: add game over screen with replay and exit`

---

## Step 9 — Increasing difficulty *(feature branch + Pull Request)*

**Goal:** the game gets harder over time (requirement 9).

```bash
git switch -c feature/difficulty
```

**Prompt:** *"Step 9: add levels every 50 points — drones get 10% faster (chase speed capped at 95% of the robot's) and a new drone joins."*

**Test:**
- [ ] The level number in the HUD goes up every 50 points, and "Level N" flashes in yellow for a moment
- [ ] Drones are visibly faster at higher levels and their number grows (one per level, up to 15)
- [ ] Even at high levels you can still outrun a chasing drone (just barely)
- [ ] The game still runs smoothly (no stutter with many drones)

**Commit:** `feat: add levels and increasing difficulty`, then push and merge with a Pull Request
into `Game`, exactly like in step 6 (`git push -u origin feature/difficulty`, PR, `git switch Game`, `git pull`).

---

## Step 10 — Polish *(optional)*

**Goal:** nicer feel, if time allows.

**Prompt:** *"Step 10: add pause with P, a minimap in the corner, and small visual touches."*

**Test:**
- [ ] P (or Esc) pauses and resumes; nothing moves and the score doesn't count while paused
- [ ] Clicking another window while playing pauses the game
- [ ] The minimap (bottom-right) shows the obstacles, robot, batteries and drones in the right places, and a white frame for what's on screen; M hides and shows it
- [ ] The screen flashes red briefly when a drone hits the robot

**Commit:** `feat: add pause, minimap and visual polish`

---

## Step 10b — Extras *(done by the AI in a cloud session)*

**Goal:** make the game as good as possible within the brief: a skill (dash), a power-up that turns
the tables on the drones (and gives "destroy enemies" points, requirement 6), sound, and a best score
that survives closing the game.

**Prompt (as used):** *"i am ok iwth you doing commits, finish the game, stay within the specify
requirements for the project cpecified in the pdf file, when you are done I'll test it and we can
improve"* + *"additionaly try to make the game the best way you can"* — see logbook entry 017.

**Test:**
- [ ] Space dashes in the direction you're steering (a purple trail); the HUD bar empties and refills in 2.5 s
- [ ] Dashing into a wall or obstacle stops at it, never goes through
- [ ] After about 12 s a cyan shield appears (cyan arrow at the screen edge, cyan dot on the minimap)
- [ ] With the shield: a bubble around the robot, "Shield N" in the HUD, drones flee; touching one smashes it (+25, sparks, shake) and no life is lost
- [ ] The bubble blinks before it ends; afterwards drones hurt again
- [ ] A smashed drone is replaced a few seconds later, far away
- [ ] Sounds play for battery, dash, a drone spotting you, hit, shield, smash, level up and game over; N mutes them (the pause screen shows the setting)
- [ ] Close and restart the game: the welcome screen shows your best score; the game over screen shows time, batteries and drones smashed

**Commits:** `feat: add dash on Space with cooldown meter in the HUD`,
`feat: add shield power-up that lets the robot destroy drones`,
`feat: add generated sound effects and N to mute`,
`feat: save the best score between sessions and show round stats`

---

## Step 10c — Play-test changes *(done by the AI in a cloud session)*

**Goal:** the changes the student asked for after playing: a bigger window, a minimap that doesn't
show every drone, longer shield streaks, and a bigger map with ways to kill or lose drones and a
battery stash guarded by a boss. See logbook entry 018.

**Test:**
- [ ] The window is 1280 × 720; F11 switches to fullscreen and back (in every screen)
- [ ] The minimap shows drones only inside the grey radar frame around the view
- [ ] With the shield, each drone kill adds 3 s and shows "+50 x2 STREAK", "+75 x3 STREAK"…; smashed drones return after about 12 s
- [ ] The map is much bigger; nothing blocks the way to any spot
- [ ] The depot (bottom-right) fills with big green batteries (+30, up to 3)
- [ ] The orange boss circles in the depot, chases you nearby but doesn't follow you across the map; 3 shield rams (or crusher slams) destroy it (+200); it's back after 45 s
- [ ] Crushers shake with a red light, then slam: a chasing drone under one is destroyed (+25), you lose a life if you're under it (not with the shield)
- [ ] Steam clouds come and go; inside one a chasing drone loses you ("?") and "hidden" shows above the robot

**Commits:** `feat: bigger 1280x720 window with F11 fullscreen`,
`feat: minimap shows only drones near the robot (radar range)`,
`feat: shield kill streaks and longer drone respawn`, `feat: bigger 4000x3000 map with a battery depot`,
`feat: add a boss drone that guards the battery depot`,
`feat: add crusher presses that crush drones, the boss and the robot`,
`feat: add steam vents that hide the robot from drones`

---

## Step 10d — Second play test *(done by the AI in a cloud session)*

**Goal:** the student's second round of changes: softer sounds, a press that looks like a press
(sideways, on the conveyor belts), walkable belts, steam that drones can't see through, a loading
bay instead of the walled box, and a real boss fight. See logbook entry 019.

**Test:**
- [ ] The sounds are soft and short; the steam is a quiet whoosh
- [ ] Driving onto a belt carries the robot (faster with it, slower against it); drones fly over belts unaffected
- [ ] On six belts a press slams its jaws together from the sides: green light open, blinking amber before it shuts, red shut
- [ ] A drone chasing you into a shutting press is destroyed (+25); you lose a life in it (not with the shield)
- [ ] A drone on the far side of a steam cloud can't see you
- [ ] The loading bay is an open yard with three charging pads; an empty pad fills its ring and gets a new big battery
- [ ] The Charger aims (flashing, red lane), then charges; when it crashes into a crate, machine or wall it's stunned (stars) and touching it hits it; 3 hits destroy it (+200)
- [ ] Touching the Charger when it isn't stunned costs a life

**Commits:** `feat: softer sound design`, `feat: steam clouds block the drones' line of sight`,
`feat: walkable conveyor belts replace the floor crushers`,
`feat: add sideways hydraulic presses on six conveyor belts`,
`fix: move the first press so its housings keep 90 px from the walls`,
`feat: turn the walled depot into an open loading bay`, `feat: replace the boss with the Charger`

---

## Step 11 — README and requirements

**Goal:** a README that lets another developer install, run and play the game (brief item F).

**Prompt:** *"Step 11: write the full README.md and add requirements.txt."*

The AI generates a first `docs/screenshot.png` from the real game. To use your own, take a
screenshot (Win + Shift + S) and save it over `docs/screenshot.png`.

**Test:**
- [ ] The README explains what the game is, how to install, run and play, and the controls
- [ ] The screenshot shows up in the README on GitHub

**Commit:** `docs: add README and requirements.txt`

---

## Step 12 — Delivery

**Goal:** everything handed in before class on Friday.

1. **Fresh-clone test.** Clone the repo into a different folder, then run
   `pip install -r requirements.txt` and `python game.py`. Everything works.
2. **Requirements check.** Every box in the checklists in [GUIDELINES.md](GUIDELINES.md) (section 2) is ticked.
3. **Keep `main` as a landing page.** `Game` is **not** merged into `main`. `main` holds only a
   README that explains the course and points the professor to the `Game` branch, where `game.py`,
   the docs and the logbook live. The finished game was brought into `Game` by merging
   `feature/difficulty` into it locally (fast-forward) and pushing.
4. **Demo video.** Record 1–2 minutes with **Win + Alt + R** (Xbox Game Bar) or OBS showing:
   the welcome screen, movement and camera, collecting batteries, the score going up, a drone hit,
   a level-up, game over, and play again. Upload the `.mp4` to Aula Global (it is git-ignored).
5. **Sharing.** The professor (`sdie@ing.uc3m.es`) is invited under Settings → Collaborators.
6. **Aula Global.** Register as a solo group and email the professor the repo name if needed.

---

## Change log

| Version | Date | Change |
|---|---|---|
| v1 | 2026-10-14 | Initial work plan: 12 steps over three sessions. |
| v2 | 2026-10-14 | New step 4 (obstacles); later steps renumbered 5–12. Obstacle checks added to the drone, battery, difficulty and minimap tests. Step 0 done. |
| v2.1 | 2026-10-15 | Step 5 tests extended: the temporary Esc key and the placeholder game over screen. |
| v2.2 | 2026-10-15 | Drones chase and search from step 6 (student's request): step 6 tests extended; step 9 no longer adds chasing, only speed (chase capped below the robot) and more drones. |
| v2.3 | 2026-10-15 | Step 7 tests: "+10" popup, HUD layout with empty life slots, arrow hides when a battery is visible. |
| v2.4 | 2026-10-15 | Step 8 test for the best score and the "New best score!" message. |
| v2.5 | 2026-10-15 | Step 9 tests: level banner and the 15-drone limit. |
| v2.6 | 2026-10-15 | Step 10 tests: Esc as a second pause key, pause on focus loss, minimap toggle and frame, hit flash. |
| v2.7 | 2026-10-15 | Step 11: the AI generates the first screenshot; the student can replace it. |
| v2.8 | 2026-10-15 | Steps 1–11 ticked. New step 10b (extras: dash, shield, sound, saved best score) with its tests. |
| v2.9 | 2026-10-15 | New step 10c (play-test changes) with its tests. |
| v2.10 | 2026-10-15 | New step 10d (second play test) with its tests. |
| v2.11 | 2026-10-15 | Step 12: `main` stays a landing page that points to `Game`; no merge of `Game` into `main`. |
