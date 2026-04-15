import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import math
import yaml
import os


class State:
    ROTATE = 'ROTATE'
    MOVE = 'MOVE'
    STOP = 'STOP'
    DONE = 'DONE'


class WaypointNavigator(Node):
    def __init__(self):
        super().__init__('waypoint_navigator')

        config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'waypoints.yaml')
        with open(config_path) as f:
            config = yaml.safe_load(f)

        self.waypoints = config['waypoints']
        self.tolerance = config.get('tolerance', 0.15)
        self.angular_speed = config.get('angular_speed', 0.4)
        self.linear_speed = config.get('linear_speed', 0.25)
        self.angle_threshold = config.get('angle_threshold', 0.05)

        self.wp_index = 0
        self.state = State.ROTATE
        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0

        self.subscription = self.create_subscription(
            Odometry,
            '/odom',
            self.odom_callback,
            10
        )

        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)

        self.timer = self.create_timer(0.05, self.control_loop)

        self.get_logger().info('Navigator started')

    def odom_callback(self, msg):
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y

        quaternion = msg.pose.pose.orientation
        qx = quaternion.x
        qy = quaternion.y
        qz = quaternion.z
        qw = quaternion.w

        sin_pitch_cos_roll = 2.0 * (qw * qy - qz * qx)
        cos_pitch_cos_roll = 1.0 - 2.0 * (qy * qy + qx * qx)
        self.yaw = math.atan2(sin_pitch_cos_roll, cos_pitch_cos_roll)

    def control_loop(self):
        if self.state == State.DONE:
            return

        waypoint = self.waypoints[self.wp_index]
        target_x = waypoint['x']
        target_y = waypoint['y']

        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)

        target_angle = math.atan2(dy, dx)
        angle_diff = target_angle - self.yaw
        angle_error = math.atan2(math.sin(angle_diff), math.cos(angle_diff))

        cmd = Twist()

        if self.state == State.ROTATE:
            if abs(angle_error) > self.angle_threshold:
                if angle_error > 0:
                    cmd.angular.z = self.angular_speed
                else:
                    cmd.angular.z = -self.angular_speed
            else:
                self.state = State.MOVE

        elif self.state == State.MOVE:
            if distance > self.tolerance:
                cmd.linear.x = self.linear_speed
                cmd.angular.z = angle_error * 0.5
            else:
                self.state = State.STOP

        elif self.state == State.STOP:
            self.wp_index = self.wp_index + 1
            if self.wp_index >= len(self.waypoints):
                self.state = State.DONE
            else:
                self.state = State.ROTATE

        self.publisher.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    node = WaypointNavigator()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()