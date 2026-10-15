# Game Plan — *Robo Rescue: Battery Run*

**Version:** v7 (2026-10-15) · **Status:** game complete; v7 (second play test) adds walkable conveyor belts with sideways presses, the loading bay and the Charger boss, and softer sounds

This document describes **what** the game is. **How and when** it gets built, step by step,
is in [WORK_PLAN.md](WORK_PLAN.md).

## 1. Concept

A robot-themed arcade survival game, which suits a Robot Programming course.
You steer a small **purple maintenance robot** around a **large factory floor**. You collect
**batteries** scattered across the map and dodge **security drones** that patrol it, chase the robot when they spot it, and search where they lost it. The map is
bigger than the screen, so the **camera follows the robot**. The floor is not empty: **machines,
crates and pillars** block the way, **conveyor belts** carry you along, so you have to plan a route, and you can hide
behind them. Drones get faster and more numerous as your score goes up. Each drone hit costs a
life, and after three hits it's game over.

**Why this game:**
- It meets all ten feature requirements (2–11) without forcing any of them.
- It's simple enough to finish before 16 October: only shapes, collision checks and a scrolling camera.
- It's original rather than a copy of one of the brief's examples. It combines two of them:
  the "collect" scoring from Snake and the "avoid" gameplay from Frogger.

## 2. World and camera

