
import rclpy

from rclpy.node import Node

from sensor_msgs.msg import Range


class DistanceSensor(Node):

    def __init__(self):

        super().__init__('distance_sensor')

        self.publisher = self.create_publisher(
            Range,
            '/distance',
            10
        )

        self.values = [5.5, 4.5, 3.7, 2.5]

        self.index = 0

        self.timer = self.create_timer(
            1.0,
            self.publish_distance
        )

    def publish_distance(self):

        message = Range()

        message.range = self.values[self.index]

        self.publisher.publish(message)

        self.get_logger().info(
            f'Distance: {message.range} m'
        )
        self.index += 1

        if self.index >= len(self.values):
            self.index = 0


def main(args=None):

    rclpy.init(args=args)

    node = DistanceSensor()
    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
