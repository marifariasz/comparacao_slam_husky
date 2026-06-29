cmake_minimum_required(VERSION 3.0.2)
project(comparacao_slam_husky)

find_package(catkin REQUIRED COMPONENTS
  rospy
  std_msgs
  nav_msgs
  geometry_msgs
)

catkin_package()

include_directories(
# include
  ${catkin_INCLUDE_DIRS}
)

catkin_install_python(PROGRAMS
  scripts/evaluate_amcl.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
