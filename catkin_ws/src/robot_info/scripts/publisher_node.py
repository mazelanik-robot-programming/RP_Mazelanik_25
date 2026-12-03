#!/usr/bin/env python3
import rospy
from std_msgs.msg import String
from robotinfo_msgs.msg import RobotInfo
import time


class RobotInfoNode(object):
    def __init__(self):
        # Initialize the ROS node
        rospy.init_node('robot_info_node')

        # Create publishers for String and RobotInfo messages
        self.__pub_str = rospy.Publisher('/robot_info_str', String, queue_size=10)
        self.__pub_robotinfo = rospy.Publisher('/robot_info_msg', RobotInfo, queue_size=10)

        # Set the publishing rate
        self.__rate = rospy.Rate(1)  # 1 Hz

    def main(self):
        while not rospy.is_shutdown():
            # Create a string message with the current time
            str_message = "Robot is operational at time: {}".format(time.ctime())
            self.__pub_str.publish(str_message)

            # Create a RobotInfo message, populate it with data and publish it
            robotInfo_msg = RobotInfo()
            robotInfo_msg.robot_name = "UR10"
            robotInfo_msg.battery = 89
            self.__pub_robotinfo.publish(robotInfo_msg)

            # Print the logs of the published messages
            rospy.loginfo(str_message)
            rospy.loginfo("Published RobotInfo message: Name: {}, Battery: {}".format(
                robotInfo_msg.robot_name, robotInfo_msg.battery))
            self.__rate.sleep()


if __name__ == '__main__':
    try:
        robot_info = RobotInfoNode()
        robot_info.main()
    except rospy.ROSInterruptException:
        pass
