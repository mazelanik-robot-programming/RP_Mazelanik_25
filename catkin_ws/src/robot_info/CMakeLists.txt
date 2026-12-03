cmake_minimum_required(VERSION 3.0.2)
project(robot_info)

## Find catkin macros and libraries
find_package(catkin REQUIRED COMPONENTS
  rospy
  std_msgs
  std_srvs
  robotinfo_msgs
)

## Declare what this package exports to packages that depend on it
catkin_package(
#  INCLUDE_DIRS include
#  LIBRARIES robot_info
  CATKIN_DEPENDS rospy std_msgs std_srvs robotinfo_msgs
#  DEPENDS system_lib
)

## Mark executable scripts (Python etc.) for installation
catkin_install_python(PROGRAMS
  scripts/publisher_node.py
  scripts/subscriber_node.py
  scripts/server_node.py
  scripts/client_node.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
