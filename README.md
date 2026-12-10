# RP_Mazelanik_25 · ROS branch

Final assignment of the Robot Programming course, Universidad Carlos III de Madrid.
The game from the first assignment, **Robo Rescue: Battery Run** (on the `Game` branch), split
into ROS1 nodes that talk through topics.

- **Part I (ROS1):** publishers, subscribers and the custom message `GameUserMsg`.
- **Part II (ROS1 + ROS2):** the `/user_score` and `/difficulty` services, three parameters on
  `game_node`, the launcher `robot_info.launch`, and `ros1_bridge` to a ROS2 listener
  (`robot_info2`) with a rosbag recording of `/keyboard_control`.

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
    │   └── launch/
    │       └── robot_info.launch     starts the complete game
    └── robotinfo_msgs/         message and service package
        ├── msg/
        │   ├── GameUserMsg.msg       the player's data (name, username, age)
        │   └── RobotInfo.msg         (lesson message)
        └── srv/
            ├── GetUserScore.srv      username -> score (%)
            ├── SetGameDifficulty.srv easy / medium / hard -> success
            └── GetLocation.srv       (lesson service)
ros2_ws/                        ROS2 (Foxy) colcon workspace
├── src/robot_info2/            ROS2 Python package
│   └── robot_info2/
│       └── robot_info2_node.py       listener for /keyboard_control
└── bags/robot_info2.bag/       rosbag2 recording of /keyboard_control
```

The package layout is "Option 2 · Core Package Structure" of the brief: the game code lives inside
`game_node.py`.

## Install

Tested on Ubuntu 20.04 with ROS Noetic, ROS2 Foxy and Python 3.8 (here inside a distrobox made
from the `osrf/ros:noetic-desktop-full` image, with Foxy installed next to Noetic).

```bash
# ROS Noetic desktop: http://wiki.ros.org/noetic/Installation/Ubuntu
# ROS2 Foxy desktop:  https://docs.ros.org/en/foxy/Installation/Ubuntu-Install-Debians.html
sudo apt install python3-pip xterm ros-foxy-ros1-bridge python3-colcon-common-extensions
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

Every new ROS1 terminal needs both `source` lines.

The ROS2 package (in a terminal **without** ROS1 sourced):

```bash
cd ros2_ws
source /opt/ros/foxy/setup.bash
colcon build
source install/setup.bash
```

## Run the complete game with the launcher (Part II)

```bash
roslaunch robot_info robot_info.launch
```

This starts all four ROS1 nodes (and a `roscore` if none is running). `game_node` and
`result_game_node` print to this terminal. `info_user_node` asks its questions in its own `xterm`
window, and `control_node` opens a small window of its own:

1. In the **info_user_node** window, type the full name, username, age and difficulty.
2. Click the **control_node** window and press any key to start; play with the arrow keys.
3. When the game is over, this terminal shows the final score and its percentage from `/user_score`.

Closing the game window stops everything. Options:

```bash
roslaunch robot_info robot_info.launch player_color:=3                       # start with a blue robot
roslaunch robot_info robot_info.launch terminal:="gnome-terminal --wait --"  # no xterm
```

