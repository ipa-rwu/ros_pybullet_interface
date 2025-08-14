cmake_minimum_required(VERSION 3.5)
project(rpbi_examples)

find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)
find_package(rclpy REQUIRED)
find_package(std_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(ros_pybullet_interface REQUIRED)
find_package(ik_ros_examples REQUIRED)

install(PROGRAMS
  scripts/basic_robot_example_node.py
  scripts/pybullet_objects_example_node.py
  scripts/orbit_node.py
  scripts/run_teleop.py
  scripts/run_lfd.py
  scripts/run_human_interaction.py
  scripts/nsl.py
  scripts/run_interpolation.py
  scripts/nsl_haption.py
  DESTINATION lib/${PROJECT_NAME}
)

install(DIRECTORY configs launch robots DESTINATION share/${PROJECT_NAME}/)

ament_package()
