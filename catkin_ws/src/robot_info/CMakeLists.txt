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
# Install the Python nodes (only needed for `catkin_make install`; rosrun uses the scripts directly)
catkin_install_python(PROGRAMS
  scripts/info_user_node.py
  scripts/game_node.py
  scripts/control_node.py
  scripts/result_game_node.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
