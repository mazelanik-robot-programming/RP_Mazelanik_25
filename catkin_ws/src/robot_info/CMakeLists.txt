cmake_minimum_required(VERSION 3.0.2)
project(robot_info)

## Find catkin macros and libraries
find_package(catkin REQUIRED COMPONENTS
  rospy
  std_msgs
)

## Declare what this package exports to packages that depend on it
catkin_package(
#  INCLUDE_DIRS include
#  LIBRARIES robot_info
  CATKIN_DEPENDS rospy std_msgs
#  DEPENDS system_lib
)
