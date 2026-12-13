#!/usr/bin/env python3

import rospy

from robotinfo_msgs.msg import GameUserMsg
from robotinfo_msgs.srv import SetGameDifficulty

USER_TOPIC = "/user_information"
MIN_AGE, MAX_AGE = 1, 120
MAX_TEXT_LENGTH = 40
DIFFICULTY_SERVICE = "/difficulty"
DIFFICULTIES = ("easy", "medium", "hard")
DEFAULT_DIFFICULTY = "medium"
SERVICE_TIMEOUT = 10.0


class InfoUserNode(object):
    def __init__(self):
        rospy.init_node("info_user_node")
        self.__publisher = rospy.Publisher(USER_TOPIC, GameUserMsg, queue_size=1, latch=True)
        self.__name = ""
        self.__username = ""
        self.__age = 0
        self.__difficulty = DEFAULT_DIFFICULTY
        self.__difficulty_client = rospy.ServiceProxy(DIFFICULTY_SERVICE, SetGameDifficulty)

    @staticmethod
    def ask_text(question, allow_spaces):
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
        while not rospy.is_shutdown():
            answer = input(question).strip()
            if answer.isdigit() and MIN_AGE <= int(answer) <= MAX_AGE:
                return int(answer)
            print("  Please type your age as a number from {} to {}.".format(MIN_AGE, MAX_AGE))
        raise rospy.ROSInterruptException("shutting down")

    @staticmethod
    def ask_difficulty(question):
        while not rospy.is_shutdown():
            answer = input(question).strip().lower() or DEFAULT_DIFFICULTY
            if answer in DIFFICULTIES:
                return answer
            print("  Please type easy, medium or hard.")
        raise rospy.ROSInterruptException("shutting down")

    def request_user_info(self):
        print("\n=== ROBO RESCUE: player registration ===")
        self.__name = self.ask_text("Full name: ", allow_spaces=True)
        self.__username = self.ask_text("Username: ", allow_spaces=False)
        self.__age = self.ask_age("Age: ")
        self.__difficulty = self.ask_difficulty("Difficulty (easy / medium / hard) [medium]: ")
        rospy.loginfo("Player data stored: name '%s', username '%s', age %d.",
                      self.__name, self.__username, self.__age)

    def publish_user_info(self):
        msg = GameUserMsg(name=self.__name, username=self.__username, age=self.__age)
        self.__publisher.publish(msg)
        rospy.loginfo("Player data published on %s.", USER_TOPIC)

    def send_difficulty(self):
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

    def main(self):
        self.request_user_info()
        self.send_difficulty()
        self.publish_user_info()
        print("Done: switch to the control_node terminal and press any key to start the game.")
        rospy.spin()


if __name__ == "__main__":
    try:
        InfoUserNode().main()
    except (rospy.ROSInterruptException, EOFError, KeyboardInterrupt):
        pass
