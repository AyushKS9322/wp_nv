import math
import os

from ament_index_python.packages import get_package_share_directory
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import rclpy
from rclpy.node import Node
import yaml

class WaypointController(Node):
    def __init__(self):
        super().__init__("waypoint_controller")

        pkg_share = get_package_share_directory('waypoint_navigator')
        config_path = os.path.join(pkg_share, "config", "waypoints.yaml")

        with open(config_path) as f:
            config = yaml.safe_load(f)

        self.waypoints = config["waypoints"]
        self.tolerance = config.get('tolerance', 0.15)
        self.angular_speed = config.get("angular_speed", 0.4)
        self.linear_speed = config.get("linear_speed", 0.25)
        self.angle_threshold = config.get('angle_threshold', 0.05)
        
        self.wp_index = 0
        self.state = 'ROTATE' 
        self.x = 0.0
        self.y = 0.0
        self.yaw = 0.0

        self.pose_subscription = self.create_subscription(
            Odometry,
            "/odom",
            self.odom_callback,
            10,
        )

        self.cmd_vel = self.create_publisher(Twist, '/cmd_vel', 10)

        self.timer = self.create_timer(0.05, self.control_loop)

    def odom_callback(self, msg):
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y

        qx = msg.pose.pose.orientation.x
        qy = msg.pose.pose.orientation.y
        qz = msg.pose.pose.orientation.z
        qw = msg.pose.pose.orientation.w
        
        siny_cosp = 2.0 * (qw*qz + qx*qy)
        cosy_cosp = 1.0 - 2.0 * (qy*qy + qz*qz)
        self.yaw = math.atan2(siny_cosp, cosy_cosp)

    def control_loop(self):
        if self.state == "DONE": return

        waypoint=self.waypoints[self.wp_index]
        target_x = waypoint['x']
        target_y = waypoint['y']

        dx = target_x - self.x
        dy = target_y - self.y
        
        distance = math.sqrt(dx*dx + dy*dy)
        target_angle = math.atan2(dy, dx)
        
        angle_diff = target_angle - self.yaw
        angle_error = math.atan2(math.sin(angle_diff), math.cos(angle_diff))

        cmd = Twist()

        kp_linear=0.5
        kp_angular=2.0

        if self.state == 'ROTATE':
            if abs(angle_error) > self.angle_threshold:
                spin_speed = kp_angular * angle_error
                
                if spin_speed > self.angular_speed:
                    spin_speed = self.angular_speed
                if spin_speed < -self.angular_speed:
                    spin_speed = -self.angular_speed
                    
                cmd.angular.z = spin_speed
            else:
                self.state = "MOVE"

        elif self.state == 'MOVE':
            if distance > self.tolerance:
                fwd_speed = kp_linear * distance
                
                if fwd_speed > self.linear_speed: fwd_speed = self.linear_speed
                if fwd_speed < -self.linear_speed: fwd_speed = -self.linear_speed
                    
                cmd.linear.x = fwd_speed
                
                cmd.angular.z=kp_angular * angle_error * 0.5 
            else:
                self.state = "STOP"

        elif self.state == 'STOP':
            self.wp_index += 1
            
            if self.wp_index >= len(self.waypoints):
                self.state = 'DONE'
                print("Finished navigating all waypoints!")
            else:
                self.state = 'ROTATE'

        self.cmd_vel.publish(cmd)

def main(args=None):
    rclpy.init(args=args)
    controller = WaypointController()
    try:
        rclpy.spin(controller)
    except KeyboardInterrupt:
        pass
    finally:
        controller.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
