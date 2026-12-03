cmake_minimum_required(VERSION 3.0.2)
project(robotinfo_msgs)

## Load the catkin macros and the message generation tools
find_package(catkin REQUIRED COMPONENTS
  rospy
  std_msgs
  message_generation
)

## Declare the .msg files in msg/ that belong to this package
add_message_files(
  FILES
  RobotInfo.msg
)

## Declare the .srv files in srv/ that belong to this package
add_service_files(
  FILES
  GetLocation.srv
)

## Generate the language bindings (Python, C++, ...) for the declared files
generate_messages(
  DEPENDENCIES
  std_msgs
)

## Export what packages that depend on robotinfo_msgs also need
catkin_package(
#  INCLUDE_DIRS include
#  LIBRARIES robotinfo_msgs
  CATKIN_DEPENDS message_runtime std_msgs
#  DEPENDS system_lib
)
