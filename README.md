# Waypoint Navigator

A ROS 2 package implementing waypoint-based navigation for differential drive robots using a state machine controller.

## Requirements

* Ubuntu 22.04 LTS
* ROS 2 Jazzy Jalisco
* Python 3.10+

## Build

```bash
cd ~/ros2_ws
source /opt/ros/jazzy/setup.bash
colcon build --packages-select waypoint_navigator
source install/setup.bash
```

## Running

**With TurtleSim:**
```bash
# Terminal 1
ros2 run turtlesim turtlesim_node

# Terminal 2
ros2 run waypoint_navigator navigator
```

**Without TurtleSim:**
```bash
ros2 run waypoint_navigator navigator
```

## Configuration

Edit `config/waypoints.yaml` to set waypoints and parameters:

```yaml
waypoints:
  - x: 1.0
    y: 0.0
  - x: 1.0
    y: 1.0
  - x: 0.0
    y: 1.0
  - x: 0.0
    y: 0.0

tolerance: 0.15
angular_speed: 0.4
linear_speed: 0.25
angle_threshold: 0.05
```

## Parameters

- `tolerance`: Distance to waypoint (meters)
- `angular_speed`: Rotation speed (rad/s)
- `linear_speed`: Forward speed (m/s)
- `angle_threshold`: Rotation precision (radians)

## Topics

- Subscribe: `/odom`
- Publish: `/cmd_vel`

