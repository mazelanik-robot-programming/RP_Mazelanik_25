# Game Plan — *Robo Rescue: Battery Run*

**Version:** v2 (2026-10-14) · **Status:** concept agreed; movement scheme to be confirmed

This document describes **what** the game is. **How and when** it gets built, step by step,
is in [WORK_PLAN.md](WORK_PLAN.md).

## 1. Concept

A robot-themed arcade survival game, which suits a Robot Programming course.
You steer a small **purple maintenance robot** around a **large factory floor**. You collect
**batteries** scattered across the map and dodge **security drones** that patrol it. The map is
bigger than the screen, so the **camera follows the robot**. Drones get faster and more numerous as
your score goes up. Each drone hit costs a life, and after three hits it's game over.

**Why this game:**
- It meets all ten feature requirements (2–11) without forcing any of them.
- It's simple enough to finish before 16 October: only shapes, collision checks and a scrolling camera.
- It's original rather than a copy of one of the brief's examples. It combines two of them:
  the "collect" scoring from Snake and the "avoid" gameplay from Frogger.

## 2. World and camera

| Element | Description |
|---|---|
| **Screen** | 800 × 600 window, fixed size (requirement 11). |
| **Map (world)** | 2400 × 1800, which is 3 × 3 screens. Dark factory floor with a tile grid, hazard-striped border walls and a few painted floor markings so you can tell where you are. |
| **Camera** | Follows the robot **smoothly**: each frame it moves part of the way towards the robot, so it trails slightly behind. It is **clamped to the map edges**, so you never see outside the map. Near a wall, the robot moves off-centre instead. |
| **HUD** | Fixed to the screen, not the map: score, lives, level, and an arrow at the screen edge pointing to the nearest battery. |
| **Minimap** *(optional)* | Small overview in a corner showing the robot, batteries and drones. |

**How the camera works:** every object has a position on the map (world coordinates). The camera
is a rectangle on the map the size of the screen. Each object is drawn at
`world position − camera position`, and the HUD is drawn without that offset.

## 3. Player movement

**Proposed: 8-direction movement with facing.**
Arrow keys or WASD move the robot up, down, left, right and diagonally, at the same speed in
every direction. The robot's body **turns to face the direction it's moving** (its "eyes" and
antenna show which way), so it has a visible direction while the controls stay simple and
dodging stays fair.

**Alternative: tank controls ("differential drive").**
Left and right rotate the robot, while up and down drive it forward and backward. This is how
real wheeled robots move (and how ROS turtlesim works), but it is harder to dodge with. It could be
added later as an optional second control mode.

## 4. Gameplay

| Element | Description |
|---|---|
| **Player** | Purple robot (rounded square body, eyes, antenna). Can't leave the map. |
| **Batteries** | Yellow items. **5 on the map at once**, placed at random free spots away from the robot. Collecting one gives **+10** and a new one appears somewhere else. |
| **Drones** | Red circles that move in straight lines and bounce off the map walls. They start spread over the map, never close to the robot. Touching one costs a life. |
| **Lives** | 3. After a hit the robot blinks and is invincible for 1.5 s, so one collision can't take several lives. |
| **Survival bonus** | **+1** point per second survived. |
| **Levels** | Every 50 points: drones speed up by 10% and a new drone joins. From level 4, some drones **chase** the robot when it's nearby. |

## 5. Controls

| Key | Action |
|---|---|
| Arrow keys / WASD | Move |
| Any key | Start (welcome screen) |
| P | Pause / resume |
| R / Enter | Play again (end screen) |
| Esc / Q | Exit (end screen) |

## 6. Screens (game states)

```
WELCOME ──any key──▶ PLAYING ──lives = 0──▶ GAME_OVER ──R──▶ PLAYING
                       │  ▲                     │
                       P  P                     Esc / Q ──▶ exit
                       ▼  │
                      PAUSED
```

- **WELCOME:** title, short instructions, blinking "Press any key to start".
- **PLAYING:** scrolling map with the HUD.
- **PAUSED:** the game is frozen with a "Paused" overlay.
- **GAME_OVER:** final score, best score of this session, level reached, and the "R — play again / Esc — exit" options.

## 7. Requirements mapping

| # | Requirement | How *Battery Run* meets it |
|---|---|---|
| 2 | Welcome screen | WELCOME state waits for any key |
| 3 | Player control | Arrow keys / WASD in 8 directions |
| 4 | Obstacles / enemies | Drones move on their own and bounce; some chase the player from level 4 |
| 5 | Collisions | Drone hit costs a life; 0 lives ends the game |
| 6 | Score system | +10 per battery, +1 per second survived |
| 7 | Current score | HUD shows score, lives and level |
| 8 | End game screen | Final score + play again (R) or exit (Esc) |
| 9 | Increasing difficulty | Faster and more drones per level, chasing drones; `pygame.time.Clock` at 60 FPS |
| 10 | Player visible in purple | `PURPLE = (128, 0, 200)` robot body |
| 11 | Screen size | `SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600`, used everywhere |

## 8. Code structure (`game.py`)

```
constants        screen and world size, FPS, colours, speeds, scoring values
class Camera     follows a target smoothly, clamped to the world; world → screen conversion
class Player     position, 8-direction movement, facing angle, invincibility timer, draw
class Drone      position, velocity, wall bounce, optional chase mode, draw
class Battery    random position, draw
class Game       state machine, spawning, collisions, scoring, levels, HUD and screens
main()           pygame init, create Game, run loop
```

Movement uses delta time (`clock.tick(FPS) / 1000`), so speed doesn't depend on the frame rate.
All drawing uses pygame shapes and the default font, so there are no asset files.

## 9. Stretch goals (only if time allows)

- Solid obstacles on the map (factory machines, crates) that block the robot and drones.
- Tank-control mode as an alternative control scheme.
- Sound effects with `pygame.mixer` (generated tones, no files).
- High score saved to a file between sessions.
- Shield power-up: a few seconds of invincibility.

## Change log

| Version | Date | Change |
|---|---|---|
| v1 | 2026-10-14 | Initial proposal. |
| v2 | 2026-10-14 | Big map (2400 × 1800) with a smooth-follow camera, 8-direction movement with facing, 5 batteries at once, battery-direction arrow, optional minimap. Build steps moved to WORK_PLAN.md. |
