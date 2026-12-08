# Build the Robo Rescue ROS game yourself: a step-by-step walkthrough

This guide walks you through everything that was built for the ROS final assignment, so you can
redo it yourself on your own branch. Think of it like a YouTube tutorial split into episodes:
each episode builds one piece, you type the code, run it, and see it work before moving on.

You'll rebuild:

- **Part I (ROS1):** the game split into 4 nodes (`info_user_node`, `game_node`, `control_node`,
  `result_game_node`) that talk through 3 topics, plus the custom message `GameUserMsg`.
- **Part II (ROS1 + ROS2):** two services (`/user_score`, `/difficulty`), three parameters on
  `game_node`, a launch file, a ROS2 package `robot_info2`, `ros1_bridge`, and a rosbag.

The finished reference version lives on the branches `ros-part1` (Part I) and `ros-part2`
(Part II). Don't copy from them up front. Use them only as an "answer key" when you're stuck
(Episode 0 shows how).

---

## How each step is written

Every step has the same shape:

- **Do:** what you're doing, in one line.
- **Type:** the exact commands or code.
- **Why:** what it's for, so you understand it and can explain it in your video.
- **✅ You should see:** what tells you it worked.
- **⚠️ If it doesn't work:** the usual mistakes.

Code you type into files is shown in full the first time. When a later step changes a file, it
shows only the part to add or change, and says where it goes.

---

## Table of contents

