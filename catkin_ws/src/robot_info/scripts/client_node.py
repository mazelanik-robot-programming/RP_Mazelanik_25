#!/usr/bin/env python3
import rospy
from std_srvs.srv import SetBool
from robotinfo_msgs.srv import GetLocation


class RobotInfoClientNode(object):
    def __init__(self):
        rospy.init_node('robot_info_client_node')
        self.__service_client = rospy.ServiceProxy('/robot_info_service', SetBool)
        self.__srv_client_getLocation = rospy.ServiceProxy('/robot_info_get_location', GetLocation)

    def send_request(self, request_data):
        rospy.wait_for_service('/robot_info_service', timeout=5)
        try:
            response = self.__service_client(request_data)
            return response.success, response.message
        except rospy.ServiceException as e:
            rospy.logerr("Service call failed: {}".format(e))
            return False, "Service call failed."

    def send_get_location_request(self, robot_name):
        rospy.wait_for_service('/robot_info_get_location', timeout=5)
        try:
            response = self.__srv_client_getLocation(robot_name)
            return response.x, response.y, response.theta
        except rospy.ServiceException as e:
            rospy.logerr("Service call failed: {}".format(e))
            return None

    def main(self):
        # 1) the SetBool service (from server_node.py)
        success, message = self.send_request(True)
        rospy.loginfo("SetBool result: success={}, message='{}'".format(success, message))

        # 2) our custom GetLocation service (from publisher_node.py)
        robot_name = "UR10"
        location = self.send_get_location_request(robot_name)
        if location is not None:
            rospy.loginfo("Location of '{}': x={}, y={}, theta={}".format(robot_name, *location))


if __name__ == '__main__':
    try:
        client_node = RobotInfoClientNode()
        client_node.main()
    except rospy.ROSInterruptException:
        pass    