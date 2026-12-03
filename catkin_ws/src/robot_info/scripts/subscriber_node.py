#!/usr/bin/env python3
import rospy
from std_msgs.msg import String
from robotinfo_msgs.msg import RobotInfo


class SubscriberNode(object):
    def __init__(self):
        rospy.init_node('subscriber_node')
        self.__sub_str = rospy.Subscriber('/robot_info_str', String,
                                          self.robot_info_str_callback, queue_size=10)
        self.__sub_robotinfo = rospy.Subscriber('/robot_info_msg', RobotInfo,
                                                self.robot_info_msg_callback, queue_size=10)

    def robot_info_str_callback(self, msg):
        rospy.loginfo('Received string message: "%s"' % msg.data)

    def robot_info_msg_callback(self, msg):
        rospy.loginfo('Received RobotInfo message: Name: {}, Battery: {}'.format(msg.robot_name, msg.battery))

    def main(self):
        rospy.spin()


if __name__ == '__main__':
    try:
        subscriber = SubscriberNode()
        subscriber.main()
    except rospy.ROSInterruptException:
        pass