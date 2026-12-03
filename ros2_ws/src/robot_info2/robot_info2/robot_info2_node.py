#!/usr/bin/env python3
"""robot_info2_node: ROS2 listener for the game's keyboard commands.

control_node (ROS1) publishes std_msgs/String commands on /keyboard_control. ros1_bridge
copies them into ROS2, where this node receives and logs them, and counts each command.

Run it with:  ros2 run robot_info2 robot_info2_node
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import String

CONTROL_TOPIC = '/keyboard_control'


class RobotInfo2Node(Node):
    """Subscribes to /keyboard_control and logs every command that arrives from ROS1."""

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
