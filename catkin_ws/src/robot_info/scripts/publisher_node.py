#!/usr/bin/env python3
import rospy
from std_msgs.msg import String
from robotinfo_msgs.msg import RobotInfo
import time
from robotinfo_msgs.srv import GetLocation, GetLocationResponse

class RobotInfoNode(object):
    def __init__(self):
        # Initialize the ROS node
        rospy.init_node('robot_info_node')

        # Publishers for String and RobotInfo messages
        self.__pub_str = rospy.Publisher('/robot_info_str', String, queue_size=10)
        self.__pub_robotinfo = rospy.Publisher('/robot_info_msg', RobotInfo, queue_size=10)

        # Publishing rate
        self.__rate = rospy.Rate(1)  # 1 Hz


        self.__robot_name = "UR10"
        self.__srv_getLocation = rospy.Service('/robot_info_get_location', GetLocation, self.handle_get_location_request)


    def main(self):
        while not rospy.is_shutdown():
            # String message with the current time
            str_message = "Robot is operational at time: {}".format(time.ctime())
            self.__pub_str.publish(str_message)

            # RobotInfo message: create an empty one, fill in the fields, publish
            robotInfo_msg = RobotInfo()
            robotInfo_msg.robot_name = self.__robot_name
            robotInfo_msg.battery = 89
            self.__pub_robotinfo.publish(robotInfo_msg)

            rospy.loginfo(str_message)
            rospy.loginfo("Published RobotInfo message: Name: {}, Battery: {}".format(
                robotInfo_msg.robot_name, robotInfo_msg.battery))
            self.__rate.sleep()
 
    def handle_get_location_request(self, req):
        if req.robot_name != self.__robot_name:
            rospy.logwarn("Service request received for unknown robot: {}".format(req.robot_name))
            # Raising this sends an error back to the client
            raise rospy.ServiceException("unknown robot '{}'".format(req.robot_name))
        x, y, theta = 1.0, 2.0, 35.0
        rospy.loginfo("Service request received for location: x={}, y={}, theta={}".format(x, y, theta))
        return GetLocationResponse(x=x, y=y, theta=theta)


if __name__ == '__main__':
    try:
        robot_info = RobotInfoNode()
        robot_info.main()
    except rospy.ROSInterruptException:
        pass