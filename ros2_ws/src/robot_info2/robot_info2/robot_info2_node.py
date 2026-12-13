#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String

CONTROL_TOPIC = '/keyboard_control'


class RobotInfo2Node(Node):
    def __init__(self):
        super().__init__('robot_info2_node')
        self.__counts = {}
        self.__subscription = self.create_subscription(
            String, CONTROL_TOPIC, self.listener_callback, 10)
        self.get_logger().info(
            'Listening on %s (bridged from ROS1 by ros1_bridge)...' % CONTROL_TOPIC)

    def listener_callback(self, msg):
        self.__counts[msg.data] = self.__counts.get(msg.data, 0) + 1
        self.get_logger().info(
            'Received command "%s" (%d so far)' % (msg.data, self.__counts[msg.data]))


def main(args=None):
    rclpy.init(args=args)
    node = RobotInfo2Node()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
