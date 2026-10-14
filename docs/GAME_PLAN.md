# Game Plan — *Robo Rescue: Battery Run*

**Version:** v1 (2026-10-14) · **Status:** proposed — waiting for the student's approval

## 1. Concept

A robot-themed arcade survival game, which suits a Robot Programming course.
You steer a small **purple maintenance robot** around a factory floor, collecting **batteries**
while dodging **security drones** that bounce around the arena. Drones get faster and more numerous
as your score goes up. Each drone hit costs a life, and after three hits it's game over.

**Why this game:**
- It meets all ten feature requirements (2–11) without forcing any of them.
- It's simple enough to finish before 16 October: no maps, tiles or physics, just rectangles,
  circles and collision checks.
- It's original rather than a copy of one of the brief's examples. It combines two of them:
  the "collect" scoring from Snake and the "avoid" gameplay from Frogger.
- It's easy to extend with stretch goals if there's time left.

## 2. Gameplay

| Element | Description |
|---|---|
| **Arena** | 800 × 600 window, dark factory floor with a faint grid and a HUD bar at the top. |
| **Player** | Purple rounded square with two "eyes" (the robot). Moves in 8 directions, stays inside the arena. |
| **Batteries** | Yellow items. One appears at a random free spot; collecting it gives **+10** and spawns a new one. |
| **Drones** | Red circles that move in straight lines and bounce off the walls. Touching one costs a life. |
| **Lives** | 3. After a hit the robot blinks and is invincible for 1.5 s, so one collision can't take several lives. |
| **Survival bonus** | **+1** point per second survived. |
| **Levels** | Every 50 points the level goes up: drones speed up by 10% and a new drone is added. From level 4, one drone *chases* the player slowly. |

## 3. Controls

| Key | Action |
|---|---|
| Arrow keys / WASD | Move |
| Any key | Start (welcome screen) |
| P | Pause / resume |
| R / Enter | Play again (end screen) |
| Esc / Q | Exit (end screen) |

## 4. Screens (game states)

```
WELCOME ──any key──▶ PLAYING ──lives = 0──▶ GAME_OVER ──R──▶ PLAYING
                       │  ▲                     │
                       P  P                     Esc / Q ──▶ exit
                       ▼  │
                      PAUSED
```

- **WELCOME:** title, short instructions, blinking "Press any key to start".
- **PLAYING:** arena with a HUD showing score, lives and level.
- **PAUSED:** the game is frozen with a "Paused" overlay.
- **GAME_OVER:** final score, best score of this session, level reached, and the "R — play again / Esc — exit" options.

## 5. Requirements mapping

| # | Requirement | How *Battery Run* meets it |
|---|---|---|
| 2 | Welcome screen | WELCOME state waits for any key |
| 3 | Player control | Arrow keys / WASD in 8 directions |
| 4 | Obstacles / enemies | Drones move on their own and bounce; one chases the player from level 4 |
| 5 | Collisions | Drone hit costs a life; 0 lives ends the game |
| 6 | Score system | +10 per battery, +1 per second survived |
| 7 | Current score | HUD shows score, lives and level |
| 8 | End game screen | Final score + play again (R) or exit (Esc) |
| 9 | Increasing difficulty | Faster and more drones per level, a chaser drone; `pygame.time.Clock` at 60 FPS |
| 10 | Player visible in purple | `PURPLE = (128, 0, 200)` robot body |
| 11 | Screen size | `SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600`, used everywhere |

## 6. Code structure (`game.py`)

```
constants        SCREEN_WIDTH/HEIGHT, FPS, colours, speeds, scoring values
class Player     position, movement, clamp to arena, invincibility timer, draw
class Drone      position, velocity, wall bounce, optional chase mode, draw
class Battery    random position, draw
class Game       state machine, spawning, collisions, scoring, levels, HUD and screens
main()           pygame init, create Game, run loop
```

Movement uses delta time (`clock.tick(FPS) / 1000`), so speed doesn't depend on the frame rate.
All drawing uses pygame shapes and the default font, so there are no asset files.

## 7. Build steps

Each step is one prompt, one test and one commit. The game runs after every step.

| Step | Content | Requirements | Suggested branch |
|---|---|---|---|
| 1 | Window, constants, game loop, clock, quit on close | 11, 9 (clock) | `Game` |
| 2 | Purple player with keyboard movement and screen bounds | 3, 10 | `Game` |
| 3 | State machine: welcome screen → playing → game-over placeholder | 2 | `Game` |
| 4 | Drones that move and bounce + collision and lives | 4, 5 | `feature/drones` → PR into `Game` |
| 5 | Batteries, scoring and HUD | 6, 7 | `Game` |
| 6 | End screen with final score, play again and exit | 8 | `Game` |
| 7 | Levels: faster and more drones, chaser drone | 9 | `feature/difficulty` → PR into `Game` |
| 8 | Polish: pause, blink on hit, session high score, visual touches | — | `Game` |
| 9 | `requirements.txt` + full `README.md` (overview, install, run, play, screenshot) | F | `Game` |
| 10 | Merge `Game` → `main`, record and upload the demo video | G | — |

## 8. Stretch goals (only if time allows)

- Sound effects with `pygame.mixer` (generated tones, no files).
- High score saved to a file between sessions.
- Power-up: a shield battery that gives a few seconds of invincibility.
- Simple particle burst when a battery is collected.

## 9. Testing checklist (before delivery)

- [ ] Fresh clone → `pip install -r requirements.txt` → `python game.py` works
- [ ] Every row in the requirements table is visible in the demo video
- [ ] Play again resets score, lives, level and drones
- [ ] Exit from the end screen closes cleanly (no error in the terminal)
- [ ] The player can't leave the screen; batteries never spawn on top of the player

## Change log

| Version | Date | Change |
|---|---|---|
| v1 | 2026-10-14 | Initial proposal. |
