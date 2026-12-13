#!/usr/bin/env python3

import pygame
import rospy
from std_msgs.msg import String

CONTROL_TOPIC = "/keyboard_control"
WINDOW_SIZE = (420, 200)
FPS = 60

MOVE_KEYS = {pygame.K_UP: "UP", pygame.K_DOWN: "DOWN", pygame.K_LEFT: "LEFT", pygame.K_RIGHT: "RIGHT",
             pygame.K_w: "UP", pygame.K_s: "DOWN", pygame.K_a: "LEFT", pygame.K_d: "RIGHT"}
ACTION_KEYS = {pygame.K_SPACE: "DASH", pygame.K_RETURN: "START", pygame.K_KP_ENTER: "START",
               pygame.K_p: "PAUSE", pygame.K_m: "MAP", pygame.K_n: "SOUND", pygame.K_q: "QUIT"}

HELP_LINES = ["Keep this window focused while you play.",
              "Arrows / WASD: move    Space: dash",
              "Enter: start / play again    P: pause",
              "M: minimap    N: sound    Q: quit the game"]


class ControlNode(object):
    def __init__(self):
        rospy.init_node("control_node")
        self.__publisher = rospy.Publisher(CONTROL_TOPIC, String, queue_size=100)
        self.__held = []
        pygame.init()
        self.__screen = pygame.display.set_mode(WINDOW_SIZE)
        pygame.display.set_caption("control_node")
        self.__font = pygame.font.Font(None, 26)
        self.__clock = pygame.time.Clock()

    def send(self, command):
        self.__publisher.publish(String(data=command))
        rospy.loginfo("Sent %s", command)

    def press(self, key):
        if key in MOVE_KEYS and MOVE_KEYS[key] not in self.__held:
            self.__held.append(MOVE_KEYS[key])
            self.send(MOVE_KEYS[key])
        elif key in ACTION_KEYS:
            self.send(ACTION_KEYS[key])

    def release(self, key):
        if key in MOVE_KEYS and MOVE_KEYS[key] in self.__held:
            self.__held.remove(MOVE_KEYS[key])
            self.send("RELEASE_" + MOVE_KEYS[key])

    def release_all(self):
        for direction in list(self.__held):
            self.__held.remove(direction)
            self.send("RELEASE_" + direction)

    def draw(self):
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
