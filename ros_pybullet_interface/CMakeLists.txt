cmake_minimum_required(VERSION 3.5)
project(ros_pybullet_interface)

find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)
find_package(rclpy REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(std_msgs REQUIRED)
find_package(std_srvs REQUIRED)
find_package(tf2_ros REQUIRED)
find_package(cob_srvs REQUIRED)
find_package(rosidl_default_generators REQUIRED)

set(msg_files
  "msg/ResetDebugVisualizerCamera.msg"
  "msg/JointInfo.msg"
  "msg/CalculateInverseKinematicsProblem.msg"
  "msg/PybulletObject.msg"
  "msg/KeyboardEvent.msg"
  "msg/MouseEvent.msg"
)

set(srv_files
  "srv/RobotInfo.srv"
  "srv/ResetJointState.srv"
  "srv/ResetEffState.srv"
  "srv/CalculateInverseKinematics.srv"
  "srv/GetDebugVisualizerCamera.srv"
  "srv/AddPybulletObject.srv"
)

rosidl_generate_interfaces(${PROJECT_NAME}
  ${msg_files}
  ${srv_files}
  DEPENDENCIES std_msgs geometry_msgs sensor_msgs
)

ament_python_install_package(rpbi)

install(PROGRAMS
  scripts/ros_pybullet_interface_node.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_export_dependencies(rosidl_default_runtime)

ament_package()
