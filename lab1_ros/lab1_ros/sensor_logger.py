import rclpy

from rclpy.node import Node

from sensor_msgs.msg import Temperature, Range, BatteryState
from std_msgs.msg import Float32


class SensorLogger(Node):

    def __init__(self):

        super().__init__('sensor_logger')

        self.subscription_temperature = self.create_subscription(
            Temperature,
            '/temperature',
            self.temperature_callback,
            10
        )

        self.subscription_distance = self.create_subscription(
            Range,
            '/distance',
            self.distance_callback,
            10
        )

        self.subscription_battery = self.create_subscription(
            BatteryState,
            '/battery_state',
            self.battery_callback,
            10
        )

        self.subscription_cpu = self.create_subscription(
            Float32,
            '/cpu_load',
            self.cpu_callback,
            10
        )

    def temperature_callback(self, message):
        self.get_logger().info(
            f'Temperature: {message.temperature} °C'
        )

    def distance_callback(self, message):
        self.get_logger().info(
            f'Distance: {message.range} m'
        )

    def battery_callback(self, message):
        self.get_logger().info(
            f'Battery: {message.percentage * 100:.0f} %'
        )

    def cpu_callback(self, message):
        self.get_logger().info(
            f'CPU load: {message.data} %'
        )


def main(args=None):

    rclpy.init(args=args)

    node = SensorLogger()
    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
