import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from std_msgs.msg import Float64


class WheelController(Node):
    def __init__(self):
        super().__init__('wheel_controller')

        self.declare_parameter('wheel_radius', 0.06)
        self.declare_parameter('wheel_separation', 0.36)
        self.declare_parameter('cmd_timeout', 0.5)
        self.declare_parameter('publish_rate', 50.0)

        self.wheel_radius = float(self.get_parameter('wheel_radius').value)
        self.wheel_separation = float(self.get_parameter('wheel_separation').value)
        self.cmd_timeout = float(self.get_parameter('cmd_timeout').value)
        publish_rate = float(self.get_parameter('publish_rate').value)

        self.last_linear_x = 0.0
        self.last_angular_z = 0.0
        self.last_cmd_time = self.get_clock().now()

        self.cmd_sub = self.create_subscription(
            Twist,
            '/cmd_vel',
            self.cmd_vel_callback,
            10
        )

        self.left_wheel_pub = self.create_publisher(
            Float64,
            '/left_wheel/cmd_vel',
            10
        )
        self.right_wheel_pub = self.create_publisher(
            Float64,
            '/right_wheel/cmd_vel',
            10
        )

        self.timer = self.create_timer(1.0 / publish_rate, self.control_loop)

    def cmd_vel_callback(self, msg: Twist) -> None:
        self.last_linear_x = float(msg.linear.x)
        self.last_angular_z = float(msg.angular.z)
        self.last_cmd_time = self.get_clock().now()

    def control_loop(self) -> None:
        elapsed_sec = (self.get_clock().now() - self.last_cmd_time).nanoseconds / 1e9
        if elapsed_sec > self.cmd_timeout:
            linear_speed = 0.0
            angular_speed = 0.0
        else:
            linear_speed = self.last_linear_x
            angular_speed = self.last_angular_z

        left_speed = (linear_speed - angular_speed * (self.wheel_separation / 2.0)) / self.wheel_radius
        right_speed = (linear_speed + angular_speed * (self.wheel_separation / 2.0)) / self.wheel_radius

        left_msg = Float64()
        left_msg.data = float(left_speed)

        right_msg = Float64()
        right_msg.data = float(right_speed)

        self.left_wheel_pub.publish(left_msg)
        self.right_wheel_pub.publish(right_msg)


def main(args=None):
    rclpy.init(args=args)
    node = WheelController()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
