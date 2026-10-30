import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Temperature
class TemperatureSensor(Node):
	def __init__(self):
		super().__init__('temperature_sensor')

		self.publisher = self.create_publisher(
			Temperature,
			'/temperature',
			10
		)
		self.values = [40.5, 52.3, 67.2, 74.9]
		self.index= 0
		self.timer = self.create_timer(
			1.0,
			self.publish_temperature
		)
	def publish_temperature(self):
		message = Temperature()
		message.temperature = self.values[self.index]
		self.publisher.publish(message)
		self.get_logger().info(
			f'Temperature: {message.temperature} ^C'
		)
		self.index += 1
		if self.index >= len(self.values):
			self.index = 0
def main(args=None):
	rclpy.init(args=args)
	node = TemperatureSensor()
	rclpy.spin(node)
	node.destroy_node()
	rclpy.shutdown()
if __name__ == '__main__':
	main()
