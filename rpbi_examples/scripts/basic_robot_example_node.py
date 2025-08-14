#!/usr/bin/env python3
import sys
import math
from rpbi.ros_node import RosNode
from std_msgs.msg import Int64
from sensor_msgs.msg import JointState
from ros_pybullet_interface.srv import RobotInfo, ResetJointState

class Node(RosNode):
    hz = 50
    dt = 1.0/float(hz)

    def __init__(self):
        super().__init__('basic_robot_example_node')

        if self.has_parameter('robot_name'):
            robot_name = self.get_param('robot_name')
        elif len(sys.argv) > 1:
            robot_name = sys.argv[1]
        else:
            raise ValueError("robot name not specified, either set the 'robot_name' parameter or via command line args")
        self.robot_name = robot_name
        target_joint_state_topic = f'rpbi/{robot_name}/joint_states/target'

        self.active = False
        self.Subscriber('rpbi/status', Int64, self.active_callback)

        handle = self.ServiceProxy(f'rpbi/{robot_name}/robot_info', RobotInfo)
        res = handle(RobotInfo.Request())
        self.ndof = res.numDof
        self.name = [j.joint_name for j in res.joint_info if j.joint_type_str != 'JOINT_FIXED']

        self.joint_index = 0
        self.position = [0.0]*self.ndof
        self.d = 1
        self.traj_index = 0
        self.joint_traj = [math.sin(0.5*2.0*math.pi*float(i)/100.0) for i in range(200)]

        self.loginfo('moving robot to initial joint state')
        duration = 3.0
        move_handle = self.ServiceProxy(f'rpbi/{robot_name}/move_to_joint_state', ResetJointState)
        req = ResetJointState.Request(joint_state=self.get_goal_joint_state(), duration=duration)
        move_handle(req)

        self.pub = self.Publisher(target_joint_state_topic, JointState, queue_size=10)
        self.Timer(self.dt, self.publish_joint_state)
        self.loginfo('initialized basic example')

    def active_callback(self, msg):
        self.active = bool(msg.data)

    def update_joint_index(self):
        self.joint_index += self.d
        if self.joint_index == self.ndof:
            self.joint_index -= 2
            self.d = -1
        if self.joint_index == -1:
            self.joint_index = 0
            self.d = 1

    def update_trajectory_index(self):
        self.traj_index += 1
        if self.traj_index == len(self.joint_traj):
            self.traj_index = 0
            self.position = [0.0]*self.ndof
            self.update_joint_index()

    def get_goal_joint_state(self):
        return JointState(name=self.name, position=self.position)

    def publish_joint_state(self):
        if not self.active:
            return
        self.position[self.joint_index] = self.joint_traj[self.traj_index]
        self.pub.publish(self.get_goal_joint_state())
        self.update_trajectory_index()

def main():
    Node().spin()

if __name__=='__main__':
    main()