- [Episode 0: Set up and make your branch](#episode-0-set-up-and-make-your-branch)
- **Part I**
  - [Episode 1: The custom message GameUserMsg](#episode-1-the-custom-message-gameusermsg)
  - [Episode 2: info_user_node (ask for the player, publish it)](#episode-2-info_user_node)
  - [Episode 3: result_game_node (print the final result)](#episode-3-result_game_node)
  - [Episode 4: control_node (keyboard to commands)](#episode-4-control_node)
  - [Episode 5: game_node (port the game into ROS)](#episode-5-game_node)
  - [Episode 6: Play the whole thing and commit Part I](#episode-6-play-the-whole-thing-and-commit-part-i)
- **Part II**
  - [Episode 7: Two service files](#episode-7-two-service-files)
  - [Episode 8: The /user_score service](#episode-8-the-user_score-service)
  - [Episode 9: The /difficulty service](#episode-9-the-difficulty-service)
  - [Episode 10: Three parameters on game_node](#episode-10-three-parameters-on-game_node)
  - [Episode 11: The launch file](#episode-11-the-launch-file)
  - [Episode 12: The ROS2 package robot_info2](#episode-12-the-ros2-package-robot_info2)
  - [Episode 13: ros1_bridge](#episode-13-ros1_bridge)
  - [Episode 14: Record a rosbag](#episode-14-record-a-rosbag)
  - [Episode 15: README, commit and push](#episode-15-readme-commit-and-push)
- [Troubleshooting cheat sheet](#troubleshooting-cheat-sheet)

---

## Episode 0: Set up and make your branch

### Step 0.1: Open the ROS environment

**Do:** enter your `ros` distrobox (Ubuntu 20.04 with ROS Noetic and ROS2 Foxy).

**Type:**

```bash
distrobox enter ros
```

**Why:** ROS Noetic and Foxy are installed inside the distrobox, not on your laptop's main system.
Every terminal you use in this tutorial must be inside it.

**✅ You should see:** your prompt changes (it usually shows `ros` in it), and
`ls /opt/ros` prints `foxy  noetic`.

**⚠️ If it doesn't work:** `distrobox list` shows the boxes you have. If `ros` is stopped,
`distrobox enter ros` starts it.

### Step 0.2: Check the tools you'll need

**Type:**

```bash
python3 -c "import pygame; print(pygame.version.ver)"
which xterm
ls /opt/ros/foxy/lib/ros1_bridge
```

**Why:** the game needs pygame 2.x, the launch file opens `xterm` windows, and Part II needs the
bridge. These were installed in the distrobox earlier, so this is just a check.

**✅ You should see:** a pygame version starting with `2.`, a path like `/usr/bin/xterm`, and a
list of files including `dynamic_bridge`.

**⚠️ If something is missing:**

```bash
sudo apt update
sudo apt install xterm ros-foxy-ros1-bridge python3-colcon-common-extensions
python3 -m pip install --user "pygame>=2.5"     # Ubuntu 20.04's own python3-pygame is too old
```

### Step 0.3: Go to your repo and get the latest branches

**Type** (use the folder where your clone of RP_Mazelanik_25 is, for example `~/projects`):

```bash
cd ~/projects/RP_Mazelanik_25
git status
git fetch origin
```

**Why:** `git status` makes sure you have no half-finished changes lying around. `git fetch`
downloads all branches from GitHub (`ROS`, `Game`, `ros-part1`, `ros-part2`) without changing
your files.

**✅ You should see:** `git status` says `nothing to commit, working tree clean`.

**⚠️ If it doesn't work:** if `git status` lists changed files, either commit them or put them
aside with `git stash` before continuing.

### Step 0.4: Create your own branch from ROS

**Type:**

```bash
git switch ROS
git pull
git switch -c my-ros-game
```

**Why:** the `ROS` branch holds your lesson packages (`robot_info`, `robotinfo_msgs`) but **not**
the game work yet. That's exactly the starting point the earlier work had. `git switch -c` creates
a new branch called `my-ros-game` and moves you onto it, so nothing you do touches `ROS` or the
reference branches.

**✅ You should see:** `Switched to a new branch 'my-ros-game'`. Then:

```bash
ls catkin_ws/src/robot_info/scripts
```

shows only your lesson nodes: `client_node.py publisher_node.py server_node.py subscriber_node.py talker_node.py`.

**⚠️ If it doesn't work:** `fatal: a branch named 'my-ros-game' already exists` means you've
made it before. Pick another name, like `my-ros-game-2`.

### Step 0.5: Build the workspace once, before changing anything

**Type:**

```bash
cd catkin_ws
source /opt/ros/noetic/setup.bash
catkin_make
source devel/setup.bash
```

**Why:** this proves the starting point builds, so if something breaks later you know it was
your change. `catkin_make` builds every package in `catkin_ws/src`; `source devel/setup.bash`
tells this terminal where your packages are, so `rosrun robot_info ...` can find them.

**✅ You should see:** the build ends with `[100%] Built target ...` and no red errors.
`rospack find robot_info` prints a path inside **this repo's** `catkin_ws/src`.

**⚠️ If it doesn't work:**

- If `rospack find` points to `~/catkin_ws/src/...` (your old lesson folder), you sourced the
  wrong workspace. Open a fresh terminal and source only this repo's `devel/setup.bash`.
- Every new terminal needs both `source` lines again. A good habit: put them in a tiny script or
  just keep this pair handy:

  ```bash
  source /opt/ros/noetic/setup.bash && source ~/projects/RP_Mazelanik_25/catkin_ws/devel/setup.bash
  ```

### Step 0.6: How to use the answer key (only when stuck)

You can look at any finished file without switching branches:

```bash
git show origin/ros-part1:catkin_ws/src/robot_info/scripts/info_user_node.py | less
```

Or compare your version with the reference:

```bash
git diff origin/ros-part1 -- catkin_ws/src/robot_info/scripts/info_user_node.py
```

Use `origin/ros-part1` for Part I files and `origin/ros-part2` for Part II files.

---

# Part I

The big picture of Part I:

```
                 /user_information (GameUserMsg)
 info_user_node ──────────────┬──────────────────────────────► result_game_node
                              ▼                                       ▲
 control_node ──────────► game_node ──────────────────────────────────┘
     /keyboard_control (std_msgs/String)   /result_information (std_msgs/Int64)
```

We build it from the outside in: first the message, then the three small nodes (each testable on
its own with `rostopic`), and last the big `game_node`.

---

## Episode 1: The custom message GameUserMsg

### Step 1.1: Create the message file

**Do:** describe the player's data as a ROS message.

**Type:** create `catkin_ws/src/robotinfo_msgs/msg/GameUserMsg.msg` with:

```
string name
string username
int64 age
```

**Why:** `info_user_node` has to send three values together (full name, username, age). A custom
message bundles them into one type. ROS turns this file into a Python class `GameUserMsg` with
the fields `.name`, `.username` and `.age`.

### Step 1.2: Register it in CMakeLists.txt

**Do:** tell catkin to generate code for the new file.

**Type:** in `catkin_ws/src/robotinfo_msgs/CMakeLists.txt`, find `add_message_files` and add the
new file to the list:

```cmake
add_message_files(
  FILES
  RobotInfo.msg
  GameUserMsg.msg
)
```

**Why:** catkin only generates the messages listed here. Your lesson already set up the rest
(`message_generation`, `generate_messages(DEPENDENCIES std_msgs)`, `message_runtime`), so this
one line is all that's needed.

### Step 1.3: Build and check

**Type:**

```bash
cd ~/projects/RP_Mazelanik_25/catkin_ws
catkin_make
source devel/setup.bash
rosmsg show robotinfo_msgs/GameUserMsg
```

**✅ You should see:**

```
string name
string username
int64 age
```

**⚠️ If it doesn't work:** `Unable to load msg [robotinfo_msgs/GameUserMsg]` means you forgot
`source devel/setup.bash` after building, or the file name in CMakeLists doesn't match exactly
(it's case sensitive).

**Commit checkpoint:**

```bash
cd ~/projects/RP_Mazelanik_25
git add catkin_ws/src/robotinfo_msgs
git commit -m "feat(ros1): add GameUserMsg custom message"
```

---

## Episode 2: info_user_node

This node asks the player for their full name, username and age in the terminal, checks the
answers, and publishes them once on `/user_information`.

### Step 2.1: The skeleton

**Do:** create the file with a class, a publisher and a `main`.

**Type:** create `catkin_ws/src/robot_info/scripts/info_user_node.py`:

```python
#!/usr/bin/env python3
"""info_user_node: asks for the player's data in the terminal and publishes it."""

import rospy

from robotinfo_msgs.msg import GameUserMsg

USER_TOPIC = "/user_information"


class InfoUserNode(object):
    """Collects the player's data, then publishes it on /user_information."""

    def __init__(self):
        rospy.init_node("info_user_node")
        self.__publisher = rospy.Publisher(USER_TOPIC, GameUserMsg, queue_size=1, latch=True)
        self.__name = ""
        self.__username = ""
        self.__age = 0

    def main(self):
        rospy.loginfo("info_user_node is running.")
        rospy.spin()


if __name__ == "__main__":
    try:
        InfoUserNode().main()
    except (rospy.ROSInterruptException, EOFError, KeyboardInterrupt):
        pass
```

Then make it executable:

```bash
chmod +x catkin_ws/src/robot_info/scripts/info_user_node.py
```

**Why:**

- The first line (`#!/usr/bin/env python3`) plus `chmod +x` is what lets `rosrun` start the file.
- The assignment wants each node as a class with no global variables, so the player's data is
  stored in `self.__name` etc. The double underscore makes them private to the class.
- `latch=True` is important: a latched publisher **keeps the last message** and hands it to any
  subscriber that connects later. The player might type their data before `game_node` has even
  started, and without the latch that message would be lost.

**✅ You should see:** in one terminal run `roscore`. In another (sourced):

```bash
rosrun robot_info info_user_node.py
```

prints `[INFO] ... info_user_node is running.` and keeps running. Stop it with Ctrl+C.

**⚠️ If it doesn't work:**

- `Couldn't find executable named info_user_node.py` means you forgot `chmod +x`.
- `ImportError: cannot import name 'GameUserMsg'` means Episode 1 isn't built, or this terminal
  isn't sourced.

### Step 2.2: Ask the questions, with checks

**Do:** add two helper methods that keep asking until the answer is valid.

**Type:** add these constants under `USER_TOPIC`:

```python
MIN_AGE, MAX_AGE = 1, 120
MAX_TEXT_LENGTH = 40
```

and add these methods inside the class (after `__init__`):

```python
    @staticmethod
    def ask_text(question, allow_spaces):
        """Ask until the answer is non-empty, not too long, and (if needed) has no spaces."""
        while not rospy.is_shutdown():
            answer = input(question).strip()
            if not answer:
                print("  Please type something.")
            elif len(answer) > MAX_TEXT_LENGTH:
                print("  Please use at most {} characters.".format(MAX_TEXT_LENGTH))
            elif not allow_spaces and " " in answer:
                print("  The username can't contain spaces.")
            else:
                return answer
        raise rospy.ROSInterruptException("shutting down")

    @staticmethod
    def ask_age(question):
        """Ask until the answer is a whole number between MIN_AGE and MAX_AGE."""
        while not rospy.is_shutdown():
            answer = input(question).strip()
            if answer.isdigit() and MIN_AGE <= int(answer) <= MAX_AGE:
                return int(answer)
            print("  Please type your age as a number from {} to {}.".format(MIN_AGE, MAX_AGE))
        raise rospy.ROSInterruptException("shutting down")

    def request_user_info(self):
        """Ask the three questions in the terminal and store the answers in the class."""
        print("\n=== ROBO RESCUE: player registration ===")
        self.__name = self.ask_text("Full name: ", allow_spaces=True)
        self.__username = self.ask_text("Username: ", allow_spaces=False)
        self.__age = self.ask_age("Age: ")
        rospy.loginfo("Player data stored: name '%s', username '%s', age %d.",
                      self.__name, self.__username, self.__age)
```

**Why:** the assignment asks you to *validate* the input. Looping until the answer is good is the
simplest way. `isdigit()` rejects things like `-5`, `abc` and `20.5` in one go. The
`while not rospy.is_shutdown()` lets Ctrl+C stop the node even while it's waiting.

### Step 2.3: Publish the data

**Type:** add this method to the class:

```python
    def publish_user_info(self):
        """Publish the stored data as a GameUserMsg on /user_information."""
        msg = GameUserMsg(name=self.__name, username=self.__username, age=self.__age)
        self.__publisher.publish(msg)
        rospy.loginfo("Player data published on %s.", USER_TOPIC)
```

and replace `main` with:

```python
    def main(self):
        self.request_user_info()
        self.publish_user_info()
        print("Done: switch to the control_node terminal and press any key to start the game.")
        rospy.spin()            # stay alive: the latched message is kept for nodes that start later
```

**Why:** the node publishes **once**, then just stays alive with `rospy.spin()`. If the node
exited, the latched message would disappear with it.

**✅ You should see:** with `roscore` running, start the node and answer the questions. Try bad
answers first (empty name, `my name` as username, `abc` as age) to see the checks. Then, in
another terminal:

```bash
rostopic echo /user_information
```

prints your data, **even though you started echo after publishing**. That's the latch working.

```
name: "Jakub Mazelanik"
username: "jakub"
age: 22
---
```

**Commit checkpoint:**

```bash
git add catkin_ws/src/robot_info/scripts/info_user_node.py
git commit -m "feat(ros1): add info_user_node"
```

---

## Episode 3: result_game_node

This node listens to two topics and prints a "game over" message with the username and score.

### Step 3.1: Write the node

**Type:** create `catkin_ws/src/robot_info/scripts/result_game_node.py`:

```python
#!/usr/bin/env python3
"""result_game_node: shows the player's final result."""

import rospy
from std_msgs.msg import Int64

from robotinfo_msgs.msg import GameUserMsg

USER_TOPIC = "/user_information"
RESULT_TOPIC = "/result_information"


class ResultGameNode(object):
    """Keeps the player's data and prints the final message when a score arrives."""

    def __init__(self):
        rospy.init_node("result_game_node")
        self.__user = None
        self.__user_subscriber = rospy.Subscriber(USER_TOPIC, GameUserMsg, self.user_callback, queue_size=10)
        self.__result_subscriber = rospy.Subscriber(RESULT_TOPIC, Int64, self.result_callback, queue_size=10)

    def user_callback(self, msg):
        self.__user = msg
        rospy.loginfo("Player data received: name '%s', username '%s', age %d.", msg.name, msg.username, msg.age)

    def result_callback(self, msg):
        rospy.loginfo("Final score received: %d", msg.data)
        self.show_result(msg.data)

    def show_result(self, score):
        """Print the final message for the player."""
        if self.__user is None:
            player = "unknown player"
        else:
            player = "{} ({}, age {})".format(self.__user.username, self.__user.name, self.__user.age)
        print("\n" + "=" * 50)
        print("  ROBO RESCUE - GAME OVER")
        print("  Player:      {}".format(player))
        print("  Final score: {}".format(score))
        print("=" * 50 + "\n", flush=True)

    def main(self):
        rospy.loginfo("Waiting for the player's data and the final score...")
        rospy.spin()


if __name__ == "__main__":
    try:
        ResultGameNode().main()
    except rospy.ROSInterruptException:
        pass
```

```bash
chmod +x catkin_ws/src/robot_info/scripts/result_game_node.py
```

**Why:**

- A **subscriber** calls a function (the *callback*) every time a message arrives. Here there are
  two: one stores the player, the other prints the result.
- The score is a plain number, so we use the standard type `std_msgs/Int64` instead of inventing
  a new message. Its value is in `msg.data`.
- `flush=True` makes the text appear immediately, even when the output goes through
  `roslaunch` later.

### Step 3.2: Test it without the game, using rostopic pub

**Type:** keep `roscore` and `info_user_node` running (from Episode 2). In a new terminal:

```bash
rosrun robot_info result_game_node.py
```

In another terminal, pretend to be the game and send a score:

```bash
rostopic pub -1 /result_information std_msgs/Int64 "data: 94"
```

**Why:** you can test a node without the node that normally talks to it. `rostopic pub` fakes the
publisher. `-1` means "publish once and exit".

**✅ You should see:** `result_game_node` logs `Player data received: ...` as soon as it starts
(latch again!), then after the `pub`:

```
==================================================
  ROBO RESCUE - GAME OVER
  Player:      jakub (Jakub Mazelanik, age 22)
  Final score: 94
==================================================
```

**⚠️ If it doesn't work:** `Player: unknown player` means `info_user_node` wasn't running or its
publisher wasn't latched.

**Commit checkpoint:** `git add` the file and commit `feat(ros1): add result_game_node`.

---

## Episode 4: control_node

This node reads keys from its terminal and publishes one word per key on `/keyboard_control`.
It doesn't know anything about the game.

### Step 4.1: The simplest version first (with Enter)

**Do:** start with a version you understand completely, then improve it.

**Type:** create `catkin_ws/src/robot_info/scripts/control_node.py`:

```python
#!/usr/bin/env python3
"""control_node: reads the keyboard and publishes movement commands for game_node."""

import rospy
from std_msgs.msg import String

CONTROL_TOPIC = "/keyboard_control"
KEYS = {"w": "UP", "s": "DOWN", "a": "LEFT", "d": "RIGHT", " ": "DASH",
        "": "START", "p": "PAUSE", "m": "MAP", "n": "SOUND", "q": "QUIT"}


class ControlNode(object):
    def __init__(self):
        rospy.init_node("control_node")
        self.__publisher = rospy.Publisher(CONTROL_TOPIC, String, queue_size=100)

    def main(self):
        while not rospy.is_shutdown():
            key = input("key + Enter: ").lower()
            command = KEYS.get(key)
            if command is not None:
                self.__publisher.publish(String(data=command))
                rospy.loginfo("Sent %s", command)


if __name__ == "__main__":
    try:
        ControlNode().main()
    except (rospy.ROSInterruptException, KeyboardInterrupt, EOFError):
        pass
```

```bash
chmod +x catkin_ws/src/robot_info/scripts/control_node.py
```

**✅ You should see:** run it, and in another terminal `rostopic echo /keyboard_control`. Type
`w` + Enter and the echo shows `data: "UP"`.

**Why:** this proves the publishing part works. But nobody wants to press Enter after every move,
so next we read keys **instantly**.

### Step 4.2: Read keys instantly (cbreak mode) and support the arrow keys

**Do:** replace the whole file with the real version.

**Type:**

```python
#!/usr/bin/env python3
"""control_node: reads the keyboard and publishes movement commands for game_node.

Reads the keys pressed in its own terminal (no Enter needed) and publishes one
std_msgs/String per key press on /keyboard_control.
"""

import os
import select
import sys
import termios
import tty

import rospy
from std_msgs.msg import String

CONTROL_TOPIC = "/keyboard_control"
READ_TIMEOUT = 0.1       # seconds to wait for a key before checking whether ROS is shutting down

# Escape sequences the terminal sends for the arrow keys
ARROW_KEYS = {"\x1b[A": "UP", "\x1b[B": "DOWN", "\x1b[C": "RIGHT", "\x1b[D": "LEFT",
              "\x1bOA": "UP", "\x1bOB": "DOWN", "\x1bOC": "RIGHT", "\x1bOD": "LEFT"}
# Single keys
KEYS = {"w": "UP", "s": "DOWN", "a": "LEFT", "d": "RIGHT", " ": "DASH",
        "\r": "START", "\n": "START", "p": "PAUSE", "m": "MAP", "n": "SOUND", "q": "QUIT"}
CTRL_C = "\x03"

HELP = """
=== ROBO RESCUE: control_node ===
Keep this terminal focused while you play.
  Arrows / WASD: move    Space: dash    Enter: start / play again
  P: pause    M: minimap    N: sound    Q: quit the game    Ctrl+C: stop this node
"""


class ControlNode(object):
    """Turns key presses in the terminal into commands on /keyboard_control."""

    def __init__(self):
        rospy.init_node("control_node")
        self.__publisher = rospy.Publisher(CONTROL_TOPIC, String, queue_size=100)
        self.__terminal_settings = None

    @staticmethod
    def read_char(fd, timeout):
        """One character from the terminal, or "" if none came within timeout seconds."""
        if not select.select([fd], [], [], timeout)[0]:
            return ""
        return os.read(fd, 1).decode("utf-8", errors="ignore")

    def read_key(self):
        """One key press as a string (several characters for an arrow key), or "" if none came."""
        fd = sys.stdin.fileno()
        key = self.read_char(fd, READ_TIMEOUT)
        if key == "\x1b":                                   # an escape sequence: read the rest
            while len(key) < 3:
                char = self.read_char(fd, 0.05)
                if not char:
                    break
                key += char
        return key

    @staticmethod
    def command_for(key):
        """The command for a key, or None if the key means nothing."""
        if key in ARROW_KEYS:
            return ARROW_KEYS[key]
        return KEYS.get(key.lower())

    def main(self):
        if not sys.stdin.isatty():
            rospy.logerr("control_node needs a terminal to read the keyboard from.")
            return
        print(HELP)
        self.__terminal_settings = termios.tcgetattr(sys.stdin)
        try:
            tty.setcbreak(sys.stdin.fileno())              # keys arrive at once, without Enter or echo
            while not rospy.is_shutdown():
                key = self.read_key()
                if not key:
                    continue
                if key == CTRL_C:
                    break
                command = self.command_for(key)
                if command is None:
                    continue
                self.__publisher.publish(String(data=command))
                rospy.loginfo("Sent %s", command)
        finally:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.__terminal_settings)


if __name__ == "__main__":
    try:
        ControlNode().main()
    except (rospy.ROSInterruptException, KeyboardInterrupt):
        pass
```

**Why, piece by piece:**

- **cbreak mode** (`tty.setcbreak`): normally a terminal waits for Enter and then gives you the
  whole line. In cbreak mode every key is delivered immediately and isn't echoed.
- **Saving and restoring the settings** (`tcgetattr` / the `finally` block): if the node crashed
  and left the terminal in cbreak mode, your terminal would act weird afterwards. `finally`
  always puts it back.
- **Arrow keys are 3 characters**: the terminal sends `ESC [ A` for ↑. So when we read an `ESC`
  (`\x1b`), we read up to two more characters and look the whole thing up in `ARROW_KEYS`.
- **`select` with a timeout**: instead of blocking forever waiting for a key, we wait 0.1 s, then
  loop and check `rospy.is_shutdown()`. That's what lets the node stop cleanly.
- **`os.read` instead of `sys.stdin.read`**: Python's `sys.stdin` keeps its own hidden buffer,
  which would make `select` think no more characters are waiting. `os.read` avoids that.

**✅ You should see:** run the node, press the arrow keys and Space **without Enter**. The terminal
logs `Sent UP`, `Sent DASH` and so on, and `rostopic echo /keyboard_control` shows each one.

**⚠️ If it doesn't work:**

- If you see `^[[A` printed instead of `Sent UP`, the terminal isn't in cbreak mode; check
  `tty.setcbreak` runs before the loop.
- If your terminal acts weird after a crash (no echo), type `reset` and press Enter.

**Commit checkpoint:** `git add` the file and commit `feat(ros1): add control_node`.

---

## Episode 5: game_node

This is the big one, but you are **not** retyping 2,000 lines of game. You'll copy your game from
the `Game` branch and change only the parts that read the keyboard and switch screens. The game
logic (drones, batteries, presses, the boss...) stays exactly as it was.

What changes, in short:

| Before (game.py) | After (game_node.py) |
|---|---|
| pygame reads the keyboard | commands arrive on `/keyboard_control` |
| `Game` class | `GameNode` class that is a ROS node |
| any key starts the game | starts only after the player's data arrives on `/user_information` |
| game over screen | also publishes the score on `/result_information` |
| one `update()` | three phase methods: `welcome_phase`, `game_phase`, `final_phase` |

### Step 5.1: Copy the game in

**Type:**

```bash
cd ~/projects/RP_Mazelanik_25
git show origin/Game:game.py > catkin_ws/src/robot_info/scripts/game_node.py
chmod +x catkin_ws/src/robot_info/scripts/game_node.py
```

**Why:** `git show branch:file` prints a file from another branch without switching to it. We
redirect it into the new file.

**✅ You should see:** the file exists and is about 2,000 lines (`wc -l` on it).

Commit it straight away, **before** changing it:

```bash
git add catkin_ws/src/robot_info/scripts/game_node.py
git commit -m "chore(ros1): copy game.py from the Game branch as game_node.py"
```

**Why commit now:** your next commits then show *only* the ROS changes, which is great for
understanding and for showing your professor what you changed.

### Step 5.2: Header, imports and ROS constants

**Do:** make the file a ROS node script.

**Type:**

1. Make the **very first line** of the file:

   ```python
   #!/usr/bin/env python3
   ```

2. Replace the docstring at the top with one that describes the node (write it in your own
   words), for example:

   ```python
   """game_node: Robo Rescue: Battery Run, played through ROS1.

   Phase 1 (Welcome)  waits for the player's data on /user_information and greets the player.
   Phase 2 (Game)     moves the robot with the commands from /keyboard_control.
   Phase 3 (Final)    publishes the final score on /result_information.

   Run it with:  rosrun robot_info game_node.py
   """
   ```

3. Change the imports to:

   ```python
   import array
   import math
   import os
   import queue
   import random
   import time

   import pygame
   import rospy
   from std_msgs.msg import Int64, String

   from robotinfo_msgs.msg import GameUserMsg
   ```

4. Right after the `STATE_...` constants, add:

   ```python
   # ROS
   USER_TOPIC = "/user_information"         # robotinfo_msgs/GameUserMsg from info_user_node
   CONTROL_TOPIC = "/keyboard_control"      # std_msgs/String from control_node
   RESULT_TOPIC = "/result_information"     # std_msgs/Int64 to result_game_node
   # Commands control_node sends on /keyboard_control
   DIRECTION_COMMANDS = {"UP": (0, -1), "DOWN": (0, 1), "LEFT": (-1, 0), "RIGHT": (1, 0)}
   # A terminal only reports key presses (no releases). See Step 5.6.
   KEY_FIRST_HOLD = 0.6
   KEY_REPEAT_HOLD = 0.15
   ```

5. Change where the best score is saved. Replace the `BEST_SCORE_FILE = ...` line with:

   ```python
   # Saved in ~/.ros, so it does not depend on where the package is built or installed.
   BEST_SCORE_FILE = os.path.join(os.environ.get("ROS_HOME", os.path.expanduser("~/.ros")),
                                  "robo_rescue_best_score.txt")
   ```

   and in `save_best_score`, add this as the first line inside `try:`:

   ```python
           os.makedirs(os.path.dirname(BEST_SCORE_FILE), exist_ok=True)
   ```

**Why:** `queue` and `time` are needed for the commands (Steps 5.5 and 5.6). The old best-score
path was "next to game.py", but under ROS the script can run from an install folder that might
not be writable. `~/.ros` is the standard place for ROS nodes to keep files.

### Step 5.3: The robot takes a direction instead of the keyboard

**Do:** in the `Player` class, stop reading pygame keys.

**Type:**

1. Change `def update(self, dt, keys, bounds, obstacles):` to:

   ```python
       def update(self, dt, direction, bounds, obstacles):
   ```

   and **delete** the line `direction = self.read_direction(keys)` inside it.

2. **Delete** the whole `read_direction` method (the `@staticmethod` that checks `pygame.K_LEFT`
   and so on).

3. Change `def dash(self, keys):` to `def dash(self, direction):` and **delete** the line
   `direction = self.read_direction(keys)` inside it.

**Why:** the robot shouldn't care *where* the direction comes from. Before, it asked pygame which
keys are held. Now `GameNode` will work out the direction from the ROS commands and simply pass
it in. This is a good design habit: the `Player` class now knows nothing about keyboards or ROS.

**⚠️ Common mistake:** forgetting to delete one of the `self.read_direction(keys)` lines. Python
only complains when that line runs (`AttributeError: 'Player' object has no attribute
'read_direction'`), so search for `read_direction` and make sure it appears nowhere.

### Step 5.4: Turn Game into a ROS node

**Do:** rename the class and make it set up ROS.

**Type:**

1. Rename `class Game:` to `class GameNode:`.

2. At the **start** of `__init__`, before the `pygame.display.set_mode` line, add:

   ```python
           rospy.init_node("game_node")
           self.user = None                 # the last GameUserMsg received (phase 1)
           self.commands = queue.Queue()    # commands from /keyboard_control, not handled yet
           self.held = {}                   # direction command -> time (s) until it counts as released
           self.score_published = False     # phase 3 publishes the final score only once per round
           self.result_publisher = rospy.Publisher(RESULT_TOPIC, Int64, queue_size=10, latch=True)
           self.user_subscriber = rospy.Subscriber(USER_TOPIC, GameUserMsg, self.user_callback, queue_size=10)
           self.control_subscriber = rospy.Subscriber(CONTROL_TOPIC, String, self.control_callback, queue_size=100)
   ```

3. At the **end** of `__init__` (after `self.state = STATE_WELCOME`), add:

   ```python
           rospy.loginfo("Welcome phase started. Waiting for the player's data on %s.", USER_TOPIC)
   ```

**Why:** `rospy.init_node` must run before any publisher or subscriber is made. game_node listens
to two topics and talks on one, exactly like the diagram at the start of Part I. The result
publisher is latched so `result_game_node` still gets the score if it starts late.

### Step 5.5: The callbacks and the command queue

**Do:** add the two callbacks and a helper that collects commands.

**Type:** add these methods to `GameNode` (a good place is right after `spawn_drone`):

```python
    # ----- ROS callbacks (run in rospy's threads: only store what arrived) -----

    def user_callback(self, msg):
        """/user_information: the player's data from info_user_node."""
        rospy.loginfo("Player data received: name '%s', username '%s', age %d.", msg.name, msg.username, msg.age)
        self.user = msg

    def control_callback(self, msg):
        """/keyboard_control: one command from control_node, handled by the main loop."""
        self.commands.put(msg.data.strip().upper())

    def next_commands(self):
        """The commands that arrived since the last frame, oldest first."""
        commands = []
        while True:
            try:
                commands.append(self.commands.get_nowait())
            except queue.Empty:
                return commands
```

**Why (this is the most important idea in the whole port):** rospy runs callbacks in **their own
threads**, separate from your game loop. pygame is not thread safe, so if a callback moved the
robot or drew something while the main loop was also doing that, you'd get random glitches.

So the callbacks **only store** what arrived. A `queue.Queue` is a thread-safe list: callbacks
`put` commands in, and once per frame the main loop takes them all out with `next_commands()`
and handles them. Everything that touches the game happens in one thread.

### Step 5.6: Turning key presses into "held" directions

**Do:** add the two methods that convert commands into a movement direction.

**Type:** add to `GameNode`:

```python
    def hold(self, command):
        """A direction command: the arrow key is (still) pressed."""
        now = time.monotonic()
        if self.held.get(command, 0.0) > now:            # a repeat of a key that is held
            self.held[command] = now + KEY_REPEAT_HOLD
        else:                                            # a new press: replaces the other keys
            self.held = {command: now + KEY_FIRST_HOLD}

    def held_direction(self):
        """Where the held arrow keys point: length 1, or (0, 0) if none is held."""
        now = time.monotonic()
        direction = pygame.Vector2(0, 0)
        for command, until in self.held.items():
            if until > now:
                direction += DIRECTION_COMMANDS[command]
        if direction.length_squared() > 0:
            direction.normalize_ip()
        return direction
```

**Why:** a terminal tells you when a key is **pressed**, never when it's **released**. When you
hold ↑, the terminal sends one `UP`, waits about half a second (the keyboard's repeat delay), then
sends a fast stream of `UP`s. So:

- After a **new** press, we treat the key as held for 0.6 s (long enough to bridge the repeat
  delay).
- Every **repeat** extends that by 0.15 s.
- When you let go, the repeats stop, and the robot stops 0.15 s later.

`normalize_ip()` makes the direction length 1, so the robot moves at the same speed in every
direction.

**⚠️ Common mistake:** if the robot "keeps going" after you release a key, your `KEY_REPEAT_HOLD`
is too long. If it stutters while you hold a key, `KEY_FIRST_HOLD` is too short for your
keyboard's repeat delay.

### Step 5.7: Split the main loop into three phases

**Do:** replace `run`, `handle_event` and `update` with the phase version.

**Type:**

1. Replace the `run` method with:

   ```python
       def run(self):
           """Main loop: one pass through it is one frame, running the method of the current phase."""
           while self.running and not rospy.is_shutdown():
               dt = min(self.clock.tick(FPS) / 1000, MAX_DT)

               for event in pygame.event.get():
                   self.handle_event(event)

               if self.state == STATE_WELCOME:
                   self.welcome_phase()
               elif self.state in (STATE_PLAYING, STATE_PAUSED):
                   self.game_phase(dt)
               elif self.state == STATE_GAME_OVER:
                   self.final_phase()
               self.draw()
           rospy.loginfo("Game window closed, game_node is shutting down.")
   ```

2. Replace `handle_event` with a much shorter one:

   ```python
       def handle_event(self, event):
           """Window events. The game is controlled through /keyboard_control, so keys here do
           nothing except F11 (fullscreen); closing the window ends the node."""
           if event.type == pygame.QUIT:
               self.running = False
           elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
               try:
                   pygame.display.toggle_fullscreen()
               except pygame.error:
                   pass
   ```

   Note that the old `WINDOWFOCUSLOST` → pause rule is **gone**. You'll be typing in the
   control_node terminal, so the game window is *always* unfocused. With that rule the game would
   pause itself immediately.

3. Find the old `def update(self, dt):` method. Rename it to `update_world`, and **delete** its
   first two lines (`if self.state != STATE_PLAYING:` / `return`). Then change its
   `self.player.update(...)` line to:

   ```python
           self.player.update(dt, self.held_direction(), self.bounds, self.obstacles)
   ```

   Everything below that line in the method stays as it is: it's your game logic.

4. Add a method that starts a round, and the three phases:

   ```python
       def start_round(self):
           """Phase 2 starts: a fresh round."""
           self.reset()
           self.held = {}
           self.score_published = False
           self.state = STATE_PLAYING
           rospy.loginfo("Game phase started.")

       # ----- The three phases -----

       def welcome_phase(self):
           """Phase 1: wait for the player's data, greet them, start the game on any command."""
           for command in self.next_commands():
               if command == "QUIT":
                   self.running = False
               elif self.user is None:
                   rospy.logwarn("Command %s ignored: no player data yet (run info_user_node).", command)
               else:
                   self.start_round()
                   if command in DIRECTION_COMMANDS:        # the first arrow also moves the robot
                       self.hold(command)
                   return

       def game_phase(self, dt):
           """Phase 2: run the game with the commands from /keyboard_control until the last life is lost."""
           for command in self.next_commands():
               if command in DIRECTION_COMMANDS:
                   if self.state == STATE_PLAYING:
                       self.hold(command)
               elif command == "PAUSE":
                   self.state = STATE_PAUSED if self.state == STATE_PLAYING else STATE_PLAYING
                   self.held = {}
                   rospy.loginfo("Game %s.", "paused" if self.state == STATE_PAUSED else "resumed")
               elif command == "DASH" and self.state == STATE_PLAYING:
                   if self.player.dash(self.held_direction()):
                       self.sounds.play("dash")
               elif command == "MAP":
                   self.show_minimap = not self.show_minimap
               elif command == "SOUND":
                   self.sounds.muted = not self.sounds.muted
               elif command == "QUIT":
                   self.running = False
           if self.state == STATE_PLAYING:
               self.update_world(dt)
           if self.state == STATE_GAME_OVER:
               rospy.loginfo("Final phase reached, calculating score.")

       def final_phase(self):
           """Phase 3: publish the final score once, then wait for START (play again) or QUIT."""
           if not self.score_published:
               self.result_publisher.publish(Int64(data=self.score))
               self.score_published = True
               rospy.loginfo("Final score %d published on %s.", self.score, RESULT_TOPIC)
           for command in self.next_commands():
               if command == "START":
                   self.start_round()
                   return
               if command == "QUIT":
                   self.running = False
   ```

**Why:** the assignment asks for the three phases as separate methods and for log messages at
each transition. The structure is a **state machine**: `self.state` says which phase we're in,
and the main loop calls that phase's method once per frame.

- `welcome_phase` refuses to start until `self.user` is set, which is what forces
  `info_user_node` to run first.
- `game_phase` is your old key handling, but reading words (`"PAUSE"`) instead of pygame keys.
  `update_world` (your old game logic) sets `self.state = STATE_GAME_OVER` through `end_round`
  when the last life is lost, which is how we move to phase 3.
- `final_phase` uses `score_published` so the score is sent **once** per round, not 60 times a
  second.

### Step 5.8: Update the screens' text

**Do:** make the welcome and game over screens tell the player what's going on.

**Type:**

1. In `draw_welcome`, after the two title lines (`"ROBO RESCUE"` and `"Battery Run"`), add:

   ```python
           if self.user is None:
               self.draw_text("Waiting for the player's data...", self.heading_font, WHITE, (middle, 300))
               self.draw_text(f"Run info_user_node and answer its questions ({USER_TOPIC})",
                              self.text_font, TEXT_GREY, (middle, 350))
           else:
               self.draw_text(f"Hello, {self.user.name}!", self.heading_font, WHITE, (middle, 300))
               self.draw_text(f"User data received: {self.user.username}, age {self.user.age}",
                              self.text_font, TEXT_GREY, (middle, 350))
   ```

   Move the `"Best score ..."` line down to y = `395` so it doesn't overlap.
   Change the controls line to say `"In the control_node terminal: arrows move    Space: dash    P: pause    M: map    N: sound"`.
   Change the blinking prompt so it only shows when the player is known:

   ```python
           if self.user is not None and pygame.time.get_ticks() // PROMPT_BLINK_PERIOD % 2 == 0:
               self.draw_text("Press any key in control_node to start", self.heading_font, WHITE, (middle, 650))
   ```

2. In `draw_game_over`, under the `"Score ..."` line, add the player and a note that the result
   was sent:

   ```python
           if self.user is not None:
               self.draw_text(f"Username: {self.user.username}  -  Age: {self.user.age}",
                              self.text_font, TEXT_GREY, (middle, 290))
   ```

   and before the "play again" lines:

   ```python
           if self.score_published:
               self.draw_text(f"Result published on {RESULT_TOPIC}", self.text_font, DEPOT_GREEN, (middle, 470))
   ```

   Change the last two texts to `"Enter (in control_node): play again"` and
   `"Q (in control_node) or close this window: exit"`. Shift the y values a little if things
   overlap (the reference uses 235, 290, 330, 380, 420, 470, 560, 605).

3. In `draw_pause`, change `"P or Esc: resume"` to `"P (in the control_node terminal): resume"`.

**Why:** the player now controls the game from a different window, so the screens must say so.
Showing the username on screen is also great proof in your video that the message arrived.

### Step 5.9: The new main()

**Type:** replace `main()` at the bottom with:

```python
def main():
    pygame.mixer.pre_init(SAMPLE_RATE, -16, 1, 512)   # small buffer: sounds play without delay
    pygame.init()
    try:
        GameNode().run()
    except rospy.ROSInterruptException:
        pass
    finally:
        pygame.quit()
```

**Why:** `finally` makes sure the window closes properly even if ROS shuts down mid-game.

### Step 5.10: Check that nothing old is left

**Type:**

```bash
cd ~/projects/RP_Mazelanik_25/catkin_ws/src/robot_info/scripts
grep -n "read_direction\|get_pressed\|Game()\|WINDOWFOCUSLOST" game_node.py
python3 -m py_compile game_node.py && echo OK
```

**✅ You should see:** `grep` prints **nothing**, and then `OK`.

**⚠️ If it doesn't work:** `py_compile` points to the line with a syntax or indentation error. In a
file this big, indentation is the usual culprit: methods inside a class use 4 spaces, their
contents 8.

**Commit checkpoint:**

```bash
cd ~/projects/RP_Mazelanik_25
git add catkin_ws/src/robot_info/scripts/game_node.py
git commit -m "feat(ros1): turn the game into game_node with three phases"
git show --stat HEAD      # only game_node.py, and only the ROS changes
```

---

## Episode 6: Play the whole thing and commit Part I

### Step 6.1: Register the scripts in CMakeLists.txt

**Type:** at the end of `catkin_ws/src/robot_info/CMakeLists.txt`, add:

```cmake
# Install the Python nodes (only needed for `catkin_make install`; rosrun uses the scripts directly)
catkin_install_python(PROGRAMS
  scripts/info_user_node.py
  scripts/game_node.py
  scripts/control_node.py
  scripts/result_game_node.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
```

**Why:** it's the standard way to declare Python nodes in a catkin package. `rosrun` works
without it in the development workspace, but a proper package lists them.

### Step 6.2: Rebuild

```bash
cd ~/projects/RP_Mazelanik_25/catkin_ws
catkin_make
source devel/setup.bash
```

### Step 6.3: Run the four nodes by hand

Open **five** terminals. In each: `distrobox enter ros`, then the two `source` lines from
Step 0.5. Start them **in this order**:

| Terminal | Command | What it does |
|---|---|---|
| 1 | `roscore` | the ROS master |
| 2 | `rosrun robot_info game_node.py` | opens the game window ("Waiting for the player's data...") |
| 3 | `rosrun robot_info result_game_node.py` | waits for the result |
| 4 | `rosrun robot_info control_node.py` | your keyboard |
| 5 | `rosrun robot_info info_user_node.py` | asks for name, username, age |

**✅ You should see:**

1. After answering in terminal 5, the game window shows **Hello, <your name>!**, and terminal 2
   logs `Player data received...`.
2. Click terminal 4 and press any key: terminal 2 logs `Game phase started.`, and you play with
   the arrows.
3. Lose your last life: terminal 2 logs `Final phase reached, calculating score.` and
   `Final score N published on /result_information.`, and terminal 3 prints the GAME OVER box
   with your username and score.
4. Press Enter in terminal 4 to play again, or Q to quit.

### Step 6.4: Look at it with the ROS tools

While it runs, in a sixth terminal:

```bash
rosnode list
rostopic list
rostopic info /keyboard_control
rqt_graph
```

**✅ You should see:** the four nodes, the three topics, and in `rqt_graph` the same arrows as
the diagram at the top of Part I. Take a screenshot of `rqt_graph` for your video or README.

**⚠️ If it doesn't work:**

- Robot doesn't move: the control_node terminal must be the focused window, not the game window.
- "Command UP ignored: no player data yet": run `info_user_node` and finish its questions.
- No sound / ALSA errors in a distrobox: harmless; press N to mute.
- The game window doesn't open: `echo $DISPLAY` must print something like `:0`. Enter the
  distrobox from a terminal on your desktop, not over SSH.

### Step 6.5: Commit Part I

```bash
cd ~/projects/RP_Mazelanik_25
git status                    # build/ and devel/ must NOT appear (they're in .gitignore)
git add catkin_ws/src
git commit -m "feat(ros1): install the four game nodes (final assignment part I)"
git push -u origin my-ros-game
```

🎉 **Part I is done.** Compare with the reference to see how close you got:

```bash
git diff origin/ros-part1 --stat -- catkin_ws/src
```

---

# Part II

Part II adds two-way communication (services), configuration (parameters), a one-command start
(launch file) and a ROS2 side.

---

## Episode 7: Two service files

A **topic** is one-way and continuous ("here's a message, whoever's listening"). A **service** is
a request and a reply, like a function call between nodes. We need two:

- `/user_score`: result_game_node asks "how did *jakub* do?" and game_node answers with a
  percentage.
- `/difficulty`: info_user_node says "set it to *hard*" and game_node answers "OK" or "no".

### Step 7.1: Write the .srv files

**Type:** create `catkin_ws/src/robotinfo_msgs/srv/GetUserScore.srv`:

```
string username
---
int64 score
```

and `catkin_ws/src/robotinfo_msgs/srv/SetGameDifficulty.srv`:

```
string change_difficulty
---
bool success
```

**Why:** everything above `---` is the **request**, everything below is the **response**. ROS
generates three Python classes from each file, for example `GetUserScore`,
`GetUserScoreRequest` and `GetUserScoreResponse`.

### Step 7.2: Register them and build

**Type:** in `catkin_ws/src/robotinfo_msgs/CMakeLists.txt`:

```cmake
add_service_files(
  FILES
  GetLocation.srv
  GetUserScore.srv
  SetGameDifficulty.srv
)
```

```bash
cd ~/projects/RP_Mazelanik_25/catkin_ws
catkin_make && source devel/setup.bash
rossrv show robotinfo_msgs/GetUserScore
rossrv show robotinfo_msgs/SetGameDifficulty
```

**✅ You should see:** each prints its request, `---`, and its response.

**Commit checkpoint:** `feat(ros1): add GetUserScore and SetGameDifficulty services`.

---

## Episode 8: The /user_score service

### Step 8.1: The server in game_node

**Do:** game_node remembers each user's final score and answers `/user_score`.

**Type:** in `game_node.py`:

1. Extend the imports:

   ```python
   from robotinfo_msgs.srv import (GetUserScore, GetUserScoreResponse,
                                   SetGameDifficulty, SetGameDifficultyResponse)
   ```

2. Add constants next to the topic names:

   ```python
   SCORE_SERVICE = "/user_score"            # GetUserScore: result_game_node asks for a user's score (%)
   DIFFICULTY_SERVICE = "/difficulty"       # SetGameDifficulty: info_user_node sets the difficulty
   UNKNOWN_USER_SCORE = -1                  # /user_score answer for a user without a finished round
   ```

3. In `__init__`, right after `self.score_published = False`, add:

   ```python
           self.final_scores = {}           # username -> final score of their last round (for /user_score)
   ```

   and **before** the `self.result_publisher = ...` line:

   ```python
           self.score_service = rospy.Service(SCORE_SERVICE, GetUserScore, self.handle_user_score)
   ```

4. Add the handler method (next to the callbacks):

   ```python
       def handle_user_score(self, req):
           """/user_score: the last final score of req.username as a % of the best score (rounded),
           or UNKNOWN_USER_SCORE (-1) if that user hasn't finished a round yet."""
           score = self.final_scores.get(req.username)
           if score is None:
               rospy.logwarn("/user_score: no finished round for user '%s'.", req.username)
               return GetUserScoreResponse(score=UNKNOWN_USER_SCORE)
           percent = round(100 * score / self.best_score) if self.best_score > 0 else 0
           rospy.loginfo("/user_score: '%s' scored %d, %d%% of the best score %d.",
                         req.username, score, percent, self.best_score)
           return GetUserScoreResponse(score=percent)
   ```

5. In `final_phase`, inside `if not self.score_published:`, add as the first lines:

   ```python
               if self.user is not None:
                   self.final_scores[self.user.username] = self.score
   ```

**Why:** `rospy.Service(name, type, handler)` registers a service. When someone calls it, rospy
runs the handler (in its own thread, like a callback) with the request, and sends back whatever
the handler returns. The `if self.best_score > 0` avoids dividing by zero on a first game with
0 points. `-1` is a clear "I don't know this user" answer.

**✅ You should see:** run roscore, game_node, info_user_node, control_node and play one round.
Then:

```bash
rosservice list | grep user_score
rosservice call /user_score "username: 'jakub'"
rosservice call /user_score "username: 'nobody'"
```

gives `score: 100` (or another percentage) for your username and `score: -1` for `nobody`.

### Step 8.2: The client in result_game_node

**Type:** in `result_game_node.py`:

1. Add the import and constants:

   ```python
   from robotinfo_msgs.srv import GetUserScore

   SCORE_SERVICE = "/user_score"
   SERVICE_TIMEOUT = 5.0            # seconds to wait for game_node's /user_score service
   ```

2. In `__init__`, after `self.__user = None`:

   ```python
           self.__score_client = rospy.ServiceProxy(SCORE_SERVICE, GetUserScore)
   ```

3. At the end of `result_callback`:

   ```python
           if self.__user is not None:
               self.show_percentage(self.__user.username)
   ```

4. And the new method:

   ```python
       def show_percentage(self, username):
           """Ask /user_score for the user's score as a % of the best score, and print it."""
           try:
               self.__score_client.wait_for_service(timeout=SERVICE_TIMEOUT)
               percent = self.__score_client(username).score
           except (rospy.ROSException, rospy.ServiceException) as error:
               rospy.logerr("/user_score call failed: %s", error)
               return
           if percent < 0:
               print("  /user_score: no finished round for '{}'.".format(username), flush=True)
           else:
               print("  /user_score: {} reached {}% of the best score.\n".format(username, percent), flush=True)
   ```

**Why:** a `ServiceProxy` is the client side. Calling it like a function sends the request and
waits for the response. `wait_for_service` with a timeout plus the `try/except` means the node
prints a clear error instead of crashing if game_node isn't running.

**⚠️ Common mistake (timing):** game_node stores the score in `final_phase` *before* it publishes
it. That order matters: when result_game_node receives the score and immediately asks
`/user_score`, the score is already stored. If you swap those lines you'd sometimes get `-1`.

**✅ You should see:** after a round, result_game_node prints the GAME OVER box followed by
`/user_score: jakub reached 100% of the best score.`

**Commit checkpoint:** `feat(ros1): add the /user_score service`.

---

## Episode 9: The /difficulty service

### Step 9.1: Difficulty levels in the game

**Type:** in `game_node.py`:

1. Next to `POINTS_PER_LEVEL`, add:

   ```python
   # /difficulty: drones at the start of a round, and how fast they are (x the normal speed)
   DIFFICULTIES = {"easy": {"drones": 6, "speed": 0.85},
                   "medium": {"drones": DRONE_START_COUNT, "speed": 1.0},
                   "hard": {"drones": 14, "speed": 1.15}}
   DEFAULT_DIFFICULTY = "medium"
   ```

2. In the `Drone` class, give it a speed factor:

   ```python
       def __init__(self, x, y, level=1, speed_factor=1.0):
           self.speed_factor = speed_factor # from the difficulty
           ...                              # (the rest of __init__ stays the same)
   ```

   and in `Drone.set_level` change the `factor` line to:

   ```python
           factor = LEVEL_SPEED_FACTOR ** (level - 1) * self.speed_factor
   ```

3. In `GameNode.spawn_drone`, change the last line to:

   ```python
           return Drone(spot.x, spot.y, self.level, DIFFICULTIES[self.difficulty]["speed"])
   ```

4. In `GameNode.reset`, change the drones line to:

   ```python
           self.drones = [self.spawn_drone() for _ in range(DIFFICULTIES[self.difficulty]["drones"])]
   ```

**Why:** keeping all difficulty numbers in one table means changing "hard" is a one-line edit.
`speed_factor` must be set **before** `set_level` is called inside `Drone.__init__`, which is why
it goes on the first line.

### Step 9.2: The server, protected by a lock

**Type:**

1. Add `import threading` to the imports.

2. In `__init__`, next to `self.final_scores = {}`:

   ```python
           self.lock = threading.Lock()     # /difficulty (a service thread) vs. the phase changes (main loop)
           self.difficulty = DEFAULT_DIFFICULTY
   ```

   and next to the score service:

   ```python
           self.difficulty_service = rospy.Service(DIFFICULTY_SERVICE, SetGameDifficulty, self.handle_difficulty)
   ```

   ⚠️ `self.difficulty` must be set **before** `self.reset()` is called later in `__init__`,
   because `reset` now reads it.

3. Add the handler:

   ```python
       def handle_difficulty(self, req):
           """/difficulty: change the difficulty to easy, medium or hard; only allowed in phase1."""
           level = req.change_difficulty.strip().lower()
           with self.lock:
               if self.state != STATE_WELCOME:
                   rospy.logwarn("/difficulty '%s' refused: the game is not on the welcome screen.", level)
                   return SetGameDifficultyResponse(success=False)
               if level not in DIFFICULTIES:
                   rospy.logwarn("/difficulty '%s' refused: use easy, medium or hard.", level)
                   return SetGameDifficultyResponse(success=False)
               self.difficulty = level
           rospy.loginfo("Difficulty set to %s.", level)
           return SetGameDifficultyResponse(success=True)
   ```

4. Wrap the body of `start_round` in the same lock:

   ```python
       def start_round(self):
           """Phase 2 starts: a fresh round."""
           with self.lock:                  # /difficulty can't change it while the round is set up
               self.reset()
               self.held = {}
               self.score_published = False
               self.state = STATE_PLAYING
           rospy.loginfo("Game phase started (%s).", self.difficulty)
   ```

**Why the lock:** the service handler runs in a rospy thread, while `start_round` runs in the
main loop. Without the lock this could happen: the handler checks "we're on the welcome screen,
OK", then the main loop starts the round with the old difficulty, then the handler changes the
difficulty mid-game. `with self.lock:` makes "check and change" and "set up the round" happen one
at a time, never interleaved.

**✅ You should see:** with game_node on the welcome screen:

```bash
rosservice call /difficulty "change_difficulty: 'hard'"     # success: True
rosservice call /difficulty "change_difficulty: 'banana'"   # success: False
```

Start a round, then call it again: `success: False` and game_node logs *refused*.

### Step 9.3: The client in info_user_node

**Type:** in `info_user_node.py`:

1. Imports and constants:

   ```python
   from robotinfo_msgs.srv import SetGameDifficulty

   DIFFICULTY_SERVICE = "/difficulty"
   DIFFICULTIES = ("easy", "medium", "hard")
   DEFAULT_DIFFICULTY = "medium"
   SERVICE_TIMEOUT = 10.0           # seconds to wait for game_node's /difficulty service
   ```

2. In `__init__`:

   ```python
           self.__difficulty = DEFAULT_DIFFICULTY
           self.__difficulty_client = rospy.ServiceProxy(DIFFICULTY_SERVICE, SetGameDifficulty)
   ```

3. A question method like the others:

   ```python
       @staticmethod
       def ask_difficulty(question):
           """Ask until the answer is easy, medium or hard (just Enter = medium)."""
           while not rospy.is_shutdown():
               answer = input(question).strip().lower() or DEFAULT_DIFFICULTY
               if answer in DIFFICULTIES:
                   return answer
               print("  Please type easy, medium or hard.")
           raise rospy.ROSInterruptException("shutting down")
   ```

   and call it at the end of `request_user_info`, before the `rospy.loginfo`:

   ```python
           self.__difficulty = self.ask_difficulty("Difficulty (easy / medium / hard) [medium]: ")
   ```

4. The call:

   ```python
       def send_difficulty(self):
           """Call /difficulty with the chosen level and report game_node's answer."""
           try:
               self.__difficulty_client.wait_for_service(timeout=SERVICE_TIMEOUT)
               response = self.__difficulty_client(self.__difficulty)
           except (rospy.ROSException, rospy.ServiceException) as error:
               rospy.logerr("Could not set the difficulty (is game_node running?): %s", error)
               return
           if response.success:
               rospy.loginfo("Difficulty set to %s.", self.__difficulty)
           else:
               rospy.logwarn("game_node refused difficulty %s: it can only change on the welcome screen.",
                             self.__difficulty)
   ```

5. In `main`, call `self.send_difficulty()` **between** `request_user_info()` and
   `publish_user_info()`.

**Why the order in main:** the difficulty is sent *before* the player data. Once the data
arrives the player can start the game, and after that the difficulty would be refused.

**✅ You should see:** choose `hard` in info_user_node; game_node logs `Difficulty set to hard.`,
and when you start, `Game phase started (hard).` with more, faster drones.

**Commit checkpoint:** `feat(ros1): add the /difficulty service`.

---

## Episode 10: Three parameters on game_node

| Parameter | Type | Meaning |
|---|---|---|
| `~user_name` | string | the username received |
| `~change_player_color` | int | 1 red, 2 purple, 3 blue; can change while playing |
| `~screen_param` | string | `phase1`, `phase2` or `phase3` |

The `~` means **private**: the full name becomes `/game_node/user_name`, so it clearly belongs to
this node.

### Step 10.1: Constants and colours

**Type:** in `game_node.py`, next to the service names:

```python
PARAM_USER_NAME = "~user_name"
PARAM_PLAYER_COLOR = "~change_player_color"
PARAM_SCREEN = "~screen_param"
PARAM_CHECK_PERIOD = 0.5                 # seconds between checks of ~change_player_color
# The three phases of the assignment (the value of ~screen_param)
PHASE_OF_STATE = {STATE_WELCOME: "phase1", STATE_PLAYING: "phase2",
                  STATE_PAUSED: "phase2", STATE_GAME_OVER: "phase3"}
```

and next to `PURPLE_LIGHT`:

```python
# ~change_player_color: value -> (body, trim) of the robot
PLAYER_COLOURS = {1: ((205, 30, 50), (255, 130, 140)),     # red
                  2: (PURPLE, PURPLE_LIGHT),                # purple (the default)
                  3: ((30, 80, 220), (120, 170, 255))}      # blue
PLAYER_COLOUR_NAMES = {1: "red", 2: "purple", 3: "blue"}
DEFAULT_PLAYER_COLOUR = 2
```

### Step 10.2: Let the robot change colour

**Type:** in the `Player` class:

1. At the end of `__init__`:

   ```python
           self.colour, self.trim = PURPLE, PURPLE_LIGHT   # body and outline (~change_player_color)
   ```

2. A new method:

   ```python
       def set_colour(self, value):
           """Use the colours of a ~change_player_color value (1 red, 2 purple, 3 blue)."""
           self.colour, self.trim = PLAYER_COLOURS[value]
   ```

3. In `Player.draw`, replace every `PURPLE_LIGHT` with `self.trim` and every `PURPLE` with
   `self.colour`.

4. Do the same in `GameNode` where the HUD draws the robot's colour: the lives boxes in `draw_hud`,
   `draw_dash_meter`, `draw_minimap` (the robot's dot) and `robot_hurt` (the sparks). Use
   `self.player.colour` / `self.player.trim` there.

**Tip:** `grep -n "PURPLE" game_node.py` lists every place. After this step, `PURPLE` should only
appear in the constants and on the welcome screen's title.

### Step 10.3: Create, read and update the parameters

**Type:** in `GameNode.__init__`, right after `self.difficulty = DEFAULT_DIFFICULTY`, add:

```python
        self.state = STATE_WELCOME

        # Parameters: keep a value set beforehand (e.g. by the launch file), else create it.
        rospy.set_param(PARAM_USER_NAME, rospy.get_param(PARAM_USER_NAME, ""))
        self.player_colour = DEFAULT_PLAYER_COLOUR
        self.read_player_colour()
        rospy.set_param(PARAM_PLAYER_COLOR, self.player_colour)
        rospy.set_param(PARAM_SCREEN, PHASE_OF_STATE[STATE_WELCOME])
        self.param_timer = rospy.Timer(rospy.Duration(PARAM_CHECK_PERIOD), lambda event: self.read_player_colour())
```

Add these methods:

```python
    def read_player_colour(self):
        """Apply ~change_player_color if it holds a valid value (called every PARAM_CHECK_PERIOD s)."""
        value = rospy.get_param(PARAM_PLAYER_COLOR, self.player_colour)
        if value == self.player_colour:
            return
        if value not in PLAYER_COLOURS:
            rospy.logwarn_throttle(10, "change_player_color must be 1 (red), 2 (purple) or 3 (blue), not %r." % (value,))
            return
        self.player_colour = value
        if hasattr(self, "player"):
            self.player.set_colour(value)
        rospy.loginfo("Player colour changed to %s.", PLAYER_COLOUR_NAMES[value])

    def set_state(self, state):
        """Switch the game state and keep ~screen_param on the matching phase."""
        self.state = state
        rospy.set_param(PARAM_SCREEN, PHASE_OF_STATE[state])
```

Then:

1. In `user_callback`, add: `rospy.set_param(PARAM_USER_NAME, msg.username)`.
2. In `reset`, after the drones line: `self.player.set_colour(self.player_colour)`.
3. Replace **every** `self.state = SOMETHING` in `GameNode` with `self.set_state(SOMETHING)`:
   the one at the end of `__init__`, in `start_round`, and the PAUSE toggle in `game_phase`.
4. `end_round` still does `self.state = STATE_GAME_OVER` directly (it's part of the old game
   logic). So in `game_phase`, inside `if self.state == STATE_GAME_OVER:`, add
   `self.set_state(STATE_GAME_OVER)` to update the parameter too.
5. In `draw`, just before `pygame.display.flip()`, show the phase on screen:

   ```python
           self.draw_text(f"{PHASE_OF_STATE[self.state]}  -  {self.difficulty}", self.text_font, TEXT_GREY,
                          (16, SCREEN_HEIGHT - 22), anchor="midleft")
   ```

**Why:**

- `rospy.get_param(name, default)` reads a parameter, or returns the default if nobody set it.
  Reading first and then setting means a value from the launch file (Episode 11) **wins** over our
  default.
- Parameters are **not** pushed to a node when they change. To react to
  `rosparam set ... change_player_color 3` while playing, we **poll**: a `rospy.Timer` re-reads
  it twice a second.
- `hasattr(self, "player")` is needed because the timer can fire before `reset()` has created
  the player.
- `set_state` keeps `~screen_param` in sync automatically, so you can't forget to update it.

**✅ You should see:** with the game running:

```bash
rosparam list /game_node
rosparam get /game_node/screen_param          # phase1, then phase2 while playing, phase3 at game over
rosparam get /game_node/user_name             # your username, after info_user_node
rosparam set /game_node/change_player_color 1 # the robot turns red within half a second
rosparam set /game_node/change_player_color 7 # a warning in game_node's log, nothing changes
```

**Commit checkpoint:** `feat(ros1): add the three game_node parameters`.

---

## Episode 11: The launch file

Five terminals is a lot. A launch file starts everything with one command.

### Step 11.1: Write it

**Type:** create `catkin_ws/src/robot_info/launch/robot_info.launch`:

```xml
<?xml version="1.0"?>
<!--
  Robo Rescue: the complete game in ROS1.
    roslaunch robot_info robot_info.launch
-->
<launch>
  <!-- ~change_player_color: 1 red, 2 purple, 3 blue -->
  <arg name="player_color" default="2"/>
  <!-- Program that opens a terminal and runs the rest of the line in it -->
  <arg name="terminal" default="xterm -fa Monospace -fs 12 -geometry 90x24 -e"/>

  <node pkg="robot_info" type="game_node.py" name="game_node" output="screen" required="true">
    <param name="change_player_color" type="int" value="$(arg player_color)"/>
  </node>

  <node pkg="robot_info" type="result_game_node.py" name="result_game_node" output="screen"/>

  <node pkg="robot_info" type="info_user_node.py" name="info_user_node"
        launch-prefix="$(arg terminal)"/>

  <node pkg="robot_info" type="control_node.py" name="control_node"
        launch-prefix="$(arg terminal)"/>
</launch>
```

**Why, line by line:**

- `<arg>` is a setting you can change from the command line (`player_color:=3`).
- `<param>` **inside** a `<node>` becomes that node's private parameter, so this sets
  `/game_node/change_player_color` before game_node starts. That's why Step 10.3 reads the
  parameter before setting it.
- `output="screen"` prints the node's output in the launch terminal (otherwise it goes to a log
  file).
- `required="true"` on game_node: closing the game window stops the whole launch.
- `launch-prefix`: `info_user_node` and `control_node` read the keyboard, but `roslaunch` doesn't
  give nodes a keyboard. Putting `xterm -e` in front opens each one in its own terminal window.

**✅ You should see:**

```bash
roslaunch robot_info robot_info.launch
```

starts a roscore (if none is running), the game window and two xterm windows. Answer in the
info_user_node xterm, click the control_node xterm, play. The GAME OVER box and the
`/user_score` line appear in the launch terminal.

Try the option too: `roslaunch robot_info robot_info.launch player_color:=3` starts with a blue
robot.

**⚠️ If it doesn't work:**

- `xterm: not found`: install it (Step 0.2), or use your terminal app:
  `roslaunch robot_info robot_info.launch terminal:="gnome-terminal --wait --"`.
- The xterm windows open and close immediately: there's an error in that node. Run it with
  `rosrun` in a normal terminal to read the error.
- `roslaunch` can't find the file: launch files are found through the package, so the folder must
  be exactly `robot_info/launch/`, and the terminal must be sourced.

**Commit checkpoint:** `feat(ros1): add robot_info.launch`.

---

## Episode 12: The ROS2 package robot_info2

ROS2 is a separate system with its own workspace, build tool (`colcon`) and Python library
(`rclpy`). We make a small ROS2 node that will listen to `/keyboard_control`.

### Step 12.1: A clean ROS2 terminal

**Type:** open a **new** terminal, `distrobox enter ros`, and source **only** Foxy:

```bash
source /opt/ros/foxy/setup.bash
```

**Why:** never source ROS1 and ROS2 in the same terminal (except for the bridge in Episode 13).
Mixing them causes very confusing errors.

### Step 12.2: Create the package

**Type:**

```bash
mkdir -p ~/projects/RP_Mazelanik_25/ros2_ws/src
cd ~/projects/RP_Mazelanik_25/ros2_ws/src
ros2 pkg create --build-type ament_python robot_info2 --dependencies rclpy std_msgs
```

**✅ You should see:** a `robot_info2` folder containing `package.xml`, `setup.py`, `setup.cfg`,
`resource/robot_info2`, an empty `robot_info2/__init__.py` and a `test/` folder.

**Why:** `ros2 pkg create` writes all the boilerplate for you. `ament_python` means it's a pure
Python package.

### Step 12.3: Write the node

**Type:** create `ros2_ws/src/robot_info2/robot_info2/robot_info2_node.py`:

```python
#!/usr/bin/env python3
"""robot_info2_node: ROS2 listener for the game's keyboard commands.

control_node (ROS1) publishes std_msgs/String commands on /keyboard_control. ros1_bridge
copies them into ROS2, where this node receives and logs them, and counts each command.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String

CONTROL_TOPIC = '/keyboard_control'


class RobotInfo2Node(Node):
    """Subscribes to /keyboard_control and logs every command that arrives from ROS1."""

    def __init__(self):
        super().__init__('robot_info2_node')
        self.__counts = {}
        self.__subscription = self.create_subscription(
            String, CONTROL_TOPIC, self.listener_callback, 10)
        self.get_logger().info(
            'Listening on %s (bridged from ROS1 by ros1_bridge)...' % CONTROL_TOPIC)

    def listener_callback(self, msg):
        self.__counts[msg.data] = self.__counts.get(msg.data, 0) + 1
        self.get_logger().info(
            'Received command "%s" (%d so far)' % (msg.data, self.__counts[msg.data]))


def main(args=None):
    rclpy.init(args=args)
    node = RobotInfo2Node()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
```

**Why (compare with ROS1):**

| ROS1 (rospy) | ROS2 (rclpy) |
|---|---|
| `rospy.init_node("x")` | `rclpy.init()` + a class that inherits `Node` with `super().__init__('x')` |
| `rospy.Subscriber(topic, type, cb)` | `self.create_subscription(type, topic, cb, 10)` (note the order!) |
| `rospy.loginfo(...)` | `self.get_logger().info(...)` |
| `rospy.spin()` | `rclpy.spin(node)` |

The `10` is the queue depth (the QoS history), like `queue_size` in ROS1.

### Step 12.4: Register the executable in setup.py

**Type:** in `ros2_ws/src/robot_info2/setup.py`, fill in `entry_points`:

```python
    entry_points={
        'console_scripts': [
            'robot_info2_node = robot_info2.robot_info2_node:main',
        ],
    },
```

While you're there, fill in `maintainer`, `maintainer_email`, `description` and `license` in
both `setup.py` and `package.xml` (the generated `TODO` values).

**Why:** in ROS2 Python packages, `ros2 run` doesn't look for script files; it looks for these
**entry points**. The line means "an executable called `robot_info2_node` that runs the `main()`
function in `robot_info2/robot_info2_node.py`".

### Step 12.5: Build and run

**Type:**

```bash
cd ~/projects/RP_Mazelanik_25/ros2_ws
colcon build
source install/setup.bash
ros2 run robot_info2 robot_info2_node
```

**✅ You should see:** `Listening on /keyboard_control (bridged from ROS1 by ros1_bridge)...`.
Test it without ROS1, in another Foxy terminal:

```bash
ros2 topic pub --once /keyboard_control std_msgs/msg/String "{data: UP}"
```

and the node logs `Received command "UP" (1 so far)`.

**⚠️ If it doesn't work:**

- `No executable found`: the `entry_points` line is wrong, or you didn't
  `source install/setup.bash` after building.
- Make sure `build/`, `install/` and `log/` don't get committed. Create
  `ros2_ws/.gitignore` with:

  ```
  build/
  install/
  log/
  ```

**Commit checkpoint:** `git add ros2_ws` and commit `feat(ros2): add robot_info2 listener`.

---

## Episode 13: ros1_bridge

The bridge is a program that is connected to **both** ROS1 and ROS2 and copies messages between
them.

```
 ROS1                                                        ROS2
 control_node ── /keyboard_control ──► ros1_bridge ── /keyboard_control ──► robot_info2_node
```

### Step 13.1: Start the ROS1 game

**Type:** in a ROS1 terminal:

```bash
roslaunch robot_info robot_info.launch
```

### Step 13.2: Start the bridge (the one terminal where both are sourced)

**Type:** in a new terminal (`distrobox enter ros`), **in this order**:

```bash
source /opt/ros/noetic/setup.bash
source /opt/ros/foxy/setup.bash
export ROS_MASTER_URI=http://localhost:11311
ros2 run ros1_bridge dynamic_bridge --bridge-all-1to2-topics
```

**Why:**

- The bridge needs ROS1 **and** ROS2 libraries, so this is the only terminal where you source
  both, ROS1 first. (You'll see a warning about `ROS_DISTRO` being overwritten. That's expected.)
- `ROS_MASTER_URI` tells the bridge where the ROS1 master (roscore) is.
- `dynamic_bridge` creates bridges automatically for topics that exist on both sides.
  `--bridge-all-1to2-topics` bridges every ROS1 topic to ROS2 even before a ROS2 subscriber
  exists.

### Step 13.3: Start the ROS2 listener

**Type:** in a Foxy-only terminal:

```bash
source /opt/ros/foxy/setup.bash
source ~/projects/RP_Mazelanik_25/ros2_ws/install/setup.bash
ros2 run robot_info2 robot_info2_node
```

**✅ You should see:** press keys in the control_node xterm. The bridge logs
`Passing message from ROS 1 std_msgs/String to ROS 2 std_msgs/msg/String` on the first one,
and robot_info2_node logs every command: `Received command "UP" (1 so far)` and so on. You can
also check with `ros2 topic echo /keyboard_control`.

**⚠️ If it doesn't work:**

- Bridge prints `failed to contact master`: roscore isn't running, or `ROS_MASTER_URI` isn't
  exported in the bridge terminal.
- Nothing reaches ROS2: the bridge terminal must have **both** sourced, ROS1 first.
- `/user_information` isn't bridged: that's expected. The installed bridge only knows standard
  message types, and `GameUserMsg` is your own. Bridging custom messages needs the bridge built
  from source (that's the optional +1 point extra in the brief).

---

## Episode 14: Record a rosbag

A rosbag records messages from topics into a file, so you can replay them later.

### Step 14.1: Record

**Type:** with the game, bridge and listener running, in another Foxy-only terminal:

```bash
source /opt/ros/foxy/setup.bash
mkdir -p ~/projects/RP_Mazelanik_25/ros2_ws/bags
cd ~/projects/RP_Mazelanik_25/ros2_ws/bags
ros2 bag record -o robot_info2.bag /keyboard_control
```

Now play for a few seconds (press START, some arrows, Space, P, M...). Then stop recording with
Ctrl+C.

**Why:** `-o` names the output folder. We record from the **ROS2** side, which proves the
messages really crossed the bridge.

**✅ You should see:** a folder `robot_info2.bag/` with `metadata.yaml` and a `.db3` file. Then:

```bash
ros2 bag info robot_info2.bag
```

shows `Topic: /keyboard_control | Type: std_msgs/msg/String | Count: N` with N > 0.

### Step 14.2: Replay

**Type:** stop the ROS1 side and the bridge. Keep `robot_info2_node` running and:

```bash
ros2 bag play robot_info2.bag
```

**✅ You should see:** robot_info2_node logs the same commands again, in the same rhythm, without
any ROS1 running. Great moment for the video.

**⚠️ If it doesn't work:** `Output folder already exists`: `ros2 bag record` won't overwrite.
Delete the old folder (`rm -r robot_info2.bag`) or pick another name.

**Commit checkpoint:**

```bash
cd ~/projects/RP_Mazelanik_25
git add ros2_ws/bags
git commit -m "feat(ros2): record /keyboard_control through ros1_bridge"
```

---

## Episode 15: README, commit and push

### Step 15.1: Write the README

**Do:** update the top-level `README.md` on your branch. Write it yourself. It should cover:

1. What the project is (the game as ROS nodes, Part I and Part II).
2. The folder layout (`catkin_ws/src/robot_info`, `robotinfo_msgs`, `ros2_ws/src/robot_info2`,
   the bag).
3. Install (Noetic, Foxy, pygame, xterm, ros1_bridge).
4. Build (`catkin_make`, `colcon build`, the `source` lines).
5. Run: the launch file, and each node by hand.
6. The controls table.
7. The topics diagram and table, the services table, the parameters table.
8. The bridge and rosbag commands.

**Why write it yourself:** it's the best test of whether you understand each piece, and it's
practically the script for your video. If you get stuck,
`git show origin/ros-part2:README.md` is the reference.

### Step 15.2: Final check and push

**Type:**

```bash
cd ~/projects/RP_Mazelanik_25
git status                         # no build/, devel/, install/, log/, __pycache__
git add README.md
git commit -m "docs: README for the ROS final assignment"
git push
git log --oneline ROS..HEAD        # every commit you made on this branch
```

**✅ You should see:** your commits, one per episode, telling the story of the build.

Finally, compare your whole branch with the reference:

```bash
git diff --stat origin/ros-part2 -- catkin_ws ros2_ws
```

Small differences (comments, y positions, wording) are fine. Anything big is worth a look with
`git diff origin/ros-part2 -- <file>`.

🎉 **Done.** You've built both parts yourself.

---

## Troubleshooting cheat sheet

| Symptom | Likely cause | Fix |
|---|---|---|
| `Couldn't find executable named x.py` | not executable | `chmod +x` the script |
| `ImportError ... robotinfo_msgs` | not built or not sourced | `catkin_make`, then `source devel/setup.bash` |
| `rospack find robot_info` points to `~/catkin_ws` | wrong workspace sourced | fresh terminal, source only this repo's workspace |
| `Unable to register with master` | no roscore | start `roscore` (or use `roslaunch`) |
| Robot doesn't move | control_node terminal isn't focused | click the control_node window |
| "Command ... ignored: no player data yet" | info_user_node hasn't published | run it and answer all questions |
| Robot keeps moving after releasing a key | hold times too long | lower `KEY_REPEAT_HOLD` |
| `/user_score` returns -1 | no finished round for that username | play a round to the end first |
| `/difficulty` returns False | the game already started, or a typo | only works on the welcome screen with easy/medium/hard |
| xterm windows close instantly | the node crashed | run it with `rosrun` to read the error |
| Terminal acts weird after control_node crashed | cbreak mode left on | type `reset` + Enter |
| ROS2 `No executable found` | `entry_points` wrong or not sourced | fix `setup.py`, `colcon build`, `source install/setup.bash` |
| Bridge passes nothing | ROS1 + ROS2 not both sourced, or no `ROS_MASTER_URI` | follow Step 13.2 exactly |
| `ros2 bag record` fails: folder exists | old bag in the way | delete it or use another name |
| Weird errors in a ROS2 terminal | ROS1 sourced there too | open a fresh terminal, source only Foxy |

### Handy commands

```bash
# ROS1
rosnode list / rosnode info /game_node
rostopic list / rostopic echo /keyboard_control / rostopic info /user_information
rosservice list / rosservice call /user_score "username: 'jakub'"
rosparam list /game_node / rosparam get /game_node/screen_param
rqt_graph

# ROS2
ros2 node list
ros2 topic list / ros2 topic echo /keyboard_control
ros2 bag info <bag> / ros2 bag play <bag>
```
