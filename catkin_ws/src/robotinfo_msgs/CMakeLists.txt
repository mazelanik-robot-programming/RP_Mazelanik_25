cmake_minimum_required(VERSION 3.0.2)
project(robotinfo_msgs)

find_package(catkin REQUIRED COMPONENTS
  message_generation
  rospy
  std_msgs
)

add_message_files(
  FILES
  RobotInfo.msg
  GameUserMsg.msg
)

add_service_files(
  FILES
  GetLocation.srv
  GetUserScore.srv
  SetGameDifficulty.srv
)

generate_messages(
  DEPENDENCIES
  std_msgs
)

catkin_package(
  CATKIN_DEPENDS message_runtime std_msgs
)
