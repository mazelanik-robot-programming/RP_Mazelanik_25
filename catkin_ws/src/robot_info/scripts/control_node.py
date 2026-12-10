#!/usr/bin/env python3
"""control_node: reads the keyboard and publishes movement commands for game_node.

This node is only responsible for keyboard input. It reads the keys pressed in its own terminal
(no Enter needed) and publishes one std_msgs/String per key press on /keyboard_control.
Every command is a descriptive word in capital letters:

  Arrow keys / W A S D   UP  DOWN  LEFT  RIGHT
  Space                  DASH
  Enter                  START   (play again on the final screen)
  P                      PAUSE   (pause / resume)
  M                      MAP     (show / hide the minimap)
  N                      SOUND   (sound on / off)
  Q                      QUIT    (closes the game)
  Ctrl+C                 stops this node

Holding an arrow key sends the same command over and over (the terminal's key repeat),
which game_node treats as "the key is still held".

Run it with:  rosrun robot_info control_node.py   (then keep this terminal focused while playing)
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
        """One character from the terminal, or "" if none came within timeout seconds.

        os.read (not sys.stdin.read) so Python keeps no buffer of its own: select() then
        always knows whether more characters are waiting.
        """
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
            # In cbreak mode Ctrl+C still raises KeyboardInterrupt; the check below is a fallback.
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
