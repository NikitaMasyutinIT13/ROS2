import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32

class CpuMonitor(Node):
	def __init__(self):
		super().__init__('cpu_monitor')
		self.publisher = self.create_publisher(
			Float32,
			'/cpu_load',
			10
		)
		self.values = [30.5, 45.0, 52.52, 77.77]
		self.index = 0
		self.timer = self.create_timer(
			1.0,
			self.publish_cpu_load
		)
	def publish_cpu_load(self):
		message = Float32()
		message.data = self.values[self.index]
		self.publisher.publish(message)
		self.get_logger().info(
			f'CPU load: {message.data} %'
		)
		self.index += 1
		if self.index >= len(self.values):
			self.index = 0
def main(args=None):
	rclpy.init(args=args)
	node = CpuMonitor()
	rclpy.spin(node)
	node.destroy_node()
	rclpy.shutdown()
if __name__ == '__main__':
	main()
