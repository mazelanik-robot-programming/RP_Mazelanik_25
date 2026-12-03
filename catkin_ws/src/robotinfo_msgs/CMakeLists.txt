cmake_minimum_required(VERSION 3.0.2)
project(robotinfo_msgs)

# Load the tools we need for building (incl. the message generator)
find_package(catkin REQUIRED COMPONENTS
  message_generation
  rospy
  std_msgs
)

# Which .msg files in msg/ belong to this package (declares only, generates nothing)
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


# Actually generate the Python/C++ code; DEPENDENCIES = message packages our .msg uses
generate_messages(
  DEPENDENCIES
  std_msgs
)

# What packages that USE robotinfo_msgs will also need at runtime
catkin_package(
  CATKIN_DEPENDS message_runtime std_msgs
)
