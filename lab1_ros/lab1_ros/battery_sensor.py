import rclpy

from rclpy.node import Node

from sensor_msgs.msg import BatteryState


class BatterySensor(Node):

    def __init__(self):

        super().__init__('battery_sensor')

        self.publisher = self.create_publisher(
            BatteryState,
            '/battery_state',
            10
        )

        self.values = [1.00, 0.90, 0.80, 0.75]

        self.index = 0

        self.timer = self.create_timer(
            1.0,
            self.publish_battery
        )

    def publish_battery(self):

        message = BatteryState()

        message.percentage = self.values[self.index]

        self.publisher.publish(message)

        self.get_logger().info(
            f'Battery: {message.percentage * 100:.0f} %'
        )

        self.index += 1

        if self.index >= len(self.values):
            self.index = 0


def main(args=None):

    rclpy.init(args=args)

    node = BatterySensor()
    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
