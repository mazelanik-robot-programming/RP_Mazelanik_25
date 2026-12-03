#!/usr/bin/env python3
import rospy
from std_srvs.srv import SetBool
from robotinfo_msgs.srv import GetLocation


class RobotInfoClientNode(object):
    def __init__(self):
        # Initialize the ROS node
        rospy.init_node('robot_info_client_node')

        # Create a service client for the SetBool service
        self.__service_client = rospy.ServiceProxy('/robot_info_service', SetBool)

        # Create a service client for the custom GetLocation service
        self.__srv_client_getLocation = rospy.ServiceProxy('/robot_info_get_location', GetLocation)

    def send_request(self, request_data):
        # Wait for the service to become available
        rospy.wait_for_service('/robot_info_service', timeout=5)

        try:
            # Send the service request and get the response
            response = self.__service_client(request_data)
            return response.success, response.message
        except rospy.ServiceException as e:
            rospy.logerr("Service call failed: {}".format(e))
            return False, "Service call failed."

    def send_get_location_request(self, robot_name):
        # Wait for the service to become available
        rospy.wait_for_service('/robot_info_get_location', timeout=5)

        try:
            # Send the service request and get the response
            response = self.__srv_client_getLocation(robot_name)
            return response.x, response.y, response.theta
        except rospy.ServiceException as e:
            rospy.logerr("Service call failed: {}".format(e))
            return None

    def main(self):
        # Lesson 9.3: call the std_srvs SetBool service (kept for reference)
        # request_data = True  # Change this to False to test the other case
        # success, message = self.send_request(request_data)
        # rospy.loginfo("Service call result: success={}, message='{}'".format(success, message))

        # call custom srv
        robot_name = "UR10"
        try:
            response = self.send_get_location_request(robot_name)
            rospy.loginfo("Service call result for robot '{}': x={}, y={}, theta={}".format(
                robot_name, response[0], response[1], response[2]))
        except Exception as e:
            rospy.logerr("Service call failed: {}".format(e))


if __name__ == '__main__':
    try:
        client_node = RobotInfoClientNode()
        client_node.main()
    except rospy.ROSInterruptException:
        pass
