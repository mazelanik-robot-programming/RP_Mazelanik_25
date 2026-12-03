#!/usr/bin/env python3
import rospy
from std_srvs.srv import SetBool, SetBoolResponse


class RobotInfoServerNode(object):
    def __init__(self):
        # Initialize the ROS node
        rospy.init_node('robot_info_server_node')

        # Create a service server for the SetBool service
        self.__service = rospy.Service('/robot_info_service', SetBool, self.handle_server_request)

    def handle_server_request(self, req):
        # Handle the service request and return a response
        if req.data:
            response_message = "Robot is operational."
            success = True
        else:
            response_message = "Robot is not operational."
            success = False

        # Log the request and response for debugging purposes
        rospy.loginfo("Service request received: {}".format(req.data))
        rospy.loginfo("Service response: {}".format(response_message))

        # Return the response to the service client
        return SetBoolResponse(success=success, message=response_message)

    def main(self):
        rospy.loginfo("Robot Info Service Server is running...")
        rospy.spin()


if __name__ == '__main__':
    try:
        server_node = RobotInfoServerNode()
        server_node.main()
    except rospy.ROSInterruptException:
        pass
