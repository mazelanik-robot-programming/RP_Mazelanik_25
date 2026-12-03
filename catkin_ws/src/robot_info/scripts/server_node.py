#!/usr/bin/env python3
import rospy
from std_srvs.srv import SetBool, SetBoolResponse


class RobotInfoServerNode(object):
    def __init__(self):
        rospy.init_node('robot_info_server_node')
        # Offer the service '/robot_info_service' of type SetBool;
        # every request is handled by handle_server_request
        self.__service = rospy.Service('/robot_info_service', SetBool, self.handle_server_request)

    def handle_server_request(self, req):
        # req holds the REQUEST half of SetBool.srv → req.data (True/False)
        if req.data:
            response_message = "Robot is operational."
            success = True
        else:
            response_message = "Robot is not operational."
            success = False

        rospy.loginfo("Service request received: {}".format(req.data))
        rospy.loginfo("Service response: {}".format(response_message))
        # Return the RESPONSE half of SetBool.srv
        return SetBoolResponse(success=success, message=response_message)

    def main(self):
        rospy.loginfo("Robot Info Service Server is running...")
        rospy.spin()   # no loop/rate needed: just wait for requests


if __name__ == '__main__':
    try:
        server_node = RobotInfoServerNode()
        server_node.main()
    except rospy.ROSInterruptException:
        pass