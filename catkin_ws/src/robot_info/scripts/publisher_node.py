#!/usr/bin/env python3
import rospy
from std_msgs.msg import String
from robotinfo_msgs.msg import RobotInfo
from robotinfo_msgs.srv import GetLocation, GetLocationResponse
import time


class RobotInfoNode(object):
    def __init__(self):
        # Initialize the ROS node
        rospy.init_node('robot_info_node')

        # Create publishers for String and RobotInfo messages
        self.__robot_name = "UR10"
        self.__pub_str = rospy.Publisher('/robot_info_str', String, queue_size=10)
        self.__pub_robotinfo = rospy.Publisher('/robot_info_msg', RobotInfo, queue_size=10)
        self.__srv_getLocation = rospy.Service('/robot_info_get_location', GetLocation, self.handle_get_location_request)

        # Set the publishing rate
        self.__rate = rospy.Rate(1)  # 1 Hz

    def handle_get_location_request(self, req):
        # Handle the service request and return a response
        if req.robot_name != self.__robot_name:
            rospy.logwarn("Service request received for unknown robot: {}".format(req.robot_name))
            # GetLocation.srv has no 'location' field, so answer with a zero pose
            return GetLocationResponse(x=0.0, y=0.0, theta=0.0)
        else:
            x = 1.0
            y = 2.0
            theta = 35.0
            rospy.loginfo("Service request received for location: x={}, y={}, theta={}".format(x, y, theta))
            return GetLocationResponse(x=x, y=y, theta=theta)

    def main(self):
        while not rospy.is_shutdown():
            # Create a string message with the current time
            str_message = "Robot is operational at time: {}".format(time.ctime())
            self.__pub_str.publish(str_message)

            # Create a RobotInfo message, populate it with data and publish it
            robotInfo_msg = RobotInfo()
            robotInfo_msg.robot_name = self.__robot_name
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
