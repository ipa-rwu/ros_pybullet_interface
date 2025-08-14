import time
import inspect
from functools import partial

import rclpy
from rclpy.node import Node
from rclpy.duration import Duration
from rclpy.exceptions import ROSException as RclpyROSException
from rclpy.parameter import Parameter

from custom_ros_tools.tf import TfInterface


class RosNode(Node):
    """Lightweight wrapper around :class:`rclpy.node.Node` mimicking rospy API."""

    def __init__(self, node_name: str, *args, **kwargs):
        if not rclpy.is_initialized():
            rclpy.init(args=None)
        super().__init__(node_name, *args, **kwargs)
        self.tf = TfInterface()
        self.Time = rclpy.time.Time
        self._shutdown_callbacks = []

    # ------------------------------------------------------------------
    # ROS conveniences
    # ------------------------------------------------------------------
    def on_shutdown(self, cb):
        self._shutdown_callbacks.append(cb)

    def time_now(self):
        return self.get_clock().now()

    def sleep(self, duration):
        time.sleep(duration)

    def ROSException(self, msg: str = ''):
        raise RclpyROSException(msg)

    def wait_for_tf(self, parent_frame_id, child_frame_id, timeout=None):
        rate = self.Rate(100)
        end_time = time.time() + timeout if timeout is not None else None
        while True:
            pos, rot = self.tf.get_tf(parent_frame_id, child_frame_id)
            if pos is not None:
                break
            if end_time and time.time() >= end_time:
                raise self.ROSException(
                    f'timeout exceeded while waiting for tf {child_frame_id} in {parent_frame_id}'
                )
            rate.sleep()
        return pos, rot

    def wait_for_service(self, service_name, srv_type, timeout=None):
        client = self.create_client(srv_type, service_name)
        if not client.wait_for_service(timeout_sec=timeout):
            raise self.ROSException(
                f'timeout exceeded while waiting for service {service_name}'
            )
        return client

    def wait_for_message(self, topic, msg_type, timeout=None):
        msg_holder = []

        def cb(msg):
            msg_holder.append(msg)

        sub = self.create_subscription(msg_type, topic, cb, 1)
        start = time.time()
        while not msg_holder:
            rclpy.spin_once(self, timeout_sec=0.1)
            if timeout and time.time() - start > timeout:
                self.destroy_subscription(sub)
                raise self.ROSException(
                    f'timeout exceeded while waiting for message on {topic}'
                )
        self.destroy_subscription(sub)
        return msg_holder[0]

    def set_param(self, name, value):
        if name.startswith('~'):
            name = name[1:]
        if not self.has_parameter(name):
            self.declare_parameter(name, value)
        self.set_parameters([Parameter(name, Parameter.Type.from_parameter_value(value), value)])

    def get_param(self, name, default=None):
        if name.startswith('~'):
            name = name[1:]
        if self.has_parameter(name):
            return self.get_parameter(name).value
        return self.declare_parameter(name, default).value

    # ------------------------------------------------------------------
    # Factories matching rospy API
    # ------------------------------------------------------------------
    def Publisher(self, topic, msg_type, queue_size=10):
        return self.create_publisher(msg_type, topic, queue_size)

    def Subscriber(self, topic, msg_type, callback, queue_size=10, callback_args=None):
        if callback_args is not None:
            cb = partial(callback, callback_args)
        else:
            cb = callback
        return self.create_subscription(msg_type, topic, cb, queue_size)

    def Service(self, srv_name, srv_type, callback):
        return self.create_service(srv_type, srv_name, callback)

    def ServiceProxy(self, srv_name, srv_type):
        client = self.create_client(srv_type, srv_name)

        def call(req, timeout=None):
            future = client.call_async(req)
            rclpy.spin_until_future_complete(self, future, timeout_sec=timeout)
            return future.result()

        return call

    def Timer(self, timer_period, callback):
        return self.create_timer(timer_period, callback)

    def Rate(self, hz):
        return rclpy.rate.Rate(hz, self.get_clock())

    def Duration(self, duration):
        return Duration(seconds=float(duration))

    # ------------------------------------------------------------------
    # Logging helpers
    # ------------------------------------------------------------------
    def _format_log(self, *args):
        if len(args) > 1:
            return args[0] % args[1:]
        return args[0]

    def logdebug(self, *args):
        self.get_logger().debug(self._format_log(*args))

    def loginfo(self, *args):
        self.get_logger().info(self._format_log(*args))

    def logwarn(self, *args):
        self.get_logger().warning(self._format_log(*args))

    def logerr(self, *args):
        self.get_logger().error(self._format_log(*args))

    def logfatal(self, *args):
        self.get_logger().fatal(self._format_log(*args))

    # ------------------------------------------------------------------
    def spin(self):
        try:
            rclpy.spin(self)
        finally:
            for cb in self._shutdown_callbacks:
                cb()
            rclpy.shutdown()
