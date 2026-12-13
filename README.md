# RP_Mazelanik_25

**Robot Programming · Universidad Carlos III de Madrid**

> ### 🎮 Looking for the game? → [Go to the `Game` branch](https://github.com/mazelanikjakub-prog/RP_Mazelanik_25/tree/Game)

This repository holds my work for the Robot Programming course. The course is about building
projects with AI agents and chatbots. I'm also using it to learn Git and GitHub: the AI writes
code and documentation, but I do the Git work myself (branches, commits, pull requests and
merges).

Each assignment has its own branch, and `main` only holds this overview.

| Branch | Contents | Status |
|---|---|---|
| [`Game`](https://github.com/mazelanikjakub-prog/RP_Mazelanik_25/tree/Game) | **Robo Rescue: Battery Run**, a Python / pygame arcade game built with AI (first assessment) | Done |
| [`ROS`](https://github.com/mazelanikjakub-prog/RP_Mazelanik_25/tree/ROS) | **Robo Rescue** as ROS1 nodes, services, parameters and launcher, with a ROS2 bridge (final assignment) | Done |

## The game at a glance

You drive a purple maintenance robot around a large factory, collect batteries and dodge
security drones. The [`Game` branch README](https://github.com/mazelanikjakub-prog/RP_Mazelanik_25/blob/Game/README.md)
covers the game, its controls and how it meets each assignment requirement.

```bash
git clone -b Game https://github.com/mazelanikjakub-prog/RP_Mazelanik_25.git
cd RP_Mazelanik_25
pip install -r requirements.txt
python game.py
```

## How it was built

The game was developed step by step with Claude Code (an AI coding agent). The whole process is
documented on the `Game` branch:

- [Development logbook](https://github.com/mazelanikjakub-prog/RP_Mazelanik_25/blob/Game/docs/LOGBOOK.md): every prompt, what the AI did, and the decisions made
- [Work plan](https://github.com/mazelanikjakub-prog/RP_Mazelanik_25/blob/Game/docs/WORK_PLAN.md): the step-by-step build route
- [Game design](https://github.com/mazelanikjakub-prog/RP_Mazelanik_25/blob/Game/docs/GAME_PLAN.md)
- [Project guidelines](https://github.com/mazelanikjakub-prog/RP_Mazelanik_25/blob/Game/docs/GUIDELINES.md): workflow, roles and branching

## Author

Jakub Mazelanik
