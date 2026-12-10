#!/usr/bin/env python3
"""result_game_node: shows the player's final result.

1. Subscribes to /user_information (robotinfo_msgs/GameUserMsg) and stores the player's data.
2. Subscribes to /result_information (std_msgs/Int64) and receives the final score from game_node.
3. Prints a clear final message with the player's username and final score.
4. (Part II) Service client: sends the username to /user_score (robotinfo_msgs/GetUserScore)
   and prints the percentage score it receives.

Run it with:  rosrun robot_info result_game_node.py
"""

import rospy
from std_msgs.msg import Int64

from robotinfo_msgs.msg import GameUserMsg
from robotinfo_msgs.srv import GetUserScore

USER_TOPIC = "/user_information"
RESULT_TOPIC = "/result_information"
SCORE_SERVICE = "/user_score"
SERVICE_TIMEOUT = 5.0            # seconds to wait for game_node's /user_score service


class ResultGameNode(object):
    """Keeps the player's data and prints the final message when a score arrives."""

    def __init__(self):
        rospy.init_node("result_game_node")
        self.__user = None
        self.__score_client = rospy.ServiceProxy(SCORE_SERVICE, GetUserScore)
        self.__user_subscriber = rospy.Subscriber(USER_TOPIC, GameUserMsg, self.user_callback, queue_size=10)
        self.__result_subscriber = rospy.Subscriber(RESULT_TOPIC, Int64, self.result_callback, queue_size=10)

    def user_callback(self, msg):
        self.__user = msg
        rospy.loginfo("Player data received: name '%s', username '%s', age %d.", msg.name, msg.username, msg.age)

    def result_callback(self, msg):
        rospy.loginfo("Final score received: %d", msg.data)
        self.show_result(msg.data)
        if self.__user is not None:
            self.show_percentage(self.__user.username)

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
