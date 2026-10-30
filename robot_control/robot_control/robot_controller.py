import time

import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor


from robot_control_interfaces.srv import SetMode
from robot_control_interfaces.action import MoveDistance



VALID_MODES = ['MANUAL', 'AUTONOMOUS', 'STOP']


class RobotController(Node):

    def __init__(self):
        super().__init__('robot_controller')

        
        self.mode = 'STOP'

        
        self.callback_group = ReentrantCallbackGroup()

        
        self.srv = self.create_service(
            SetMode,
            '/set_mode',
            self.handle_set_mode,
            callback_group=self.callback_group
        )

        
        self.action_server = ActionServer(
            self,
            MoveDistance,
            '/move_distance',
            execute_callback=self.execute_move,
            goal_callback=self.handle_goal,
            cancel_callback=self.handle_cancel,
            callback_group=self.callback_group
        )

        self.get_logger().info('robot_controller started, mode = STOP')

    
    def handle_set_mode(self, request, response):
        mode = request.mode

        if mode in VALID_MODES:
            self.mode = mode
            response.success = True
            response.message = f'Mode changed to {mode}'
            self.get_logger().info(f'Mode changed to {mode}')
        else:
            response.success = False
            response.message = f'Invalid mode: {mode}'
            self.get_logger().warn(f'Invalid mode request: {mode}')

        return response

    
    def handle_goal(self, goal_request):
        distance = goal_request.distance
        speed = goal_request.speed

        
        if self.mode != 'AUTONOMOUS':
            self.get_logger().warn('Goal rejected: robot is not in AUTONOMOUS mode')
            return GoalResponse.REJECT

        if distance <= 0.0:
            self.get_logger().warn('Goal rejected: distance must be > 0')
            return GoalResponse.REJECT

        if speed <= 0.0:
            self.get_logger().warn('Goal rejected: speed must be > 0')
            return GoalResponse.REJECT

        if speed > 1.0:
            self.get_logger().warn('Goal rejected: speed must be <= 1.0 m/s')
            return GoalResponse.REJECT

        self.get_logger().info(
            f'Goal accepted: distance={distance} m, speed={speed} m/s'
        )
        return GoalResponse.ACCEPT

    
    def handle_cancel(self, goal_handle):
        self.get_logger().info('Cancel request received')
        return CancelResponse.ACCEPT

    
    def execute_move(self, goal_handle):
        distance = goal_handle.request.distance
        speed = goal_handle.request.speed

        traveled = 0.0
        dt = 0.1   

        feedback = MoveDistance.Feedback()

        while traveled < distance:

            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                result = MoveDistance.Result()
                result.success = False
                result.message = 'Movement canceled'
                self.get_logger().info('Movement canceled')
                return result


            traveled += speed * dt
            if traveled > distance:
                traveled = distance

            progress = (traveled / distance) * 100.0

            feedback.traveled_distance = traveled
            feedback.progress = progress
            goal_handle.publish_feedback(feedback)

            self.get_logger().info(
                f'Traveled: {traveled:.2f} m, progress: {progress:.1f} %'
            )

            time.sleep(dt)


        goal_handle.succeed()
        result = MoveDistance.Result()
        result.success = True
        result.message = 'Movement completed'
        self.get_logger().info('Movement completed')
        return result


def main(args=None):
    rclpy.init(args=args)

    node = RobotController()

    
    executor = MultiThreadedExecutor()
    executor.add_node(node)

    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
