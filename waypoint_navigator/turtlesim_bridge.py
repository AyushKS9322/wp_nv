import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from turtlesim.msg import Pose
import math

class TurtlesimBridge(Node):
    def __init__(self):
        super().__init__("turtlesim_bridge")

        self.pose_subscription = self.create_subscription(
            Pose,
            '/turtle1/pose',
            self.pose_callback,
            10
        )
        self.odom_publisher = self.create_publisher(Odometry,'/odom',10)

        self.cmd_subscription = self.create_subscription(
            Twist,
            '/cmd_vel', 
            self.cmd_callback,
            10)
        self.turtle_cmd_publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)

    def pose_callback(self, msg):
        odom = Odometry()
        odom.header.stamp = self.get_clock().now().to_msg()
        odom.header.frame_id = 'odom'
        odom.child_frame_id = 'base_link'
        
        odom.pose.pose.position.x = msg.x
        odom.pose.pose.position.y = msg.y
        odom.pose.pose.position.z = 0.0

        qz=math.sin(msg.theta/2.0)
        qw=math.cos(msg.theta/2.0)

        odom.pose.pose.orientation.x = 0.0
        odom.pose.pose.orientation.y = 0.0
        odom.pose.pose.orientation.z = qz
        odom.pose.pose.orientation.w = qw

        self.odom_publisher.publish(odom)

    def cmd_callback(self, msg):
        self.turtle_cmd_publisher.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    bridge = TurtlesimBridge()
    try:
        rclpy.spin(bridge)
    except KeyboardInterrupt:
        pass
    finally:
        bridge.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()
