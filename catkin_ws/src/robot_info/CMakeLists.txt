cmake_minimum_required(VERSION 3.0.2)
project(robot_info)

find_package(catkin REQUIRED COMPONENTS
  rospy
  std_msgs
  robotinfo_msgs
  std_srvs
)

catkin_package(
  CATKIN_DEPENDS rospy std_msgs robotinfo_msgs std_srvs
)