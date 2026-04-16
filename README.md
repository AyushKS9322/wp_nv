# Waypoint Navigator

A ROS 2 package implementing a state machine-based waypoint navigator for standard differential drive robots. This package strictly adheres to standard Odometry conventions and executes smooth proportional (P-control) movement.

## Requirements

* Ubuntu 24.04 LTS (for ROS 2 Jazzy)
* ROS 2 Jazzy Jalisco
* Python 3.12+

## Build

```bash
cd ~/ros2_ws
colcon build --packages-select waypoint_navigator
source install/setup.bash
```

## Running

This package calculates pure navigation math and expects a generic robot interface. 

### Running with a Standard Robot / Simulator (e.g., Gazebo)
```bash
ros2 run waypoint_navigator waypoint_controller
```

### Running with TurtleSim (Visual Testing)
Because `turtlesim` uses non-standard, custom coordinate messages (`turtlesim/Pose`), we have provided a translation bridge node. This allows you to visually test your unmodified `/odom` controller logic using the turtlesim desktop window.

Requires three terminals:
```bash
# Terminal 1: Start Turtlesim
ros2 run turtlesim turtlesim_node

# Terminal 2: Start the translation bridge
source ~/ros2_ws/install/setup.bash
ros2 run waypoint_navigator turtlesim_bridge

# Terminal 3: Start your Odometry Waypoint Controller
source ~/ros2_ws/install/setup.bash
ros2 run waypoint_navigator waypoint_controller
```

## Configuration

Edit `config/waypoints.yaml` to set waypoints and tune kinematic limits:

```yaml
waypoints:
  - x: 8.0
    y: 5.5
  - x: 8.0
    y: 8.0
  - x: 3.0
    y: 8.0
  - x: 3.0
    y: 5.5
  - x: 5.5
    y: 5.5

tolerance: 0.15
angular_speed: 1.0
linear_speed: 1.0
angle_threshold: 0.05
```

## Parameters

- `tolerance`: Target radius stopping threshold (meters)
- `angular_speed`: Max rotational ceiling (rad/s)
- `linear_speed`: Max forward ceiling speed (m/s)
- `angle_threshold`: Rotational alignment precision buffer (radians)

## ROS 2 Topics

**`waypoint_controller` Node:**
- **Subscribes:** `/odom` (nav_msgs/Odometry)
- **Publishes:** `/cmd_vel` (geometry_msgs/Twist)

**`turtlesim_bridge` Node:**
- **Subscribes:** `/turtle1/pose` (turtlesim/Pose) | `/cmd_vel` (geometry_msgs/Twist)
- **Publishes:** `/odom` (nav_msgs/Odometry) | `/turtle1/cmd_vel` (geometry_msgs/Twist)
