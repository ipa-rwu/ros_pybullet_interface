cmake_minimum_required(VERSION 3.5)
project(rpbi_utils)

find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)
find_package(rclpy REQUIRED)
find_package(tf2_ros REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(std_msgs REQUIRED)

ament_python_install_package(rpbi_utils)

install(PROGRAMS
  scripts/rpbi_controls_node.py
  scripts/interpolation_node.py
  scripts/calibrate_wrench_node.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
