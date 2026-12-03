#!/usr/bin/env python3
import rospy
from std_msgs.msg import String
import time


class RobotInfo(object):
    def __init__(self):
        rospy.init_node('robot_info_node')
        self.__pub = rospy.Publisher('robot_info_topic', String, queue_size=10)
        self.rate = rospy.Rate(1)  # 1 Hz

    def main(self):
        while not rospy.is_shutdown():
            info_message = "Robot is operational at time: {}".format(time.ctime())
            rospy.loginfo(info_message)
            self.__pub.publish(info_message)
            self.rate.sleep()


if __name__ == '__main__':
    try:
        robot_info = RobotInfo()
        robot_info.main()
    except rospy.ROSInterruptException:
        pass