| Element | Description |
|---|---|
| **Screen** | 1280 × 720 window, fixed size (requirement 11); F11 toggles fullscreen, scaled from the same 1280 × 720 picture. |
| **Map (world)** | 4000 × 3000 (since v6; was 2400 × 1800), about 3 × 4 screens. Dark factory floor with a tile grid, hazard-striped border walls and a few painted floor markings so you can tell where you are. |
| **Obstacles** | Solid factory objects in a fixed layout: **machines** (large grey blocks with blinking panel lights), **crate stacks** (brown squares), **pillars** (small concrete squares) and **press housings**. They block both the robot and the drones. Since v7 **conveyor belts** are floor, not obstacles. Details in [section 8.3](#83-obstacles). |
| **Camera** | Follows the robot **smoothly**: each frame it moves part of the way towards the robot, so it trails slightly behind. It is **clamped to the map edges**, so you never see outside the map. Near a wall, the robot moves off-centre instead. |
| **HUD** | A dark see-through bar at the top of the screen (not the map): score on the left, level in the middle, lives on the right (lost lives stay as empty outlines). When no battery is on screen, a yellow arrow at the screen edge points to the nearest one. |
| **Minimap** | Small overview (200 × 150, the map ÷ 20) in the bottom-right corner: obstacles, belts, vents, the loading bay, batteries, the robot, and a white frame for the part of the map on screen. **Drones (and the boss) only show inside a grey radar frame** 300 px beyond the screen edges, so you can't dodge everything by watching the minimap. M hides or shows it. |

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
| **Player** | Purple robot (rounded square body, eyes, antenna). Can't leave the map or drive through obstacles; it slides along them. |
| **Obstacles** | Solid machines, crates, pillars and press housings. They block movement and block the drones' view, so you can hide behind them. |
| **Batteries** | Yellow items. **8 on the map at once**, placed at random free spots (never inside or touching an obstacle, the loading bay, a belt or a steam vent) away from the robot. New ones appear at least 400 px from the robot and 300 px from the other batteries. Collecting one gives **+10** (a "+10" floats up) and a new one appears somewhere else. |
| **Drones** | Red quad-rotor drones. They start spread over the map, never close to the robot. Each one has three behaviours: **patrol** — fly straight and bounce off walls and obstacles; **chase** — when the robot is within 350 px and no obstacle blocks the view, fly straight at it (a yellow "!" appears); **search** — when the robot gets away (more than 500 px, or hidden behind an obstacle), fly to where it was last seen and look around for 3 s (a white "?"), then patrol again. Chasing drones are slower than the robot, so you can outrun them. Touching one costs a life, and that drone backs off and ignores the robot for 2 s. |
| **Lives** | 3. After a hit the robot blinks and is invincible for 1.5 s, so one collision can't take several lives. |
| **Survival bonus** | **+1** point per second survived. |
| **Dash** | Space: a burst at 2.6 × the robot's speed for 0.18 s, then 2.5 s to recharge (a bar in the HUD). It goes where the keys point, or where the robot last moved. |
| **Shield** | A cyan power-up; at most one on the map, appearing 12 s after the last one was used up. Picking it up gives **6 s** of shield (a bubble that blinks when it's about to end, and "Shield N" in the HUD): drones can't hurt the robot, drones that see it **flee**, and any drone it touches is **destroyed for +25** (sparks, screen shake). A destroyed drone is replaced 4 s later, far from the robot. |
| **Shield streak** | Each drone destroyed during a shield adds 3 s to it (up to 12 s left) and is worth 25 × the streak count (25, 50, 75…). Destroyed drones come back after 12 s. |
| **Conveyor belts** | 9 belts (100 px wide, 360 px long) in the floor. A belt carries the robot along at 150 px/s: walking with it gives about 410 px/s, against it about 110 px/s. Drones fly over them unaffected. Chevrons sliding along show the direction. |
| **Presses** | On 6 belts: two jaws in solid housings on both sides slam together across the middle of the belt (sideways). Cycle: 2.2 s open (green light), 0.8 s warning (blinking amber, jaws twitch), 0.1 s slam, 0.4 s shut (red), 0.6 s opening; each press shifted in time. Shut, it destroys drones (+25 if the drone was chasing the robot), takes one health from the boss, and costs the robot a life unless shielded. |
| **Steam vents** | 8 floor grates; every 9 s a vent puffs a 125 px steam cloud for 5 s. **Drones (and the boss) can't see through a cloud**, so the robot is hidden inside it and also behind it. |
| **Loading bay** | An open yard in the bottom-right corner (lighter concrete, dashed yellow boundary, painted parking bays) with 3 charging pads: an empty pad shows a ring filling up and gets a big green battery (+30) 8 s after it was emptied. Crates, a machine and a pillar around the edge. |
| **The Charger (boss)** | An orange drone, about twice the size, that hovers around the bay. When it sees the robot nearby it **aims** for 1 s (flashing, a red lane shows where it will go, locked for the last 0.35 s), then **charges** along the lane at 720 px/s for up to 1100 px. If it crashes into an obstacle or a wall it is **stunned** for 2.2 s (stars): touching it then is a hit. Otherwise touching it costs a life (the shield protects but doesn't hurt it). A press also counts as a hit. 3 hits: +200, back after 45 s. |
| **Levels** | Every 50 points (level = 1 + score ÷ 50): all drones speed up by 10 % and a new drone joins (10 at the start, up to 24), and "Level N" flashes on screen. Drone speeds never go above 95 % of the robot's speed (247 px/s): the chase speed reaches it at level 5, the patrol speed at level 8, so escaping stays possible. |

## 5. Controls

| Key | Action |
|---|---|
| Arrow keys / WASD | Move |
| Any key | Start (welcome screen) |
| Space | Dash |
| P / Esc | Pause / resume (the game also pauses when its window loses focus) |
| M | Minimap on / off |
| N | Sound on / off |
| F11 | Fullscreen on / off |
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

- **WELCOME:** title, the saved best score, short instructions and controls, blinking "Press any key to start".
- **PLAYING:** scrolling map with the HUD.
- **PAUSED:** the game is frozen with a "PAUSED" overlay over the dimmed map and HUD; P or Esc resumes.
- **GAME_OVER:** final score, best score (saved in `best_score.txt`; a yellow "New best score!" when you beat it), level, time survived, batteries collected and drones smashed, and the "R or Enter — play again / Esc or Q — exit" options.

## 7. Requirements mapping

| # | Requirement | How *Battery Run* meets it |
|---|---|---|
| 2 | Welcome screen | WELCOME state waits for any key |
| 3 | Player control | Arrow keys / WASD in 8 directions, Space to dash |
| 4 | Obstacles / enemies | Solid obstacles to steer around; drones move on their own — patrol, chase the robot when they see it, search where they lost it |
| 5 | Collisions | Drone hit costs a life; 0 lives ends the game |
| 6 | Score system | +10 per battery, +25 per drone destroyed with the shield, +1 per second survived |
| 7 | Current score | HUD shows score, lives and level |
| 8 | End game screen | Final score, best score and level + play again (R / Enter) or exit (Esc / Q) |
| 9 | Increasing difficulty | Faster and more drones per level; `pygame.time.Clock` at 60 FPS |
| 10 | Player visible in purple | `PURPLE = (128, 0, 200)` robot body |
| 11 | Screen size | `SCREEN_WIDTH, SCREEN_HEIGHT = 1280, 720`, used everywhere (fullscreen scales it) |

## 8. Code plan (`game.py`)

The whole game is one file (assignment requirement), split into clearly marked sections.

### 8.1 File layout, top to bottom

```
1. Imports            pygame, math, random, sys
2. Constants          screen, world, FPS, colours, sizes, speeds, scoring, level rules
3. Map                build_floor() — floor, grid, markings and walls drawn once onto one big surface (step 3);
                      OBSTACLES — the hand-designed list of (x, y, width, height, kind) (step 4)
4. Helpers            clamp(), random_direction(), move_and_collide(), random_free_position()
5. class Camera       smooth follow, clamped to the world; world → screen conversion
6. class Obstacle     a solid rectangle of a given kind; draws itself
7. class Player       the purple robot: movement, facing, obstacle collision, lives, blink
8. class Drone        red enemy: patrol / chase / search behaviours, obstacle collision
9. class Battery      yellow pickup
10. class Game        state machine, spawning, collisions, score, levels, HUD, screens
11. main()            pygame.init(), Game().run(), pygame.quit()
```

**Conventions used everywhere**
- Every position is in **world coordinates** (pixels on the 4000 × 3000 map). Only the camera
  converts to screen coordinates, and only when drawing.
- Positions and velocities are `pygame.math.Vector2`; collision boxes are `pygame.Rect`.
- Speeds are in **pixels per second** and multiplied by `dt` (seconds since the last frame,
  `clock.tick(FPS) / 1000`), so the game runs at the same speed on any computer.
- All tunable numbers are constants at the top — no "magic numbers" inside the classes.

### 8.2 Constants

| Group | Constants (starting values, tuned while testing) |
|---|---|
| Screen | `SCREEN_WIDTH, SCREEN_HEIGHT = 1280, 720` (window opened with `pygame.SCALED`, so F11 fullscreen keeps it) · `FPS = 60` · `MAX_DT = 0.05` (longest time step in seconds: after a freeze, such as dragging the window, one huge step must not carry the robot through walls) · `TITLE` |
| World | `WORLD_WIDTH, WORLD_HEIGHT = 4000, 3000` · `WALL_THICKNESS = 40` · `TILE_SIZE = 80` · `STRIPE_WIDTH = 20` · `MARKING_WIDTH = 6` |
| Colours | `PURPLE = (128, 0, 200)` (player) · `PURPLE_LIGHT` (robot trim) · `FLOOR`, `GRID`, `WALL`, `MARKING`, `HAZARD_YELLOW` · `MACHINE_GREY`, `MACHINE_DARK`, `CRATE_BROWN`, `CRATE_DARK`, `CONVEYOR_DARK`, `CONVEYOR_STRIPE`, `PILLAR_GREY` · `LIGHT_GREEN`, `LIGHT_RED`, `LIGHT_OFF` (machine lights) · `DRONE_RED` · `BATTERY_YELLOW` · `WHITE`, `BLACK` |
| Player | `PLAYER_SIZE = 40` · `PLAYER_SPEED = 260` · `PLAYER_TURN_SPEED = 14` (radians per second) · `PLAYER_LIVES = 3` · `INVINCIBLE_TIME = 1.5` |
| Camera | `CAMERA_SMOOTHING = 8` (higher = follows more tightly) |
| Screens | `STATE_WELCOME`, `STATE_PLAYING`, `STATE_PAUSED`, `STATE_GAME_OVER` · `TITLE_FONT_SIZE = 110`, `HEADING_FONT_SIZE = 64`, `TEXT_FONT_SIZE = 34` · `OVERLAY_ALPHA = 170` (how dark the map is behind the text) · `PROMPT_BLINK_PERIOD = 500` (ms) · colour `TEXT_GREY` |
| Obstacles | `CRATE_SIZE = 80` · `BLINK_PERIOD = 600` (ms) · `CONVEYOR_SPEED = 40` (px/s) · `CONVEYOR_STRIPE_WIDTH = 14` · `CONVEYOR_STRIPE_GAP = 26` |
| Drones | `DRONE_RADIUS = 16` · `DRONE_SPEED = 150` (patrol, search) · `DRONE_CHASE_SPEED = 185` (robot: 260) · `DRONE_START_COUNT = 10` · `CHASE_RANGE = 350` (notice) · `LOSE_RANGE = 500` · `SEARCH_TIME = 3.0` · `NOTICE_COOLDOWN = 2.0` · `SCAN_TURN_SPEED = 3.0` · `ROTOR_SPIN_SPEED = 25` · states `DRONE_PATROL`, `DRONE_CHASE`, `DRONE_SEARCH` · colours `DRONE_DARK`, `ROTOR_GREY` · `INVINCIBLE_BLINK = 100` (ms) |
| Spawning | `SPAWN_SAFE_DISTANCE = 400` (drones/batteries never appear this close to the robot) · `SPAWN_MARGIN = 20` (gap kept from obstacles) |
| Batteries, score | `BATTERY_COUNT = 8` · `BATTERY_SIZE = 32` · `BATTERY_SPACING = 300` · `BATTERY_PULSE_SPEED = 4` · `BATTERY_POINTS = 10` · `SURVIVAL_POINTS_PER_SECOND = 1` · `POPUP_TIME = 1.0` · `POPUP_RISE = 40` · colour `BATTERY_DARK` |
| HUD | `HUD_HEIGHT = 44` · `HUD_ALPHA = 150` · `ARROW_MARGIN = 34` · `ARROW_SIZE = 14` |
| Minimap, hit flash | `MINIMAP_SCALE = 1 / 16` · `MINIMAP_MARGIN = 10` · `MINIMAP_ALPHA = 230` · `HIT_FLASH_TIME = 0.3` · `HIT_FLASH_ALPHA = 110` |
| v6 map features | `RADAR_RANGE = 300` · `SHIELD_KILL_BONUS = 3.0`, `SHIELD_MAX_TIME = 12.0`, `DRONE_RESPAWN_TIME = 12.0` · `DEPOT_AREA`, `CHARGING_PADS`, `BIG_BATTERY_POINTS = 30`, `BIG_BATTERY_INTERVAL = 8.0` · `BOSS_HEALTH = 3`, `BOSS_AIM_TIME = 1.0`, `BOSS_LOCK_TIME = 0.35`, `BOSS_CHARGE_SPEED = 720`, `BOSS_STUN_TIME = 2.2`, `BOSS_LEASH`, `BOSS_POINTS = 200`, `BOSS_RESPAWN_TIME = 45.0` · `CONVEYORS`, `BELT_SPEED = 150`, `PRESS_BELTS`, `PRESS_OPEN/WARN/CLOSE/SHUT/OPENING_TIME` · `STEAM_VENTS`, `STEAM_RADIUS = 125`, `VENT_IDLE_TIME = 4.0`, `VENT_STEAM_TIME = 5.0` · `NO_SPAWN_ZONES` |
| Levels | `POINTS_PER_LEVEL = 50` · `LEVEL_SPEED_FACTOR = 1.10` · `DRONE_MAX_SPEED = 0.95 * PLAYER_SPEED` · `DRONE_MAX_COUNT = 24` · `LEVEL_BANNER_TIME = 1.5` |

### 8.3 Obstacles

**Layout: fixed and hand-designed, not random.** A fixed layout is always fair (no trapped areas,
no batteries sealed off), gives you landmarks to find your way around the big map, and is easy
to test. It is a list of tuples at the top of the file, so it's easy to edit.

| Kind | Size | Look |
|---|---|---|
| `machine` | 160–240 px blocks | grey box, darker border, small blinking panel lights |
| `crate` | 80 × 80 (stacks of 1–3) | brown square with a cross of planks |
| `housing` (v7) | 80 × 50 | dark steel block beside a belt, holding a press jaw |
| `pillar` | 60 × 60 | concrete square with a hazard-stripe base |

**Design rules for the layout**
- **24 obstacles** (7 machines, 7 crate stacks, 6 pillars, 4 conveyors) covering 11.4 % of the map, spread over all 9 screens.
- A **clear spawn zone** of about 300 px around the map centre, where the robot starts.
- Gaps between obstacles (and between obstacles and walls) are **at least 120 px**. The robot is
  40 px and a drone 32 px, so there are no dead ends where you get stuck or trapped by a drone.

The real layout is the `OBSTACLES` list in `game.py` (checked by a script for the three rules above, and that the whole floor is reachable). Original rough sketch (not to scale, not the final layout):

```
+----------------------------------------------------------+
|                                                          |
|  [MACHINE]           ==========          [##]     o      |
|  [MACHINE]                               [##]            |
|               o            [##]                          |
|      ==========                         [MACHINE]        |
|                        . . . . . .      [MACHINE]        |
|  [##]       o          .  spawn  .               o       |
|  [##]                  .  zone   .    ==========         |
|                        . . . . . .                       |
|     [MACHINE]      o                     [##]            |
|     [MACHINE]               ==========                   |
|                [##]                         [MACHINE]    |
|  o                                o         [MACHINE]    |
+----------------------------------------------------------+
  [MACHINE] machine   [##] crate stack   ==== conveyor   o pillar
```

**How collisions with obstacles work**
- **Robot — "move one axis, then fix it".** Move along x, and if the hitbox now overlaps an
  obstacle, push it back to the obstacle's edge. Then do the same along y. Because the two axes
  are handled separately, the robot **slides along** a wall when moving diagonally into it instead
  of getting stuck. The robot's hitbox is a 40 × 40 `Rect`; turning to face a direction is only
  visual and never changes the hitbox.
- **Drones — same idea, but they bounce.** If moving along x makes a drone overlap an obstacle, it
  is pushed out and its x velocity is reversed; the same for y. Collision uses the square around
  the circle, which is accurate enough at this size.
- **Chasing and searching drones** fly straight at their target and slide along obstacles. They only
  notice the robot when the straight line to it doesn't cross an obstacle (`Rect.clipline`), so
  **hiding behind a machine is a real tactic**. No path-finding is needed.
- **Robot and drones share one helper, `move_and_collide()`**, which moves x then y, stops at the
  map edge and at obstacles, and reports which axis was blocked (patrolling drones reverse that axis).
- **Spawning — `random_free_position()`.** Pick a random point, and throw it away if its rectangle
  (grown by `SPAWN_MARGIN`) touches an obstacle or it is closer than `SPAWN_SAFE_DISTANCE` to the
  robot. Try again, up to 100 times. Used for both batteries and drones.
- **Cost:** about 55 obstacles × up to 25 moving objects is a few thousand rectangle checks per
  frame, so performance isn't a problem. `Rect.collidelistall()` does the checks; only obstacles
  inside the camera view are drawn.

### 8.4 Classes

| Class | Data | Methods |
|---|---|---|
| `Camera` | `offset` (top-left corner of the view on the map) | `snap(target)` jumps to the target · `update(target, dt)` moves part of the way towards the target, frame-rate independent (the target position is clamped to the world) · `view` (the visible part of the map as a `Rect`) · `to_screen(rect or point)` · `can_see(rect)` |
| `Obstacle` | `rect`, `kind` | `draw(surface, camera)` calls one of `draw_machine()` (blinking panel lights), `draw_crates()` (one 80 px crate per cell of the stack), `draw_conveyor()` (stripes slide along the belt) or `draw_pillar()` (hazard-striped edge) |
| `Player` | `pos`, `rect`, `facing` (angle), `lives`, `invincible_timer` | `update(dt, keys, bounds, obstacles)` reads the keys, normalises the direction (so diagonals aren't faster), turns `facing`, and calls `move(step, bounds, obstacles)`, which moves x and then y separately and stops at the edge of any obstacle · `hit()` loses a life unless invincible, returns `True` if it did · `draw(surface, camera)` square body, eyes and antenna placed with `cos`/`sin` of `facing`, blinks while invincible |
| `Drone` | `pos`, `direction` (length 1, for patrolling), `patrol_speed`, `chase_speed`, `rect`, `state`, `facing`, `last_seen`, `search_timer`, `cooldown` | `set_level(level)` sets both speeds · `update(dt, bounds, obstacles, player)` first decides (notice → chase; lost → search; search over → patrol), then moves · `can_see(target, obstacles)` range + line of sight · `fly_towards()` · `start_patrol()` · `back_off()` after a hit · `touches(rect)` circle-vs-rectangle test · `draw(surface, camera)` |
| `Battery` | `pos`, `rect` | `draw(surface, camera)` — yellow cell with a terminal and a lightning bolt, inside a pulsing ring |
| `Game` | `screen`, `clock`, `fonts`, `state`, `camera`, `player`, `obstacles`, `drones`, `batteries`, `score`, `best_score` (kept between rounds), `new_best`, `level`, `level_banner_timer`, `hit_flash_timer`, `survival_timer`, `popups`, `minimap`, `show_minimap` | `run()` the main loop · `reset()` new round · `handle_event(event)` · `update(dt)` · `draw()` · `spawn_drone()`, `spawn_battery()` · `check_collisions()` · `end_round()` · `collect_batteries()` · `update_level()` · `draw_world()`, `draw_hud()`, `draw_battery_arrow()`, `draw_level_banner()`, `draw_hit_flash()`, `draw_minimap()`, `draw_welcome()`, `draw_pause()`, `draw_game_over()` |

### 8.5 One frame of the game loop

```
dt = min(clock.tick(FPS) / 1000, MAX_DT)       # seconds since last frame; caps at 60 FPS, and a long freeze counts as 0.05 s

for event in pygame.event.get():               # INPUT
    QUIT → stop · key presses depend on the state (start, pause, replay, exit)

if state == PLAYING:                           # UPDATE (only while playing)
    player.update(dt, keys, obstacles)
    each drone.update(dt, bounds, obstacles, player)
    camera.update(player.pos, dt)
    player vs drones     → player.hit(); lives == 0 → GAME_OVER
    player vs batteries  → +10, respawn that battery elsewhere
    survival timer       → +1 point per second
    update_level()       → faster drones, one more drone

screen.fill(...)                               # DRAW
world layer  (shifted by the camera): copy the camera's view of the pre-drawn floor, then obstacles, batteries, drones, robot
screen layer (not shifted):           HUD, battery arrow, welcome / pause / game-over overlays
pygame.display.flip()
```

### 8.6 Which step builds what

| Step ([WORK_PLAN](WORK_PLAN.md)) | Code added |
|---|---|
| 1 | Imports, constants, `Game` with `run()` and an empty loop, `main()` |
| 2 | `Player` (movement, facing, purple drawing), kept inside the window for now |
| 3 | `Camera`, `build_floor()` (grid, painted markings, hazard-striped border walls); the robot is kept inside the map |
| 4 | `OBSTACLES` layout, `Obstacle` class (drawn on top of the floor, only when in view), robot–obstacle collision with sliding, `MAX_DT` cap |
| 5 | Game states, `draw_welcome()`, a placeholder `draw_game_over()` and `reset()` (so the state machine can be tested end to end), fonts and the dimming overlay |
| 6 | `Drone` with patrol / chase / search, `move_and_collide()` (shared with the robot), `random_free_position()`, `hit()`, lives and the invincibility blink, a minimal lives display; the temporary Esc key is removed |
| 7 | `Battery`, `spawn_battery()`, `collect_batteries()`, score, survival points, "+10" popups, `draw_hud()` (replaces step 6's minimal lives display), `draw_battery_arrow()`; `level` is shown but stays 1 until step 9 |
| 8 | `end_round()` (best score and "new best"), the full `draw_game_over()` (score, best score, level, options); the score is frozen on the frame the last life is lost |
| 9 | `update_level()`: every drone gets `set_level()` (10 % faster per level, capped at `DRONE_MAX_SPEED`), one more drone per level up to 15, `draw_level_banner()`; drones store a unit `direction` instead of a `velocity`, so a speed change applies at once |
| 10 | `STATE_PAUSED` (P / Esc, and when the window loses focus), `build_minimap()` + `draw_minimap()` (M toggles), red hit flash, controls line on the welcome screen |
| 10b | `Player.dash()` and the HUD dash meter; `ShieldPickup`, `update_shield()`, `destroy_drone()`, the drone `DRONE_FLEE` state, sparks and screen shake; `Sounds` with `synthesize()` (sound effects generated at start-up, N mutes); `load_best_score()` / `save_best_score()` and round statistics |

All drawing uses pygame shapes and the default font, so there are no asset files.

## 9. Stretch goals (only if time allows)

- Tank-control mode as an alternative control scheme.
- ~~Sound effects with `pygame.mixer` (generated tones, no files).~~ Done in v5.
- ~~High score saved to a file between sessions.~~ Done in v5.
- ~~Shield power-up: a few seconds of invincibility.~~ Done in v5, and it also lets the robot destroy drones.

## Change log

| Version | Date | Change |
|---|---|---|
| v1 | 2026-10-14 | Initial proposal. |
| v2 | 2026-10-14 | Big map (2400 × 1800) with a smooth-follow camera, 8-direction movement with facing, 5 batteries at once, battery-direction arrow, optional minimap. Build steps moved to WORK_PLAN.md. |
| v3 | 2026-10-14 | Solid obstacles moved from stretch goals into the core game (fixed layout of machines, crates, conveyors, pillars). Section 8 expanded into a full code plan. |
| v3.1 | 2026-10-15 | Step 2 details: `PURPLE_LIGHT` and `PLAYER_TURN_SPEED` constants; `Player.update` takes the movement `bounds` (the window now, the map from step 3). |
| v3.2 | 2026-10-15 | Step 3 details: the static map is pre-drawn once onto one surface (`build_floor()`) and the camera view is copied each frame; new constants `STRIPE_WIDTH`, `MARKING_WIDTH`, `MARKING`; `Camera` gets `snap()` and `view`. |
| v3.3 | 2026-10-15 | Step 4 details: final layout of 24 obstacles (11.4 % of the map) kept in `OBSTACLES`; `Obstacle` has one draw method per kind (blinking lights, sliding conveyor stripes); `Player.move()` does the sliding collision; new `MAX_DT` cap on the time step; new colour and obstacle constants. |
| v3.4 | 2026-10-15 | Step 5 details: states are the strings `STATE_WELCOME` / `STATE_PLAYING` / `STATE_GAME_OVER` checked in `handle_event`, `update` and `draw`; `Game.reset()` and a minimal game over screen arrive here (not in step 8) so the states can be tested; temporary Esc key ends a round until lives exist; the welcome screen draws the dimmed map with the robot on top. |
| v4 | 2026-10-15 | **Drones notice, chase and search from the start** (student's request), instead of only some drones chasing from level 4: patrol / chase / search behaviours with line of sight, chase slower than the robot, a 2 s cooldown after a hit. Levels now only add speed (chase capped at 95 % of the robot's) and drones. Shared `move_and_collide()` helper. Temporary Esc key removed. |
| v4.1 | 2026-10-15 | Step 7 details: batteries spaced 300 px apart, "+10" popups, HUD bar layout (score left, level centre, lives right with empty slots), arrow only when no battery is on screen; new battery and HUD constants. |
| v4.2 | 2026-10-15 | Step 8 details: `end_round()` updates the session best score and the "New best score!" flag (not shown on the first round); the score stops changing on the frame the last life is lost. |
| v4.3 | 2026-10-15 | Step 9 details: both drone speeds capped at 95 % of the robot's (not only the chase speed), at most 15 drones, a "Level N" banner; `Drone` keeps a unit `direction` and per-level `patrol_speed` / `chase_speed`. |
| v4.4 | 2026-10-15 | Step 10 details: pause with P or Esc (Esc used to do nothing during play) and automatic pause when the window loses focus; minimap with M to hide it; red flash on a hit. |
| v5 | 2026-10-15 | Extras (student's request to finish the game and make it as good as possible): dash on Space, shield power-up that makes drones flee and lets the robot destroy them (+25), generated sound effects with N to mute, sparks and screen shake, best score saved to `best_score.txt`, round statistics on the game over screen. |
| v6 | 2026-10-15 | After the student's play test: 1280 × 720 window with F11 fullscreen; minimap radar (drones only near the robot); shield streaks (+3 s and growing points per kill) and 12 s drone respawn; 4000 × 3000 map with a new fixed layout (53 obstacles); battery depot with big batteries guarded by a boss drone; crusher presses; steam vents. |
| v7 | 2026-10-15 | Second play test: conveyors became walkable belts that carry the robot; floor crushers replaced by sideways presses on six belts; steam clouds block the drones' view; the walled depot became an open loading bay with charging pads; the boss became the Charger (aim, charge, crash, stunned, hit); softer sound design. |
