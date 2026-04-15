import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class TurtleController(Node):
    def __init__(self):
        super().__init__('turtle_controller')

        self.subscription = self.create_subscription(
            Twist,
            '/cmd_vel',
            self.callback,
            10
        )

        self.publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)

    def callback(self, msg):
        command = Twist()
        command.linear.x = msg.linear.x
        command.angular.z = msg.angular.z

        self.publisher.publish(command)


def main(args=None):
    rclpy.init(args=args)
    controller = TurtleController()
    rclpy.spin(controller)
    controller.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