## Run each node by hand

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
rosrun robot_info control_node.py       # opens the small keyboard window: keep it focused while playing
```

```bash
rosrun robot_info info_user_node.py     # asks for full name, username, age and difficulty
```

After `info_user_node` publishes the player's data, the game window says *Hello, &lt;name&gt;!*.
Click the `control_node` window and press any key to start.

### Controls (in the `control_node` window)

| Key | Command sent | Effect |
|---|---|---|
| ↑ ↓ ← → (or W S A D) | `UP` `DOWN` `LEFT` `RIGHT` when pressed, `RELEASE_UP` … when let go | move the robot while held |
| Space | `DASH` | short burst of speed |
| Enter | `START` | play again (on the final screen) |
| P | `PAUSE` | pause / resume |
| M | `MAP` | show / hide the minimap |
| N | `SOUND` | sound on / off |
| Q | `QUIT` | close the game |

Any command starts the game from the welcome screen. F11 in the game window switches to
fullscreen (then the control window is hidden behind it, so stay windowed while playing).
Because `control_node` reports both presses and releases, `game_node` always knows which keys are
held: two arrows give a diagonal, and Space dashes without cancelling the arrow you hold.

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
| `/keyboard_control` | `std_msgs/String` | `control_node` → `game_node` | `UP`, `DOWN`, `LEFT`, `RIGHT` (key down), `RELEASE_UP` … (key up), `DASH`, `START`, `PAUSE`, `MAP`, `SOUND`, `QUIT` |
| `/result_information` | `std_msgs/Int64` | `game_node` → `result_game_node` | the final score of a round |

Part II adds two services on `game_node`: `info_user_node` calls `/difficulty` and
`result_game_node` calls `/user_score` (see below).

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
  them. It also asks for the difficulty and sends it to `/difficulty`.
- **game_node** owns the pygame window. Each phase is a method of the `GameNode` class:
  - `welcome_phase` (phase 1): waits for `/user_information`, greets the player by name and starts
    the game on the first command.
  - `game_phase` (phase 2): runs the game with the commands from `/keyboard_control`.
  - `final_phase` (phase 3): when the last life is lost, publishes the final score on
    `/result_information` once, then waits for `START` (play again) or `QUIT`.

  It logs every transition: *Welcome phase started.*, *Game phase started.*,
  *Final phase reached, calculating score.*
- **control_node** opens a small pygame window and publishes a command every time a key in it goes
  down (and, for the arrows, comes up again). It does nothing else. If its window loses the focus,
  it releases every held direction, so the robot doesn't keep running.
- **result_game_node** stores the player's data from `/user_information` and, when a score arrives
  on `/result_information`, prints the username and final score, then asks `/user_score` for the
  percentage and prints it.

Every node is one class in its own file, with no global variables.

## Services and parameters (Part II)

Both services are offered by `game_node`:

| Service | Type | Client | Request → Response |
|---|---|---|---|
| `/difficulty` | `robotinfo_msgs/SetGameDifficulty` | `info_user_node` | `change_difficulty`: `easy`, `medium` or `hard` → `success`: `True` only in phase1 (the welcome screen) with a valid level |
| `/user_score` | `robotinfo_msgs/GetUserScore` | `result_game_node` | `username` → `score`: the user's last final score as a % of the best score ever (−1 if that user hasn't finished a round) |

```
# SetGameDifficulty.srv          # GetUserScore.srv
string change_difficulty         string username
---                              ---
bool success                     int64 score
```

Difficulty: easy = 6 drones at 85 % speed, medium = 10 drones (the original game),
hard = 14 drones at 115 % speed. The current level is shown on the welcome screen.

Parameters of `game_node` (private, so their full names start with `/game_node/`):

| Parameter | Type | Meaning |
|---|---|---|
| `user_name` | string | the username received on `/user_information` |
| `change_player_color` | int | robot colour: 1 red, 2 purple (default), 3 blue. Checked twice a second, so it can change while playing |
| `screen_param` | string | the current phase: `phase1` (welcome), `phase2` (game), `phase3` (final). Also shown in the bottom-left corner |

```bash
rosservice call /difficulty "change_difficulty: 'hard'"
rosservice call /user_score "username: 'jakub'"
rosparam get /game_node/screen_param
rosparam get /game_node/user_name
rosparam set /game_node/change_player_color 3
```

## ROS1 → ROS2: ros1_bridge, robot_info2 and the rosbag (Part II)

`ros1_bridge` (the binary package `ros-foxy-ros1-bridge`) copies the `std_msgs/String` commands
that `control_node` publishes on `/keyboard_control` into ROS2, where `robot_info2_node` logs them.

With the ROS1 game running (`roslaunch robot_info robot_info.launch`), open three more terminals:

```bash
# 1. the bridge: needs ROS1 and ROS2, sourced in this order
source /opt/ros/noetic/setup.bash
source /opt/ros/foxy/setup.bash
export ROS_MASTER_URI=http://localhost:11311
ros2 run ros1_bridge dynamic_bridge --bridge-all-1to2-topics
```

```bash
# 2. the ROS2 listener
source /opt/ros/foxy/setup.bash
source ros2_ws/install/setup.bash
ros2 run robot_info2 robot_info2_node
```

```bash
# 3. record /keyboard_control from ROS2 (Ctrl+C stops the recording)
source /opt/ros/foxy/setup.bash
cd ros2_ws/bags
ros2 bag record -o robot_info2.bag /keyboard_control
```

When the first command goes through, the bridge logs
`Passing message from ROS 1 std_msgs/String to ROS 2 std_msgs/msg/String`.
The binary bridge only knows standard message types, so `/user_information` (the custom
`GameUserMsg`) is not bridged; bridging the custom messages and services needs a bridge built
from source (the optional extra).

`ros2_ws/bags/robot_info2.bag/` holds a recording of 14 commands (`START`, arrows, `DASH`,
`PAUSE`, `MAP`). Inspect or replay it with:

```bash
ros2 bag info ros2_ws/bags/robot_info2.bag
ros2 bag play ros2_ws/bags/robot_info2.bag    # robot_info2_node receives the commands again
```

```
 ROS1                                                        ROS2
 control_node ── /keyboard_control ──► ros1_bridge ── /keyboard_control ──► robot_info2_node
   (std_msgs/String)                                                      ros2 bag record
```

### Check it with ROS tools

```bash
rosnode list
rosservice list
rosparam list /game_node
rostopic list
rostopic echo /keyboard_control
rostopic echo /result_information
rqt_graph
ros2 topic echo /keyboard_control      # ROS2 side, with the bridge running
```

## The game

You are a small purple maintenance robot on a large factory floor. Collect yellow batteries
(+10), big green batteries in the loading bay (+30) and survive (+1 per second), while avoiding
the red security drones, the hydraulic presses and the Charger boss. Three hits and the round is
over. The full rules are in the README of the `Game` branch.

## Author

- Jakub Mazelanik
