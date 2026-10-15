# Robo Rescue: Battery Run

A robot-themed arcade survival game made with Python and [pygame](https://www.pygame.org/).
First assessment of the Robot Programming course, Universidad Carlos III de Madrid — built with
the help of AI agents (the whole process is in the [logbook](docs/LOGBOOK.md)).

![Robo Rescue: Battery Run — the purple robot being chased by a drone](docs/screenshot.png)

## The game

You are a small **purple maintenance robot** on a large factory floor. Collect the yellow
**batteries** scattered across the map for points, and avoid the red **security drones**:

- The map is 3 × 3 screens big and the camera follows the robot.
- **Machines, crates, conveyor belts and pillars** block the way, for you and for the drones.
- Drones **patrol** the factory. When one notices you (a yellow **!**) it chases you, but it is
  always a bit slower than you, so you can outrun it. If you hide behind an obstacle it flies
  to where it last saw you and looks around (a white **?**) before it goes back to patrolling.
- Each drone hit costs one of your **3 lives** (you blink and are safe for a moment). With no
  lives left, the game is over.
- Every **50 points** the level goes up: the drones get faster and a new one joins.

**Scoring:** +10 for every battery, +1 for every second you survive.

## Install

You need Python 3 (developed and tested with Python 3.14 and pygame 2.5–2.6).

```bash
git clone <repository-url>
cd RP_Mazelanik_25
git switch Game
pip install -r requirements.txt
```

(`game.py` lives on the `Game` branch. A virtual environment is optional but recommended:
`python -m venv .venv`, then activate it before `pip install`.)

## Run

```bash
python game.py
```

The window is 800 × 600 and runs at 60 FPS.

## How to play

| Key | Action |
|---|---|
| Arrow keys / WASD | Move the robot (8 directions) |
| Any key | Start (welcome screen) |
| P or Esc | Pause / resume (the game also pauses when its window loses focus) |
| M | Show / hide the minimap |
| R or Enter | Play again (game over screen) |
| Esc or Q | Exit (game over screen) |

**Tips**

- The **yellow arrow** at the screen edge points to the nearest battery when none is on screen.
- The **minimap** (bottom-right) shows obstacles, batteries, drones and what is on screen.
- Break a drone's line of sight behind a machine or crate to shake it off.
- The best score of the session is kept between rounds.

## Project structure

```
game.py            the whole game (single file, as the assignment requires)
requirements.txt   Python dependencies
docs/              game design, work plan, guidelines and the development logbook
materials/         assignment brief
```

- Game design: [docs/GAME_PLAN.md](docs/GAME_PLAN.md)
- Step-by-step work plan: [docs/WORK_PLAN.md](docs/WORK_PLAN.md)
- How the project is built: [docs/GUIDELINES.md](docs/GUIDELINES.md)
- Development logbook (prompts and decisions): [docs/LOGBOOK.md](docs/LOGBOOK.md)
- Assignment brief: [materials/](materials/)

## Author

- Jakub Mazelanik
