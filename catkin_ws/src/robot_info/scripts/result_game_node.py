#!/usr/bin/env python3
"""result_game_node: shows the player's final result.

1. Subscribes to /user_information (robotinfo_msgs/GameUserMsg) and stores the player's data.
2. Subscribes to /result_information (std_msgs/Int64) and receives the final score from game_node.
3. Prints a clear final message with the player's username and final score.

Run it with:  rosrun robot_info result_game_node.py
"""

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
