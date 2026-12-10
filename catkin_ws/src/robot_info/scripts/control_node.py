#!/usr/bin/env python3
"""control_node: reads the keyboard and publishes movement commands for game_node.

This node is only responsible for keyboard input. It opens a small window of its own; while that
window has the focus, every key press and release is published as a std_msgs/String on
/keyboard_control. Every command is a descriptive word in capital letters:

  Arrow keys / W A S D   UP  DOWN  LEFT  RIGHT        when pressed
                         RELEASE_UP  RELEASE_DOWN ...  when let go
  Space                  DASH
  Enter                  START   (start / play again)
  P                      PAUSE   (pause / resume)
  M                      MAP     (show / hide the minimap)
  N                      SOUND   (sound on / off)
  Q                      QUIT    (closes the game)

Because game_node is told both when a key goes down and when it comes up, it knows exactly which
keys are held: two arrows at once give a diagonal, and Space dashes without cancelling them.

Run it with:  rosrun robot_info control_node.py   (then click its window and keep it focused)
"""

import pygame
import rospy
from std_msgs.msg import String

CONTROL_TOPIC = "/keyboard_control"
WINDOW_SIZE = (420, 200)
FPS = 60

# Keys that are held down to move: published when pressed, and with RELEASE_ when let go
MOVE_KEYS = {pygame.K_UP: "UP", pygame.K_DOWN: "DOWN", pygame.K_LEFT: "LEFT", pygame.K_RIGHT: "RIGHT",
             pygame.K_w: "UP", pygame.K_s: "DOWN", pygame.K_a: "LEFT", pygame.K_d: "RIGHT"}
# Keys that do one thing when pressed
ACTION_KEYS = {pygame.K_SPACE: "DASH", pygame.K_RETURN: "START", pygame.K_KP_ENTER: "START",
               pygame.K_p: "PAUSE", pygame.K_m: "MAP", pygame.K_n: "SOUND", pygame.K_q: "QUIT"}

HELP_LINES = ["Keep this window focused while you play.",
              "Arrows / WASD: move    Space: dash",
              "Enter: start / play again    P: pause",
              "M: minimap    N: sound    Q: quit the game"]


class ControlNode(object):
    """Turns key presses and releases in its window into commands on /keyboard_control."""

    def __init__(self):
        rospy.init_node("control_node")
        self.__publisher = rospy.Publisher(CONTROL_TOPIC, String, queue_size=100)
        self.__held = []                 # directions held right now, e.g. ["UP", "RIGHT"]
        pygame.init()
        self.__screen = pygame.display.set_mode(WINDOW_SIZE)
        pygame.display.set_caption("control_node")
        self.__font = pygame.font.Font(None, 26)
        self.__clock = pygame.time.Clock()

    def send(self, command):
        self.__publisher.publish(String(data=command))
        rospy.loginfo("Sent %s", command)

    def press(self, key):
        """A key went down."""
        if key in MOVE_KEYS and MOVE_KEYS[key] not in self.__held:
            self.__held.append(MOVE_KEYS[key])
            self.send(MOVE_KEYS[key])
        elif key in ACTION_KEYS:
            self.send(ACTION_KEYS[key])

    def release(self, key):
        """A key came up: only movement keys matter."""
        if key in MOVE_KEYS and MOVE_KEYS[key] in self.__held:
            self.__held.remove(MOVE_KEYS[key])
            self.send("RELEASE_" + MOVE_KEYS[key])

    def release_all(self):
        """The window lost the focus, so no more key releases will arrive: let go of everything."""
        for direction in list(self.__held):
            self.__held.remove(direction)
            self.send("RELEASE_" + direction)

    def draw(self):
        """The window shows the controls and which directions are held."""
        self.__screen.fill((30, 32, 40))
        for i, line in enumerate(HELP_LINES):
            self.__screen.blit(self.__font.render(line, True, (190, 195, 210)), (16, 16 + 28 * i))
        held = "Held: " + (" + ".join(self.__held) if self.__held else "-")
        self.__screen.blit(self.__font.render(held, True, (255, 220, 0)), (16, 150))
        pygame.display.flip()

    def main(self):
        running = True
        while running and not rospy.is_shutdown():
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    self.press(event.key)
                elif event.type == pygame.KEYUP:
                    self.release(event.key)
                elif event.type == pygame.WINDOWFOCUSLOST:
                    self.release_all()
            self.draw()
            self.__clock.tick(FPS)
        self.release_all()
        pygame.quit()


if __name__ == "__main__":
    try:
        ControlNode().main()
    except rospy.ROSInterruptException:
        pass
