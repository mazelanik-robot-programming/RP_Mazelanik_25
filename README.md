# RP_Mazelanik_25 · ROS branch

Final assignment of the Robot Programming course, Universidad Carlos III de Madrid.
The game from the first assignment, **Robo Rescue: Battery Run** (on the `Game` branch), split
into ROS1 nodes that talk through topics.

- **Part I (ROS1):** publishers, subscribers and the custom message `GameUserMsg`.

## Contents

```
catkin_ws/                      ROS1 (Noetic) catkin workspace
└── src/
    ├── robot_info/             Python nodes package
    │   └── scripts/
    │       ├── info_user_node.py     asks for the player's data, publishes it
    │       ├── game_node.py          the game: Welcome, Game and Final phases
    │       ├── control_node.py       reads the keyboard, publishes commands
    │       ├── result_game_node.py   prints the player's final result
    │       └── (lesson nodes: talker, publisher, subscriber, server, client)
    └── robotinfo_msgs/         message package
        └── msg/
            ├── GameUserMsg.msg       the player's data (name, username, age)
            └── RobotInfo.msg         (lesson message)
```

The package layout is "Option 2 · Core Package Structure" of the brief: the game code lives inside
`game_node.py`.

## Install

Tested on Ubuntu 20.04 with ROS Noetic and Python 3.8 (here inside a distrobox made from the
`osrf/ros:noetic-desktop-full` image).

```bash
# ROS Noetic desktop: http://wiki.ros.org/noetic/Installation/Ubuntu
sudo apt install python3-pip
python3 -m pip install --user "pygame>=2.5"   # Ubuntu 20.04's python3-pygame (1.9) is too old

git clone https://github.com/mazelanikjakub-prog/RP_Mazelanik_25.git
cd RP_Mazelanik_25
git switch ROS
```

## Build

```bash
cd catkin_ws
source /opt/ros/noetic/setup.bash
catkin_make
source devel/setup.bash
```

Every new terminal needs both `source` lines (or add them to `~/.bashrc`).

## Run

Open five terminals (each with ROS and `devel/setup.bash` sourced) and start, in this order:

```bash
roscore
```

```bash
rosrun robot_info game_node.py          # opens the game window (Welcome phase)
```

```bash
rosrun robot_info result_game_node.py   # waits for the final result
```

```bash
rosrun robot_info control_node.py       # the keyboard: keep this terminal focused while playing
```

```bash
rosrun robot_info info_user_node.py     # asks for full name, username and age
```

After `info_user_node` publishes the player's data, the game window says *Hello, &lt;name&gt;!*.
Click the `control_node` terminal and press any key to start.

### Controls (in the `control_node` terminal)

| Key | Command sent | Effect |
|---|---|---|
| ↑ ↓ ← → (or W S A D) | `UP` `DOWN` `LEFT` `RIGHT` | move the robot |
| Space | `DASH` | short burst of speed |
| Enter | `START` | play again (on the final screen) |
| P | `PAUSE` | pause / resume |
| M | `MAP` | show / hide the minimap |
| N | `SOUND` | sound on / off |
| Q | `QUIT` | close the game |
| Ctrl+C | | stop `control_node` |

Any command starts the game from the welcome screen. F11 in the game window switches to
fullscreen. A terminal only reports key presses, not releases, so `game_node` treats a direction
as held for 0.6 s after a press and keeps it held while the key repeats; let go and the robot stops.

## How the nodes communicate

```
                 /user_information (GameUserMsg)
 info_user_node ──────────────┬──────────────────────────────► result_game_node
                              ▼                                       ▲
 control_node ──────────► game_node ──────────────────────────────────┘
     /keyboard_control (std_msgs/String)   /result_information (std_msgs/Int64)
```

| Topic | Type | Publisher → Subscribers | Content |
|---|---|---|---|
| `/user_information` | `robotinfo_msgs/GameUserMsg` | `info_user_node` → `game_node`, `result_game_node` | the player's `name`, `username`, `age` (latched) |
| `/keyboard_control` | `std_msgs/String` | `control_node` → `game_node` | one command per key press: `UP`, `DOWN`, `LEFT`, `RIGHT`, `DASH`, `START`, `PAUSE`, `MAP`, `SOUND`, `QUIT` |
| `/result_information` | `std_msgs/Int64` | `game_node` → `result_game_node` | the final score of a round |

`GameUserMsg.msg`:

```
string name
string username
int64 age
```

### The nodes

- **info_user_node** asks for the full name, username and age in the terminal, checks them (no
  empty answers, no spaces in the username, age 1–120), keeps them in the class and publishes
  them once on `/user_information`. The publisher is latched, so a node started later still gets
  them.
- **game_node** owns the pygame window. Each phase is a method of the `GameNode` class:
  - `welcome_phase` (phase 1): waits for `/user_information`, greets the player by name and starts
    the game on the first command.
  - `game_phase` (phase 2): runs the game with the commands from `/keyboard_control`.
  - `final_phase` (phase 3): when the last life is lost, publishes the final score on
    `/result_information` once, then waits for `START` (play again) or `QUIT`.

  It logs every transition: *Welcome phase started.*, *Game phase started.*,
  *Final phase reached, calculating score.*
- **control_node** reads single key presses from its terminal (cbreak mode, no Enter needed) and
  publishes the matching command. It does nothing else.
- **result_game_node** stores the player's data from `/user_information` and, when a score arrives
  on `/result_information`, prints the username and final score.

Every node is one class in its own file, with no global variables.

### Check it with ROS tools

```bash
rosnode list
rostopic list
rostopic echo /keyboard_control
rostopic echo /result_information
rqt_graph
```

## The game

You are a small purple maintenance robot on a large factory floor. Collect yellow batteries
(+10), big green batteries in the loading bay (+30) and survive (+1 per second), while avoiding
the red security drones, the hydraulic presses and the Charger boss. Three hits and the round is
over. The full rules are in the README of the `Game` branch.

## Author

- Jakub Mazelanik
