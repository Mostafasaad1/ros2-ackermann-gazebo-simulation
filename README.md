# ROS 2 Ackermann Robot Gazebo Simulation

This repository contains a ROS 2 simulation of an Ackermann steering mobile robot inside the Gazebo Harmonic simulator. It includes URDF/Xacro models, launch files, sensor configurations, and a custom 3D simulation environment.

## Features

- **Ackermann Steering Model**: Configured using the ROS 2 controller framework to simulate car-like steering.
- **Sensor Configurations**: Equipped with a 2D Lidar and an RGB Camera.
- **Custom Environment**: Includes a custom Gazebo world for simulation and testing.
- **Velocity Topic Bridging**: Translates standard Twist messages from the `/cmd_vel` topic into TwistStamped messages suitable for the Ackermann steering controller.

## Repository Structure

The workspace is organized into three ROS 2 packages:

- **ros2_gazebo_robot_description**: Holds the physical, visual, and collision properties of the robot defined in Xacro format, along with meshes and sensor placements.
- **ros2_gazebo_robot_world**: Holds the world definition files (SDF format) and associated 3D models for the simulation environment.
- **ros2_gazebo_robot_bringup**: Handles the integration, configuration parameters (such as the controller parameters), launch utilities, and message translation nodes.

## Prerequisites

To build and run this simulation, the following components must be installed:

- ROS 2 Jazzy Jalisco
- Gazebo Harmonic
- ros-jazzy-ros-gz
- ros-jazzy-gz-ros2-control
- ros-jazzy-ackermann-steering-controller
- ros-jazzy-joint-state-broadcaster

## Installation and Build

Create a Colcon workspace or navigate to an existing one, clone the repository, and build the packages:

```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
# Clone the repository into the src directory
git clone <repository-url> .

# Navigate to the workspace root and build the packages
cd ~/ros2_ws
colcon build --packages-select ros2_gazebo_robot_description ros2_gazebo_robot_world ros2_gazebo_robot_bringup
source install/setup.bash
```

## Running the Simulation

To launch the simulator, spawn the robot, and start the controller nodes, execute the bringup launch file:

```bash
ros2 launch ros2_gazebo_robot_bringup sim.launch.py
```

This launch file performs the following actions:
1. Processes the Xacro robot description and publishes the state.
2. Starts the Gazebo Harmonic server with the custom world.
3. Spawns the robot in the simulation.
4. Loads and activates the `joint_state_broadcaster` and the `ackermann_steering_controller`.
5. Sets up the bidirectional bridge for time, laser scan, camera images, and TF messages.
6. Launches the `twist_stamper` node to bridge velocity commands.

## Controlling the Robot

You can drive the robot by sending standard velocity commands (geometry_msgs/msg/Twist) to the `/cmd_vel` topic. The internal `twist_stamper` node automatically stamps these messages and redirects them to the controller's reference topic.

For example, to command the robot to drive forward and turn left, run:

```bash
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.5, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.5}}"
```

You can also run standard teleoperation packages:

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

## Bridged ROS 2 Topics

The following topics are bridged between ROS 2 and Gazebo for external communication:

- `/cmd_vel` (geometry_msgs/msg/Twist): Command velocity input.
- `/scan` (sensor_msgs/msg/LaserScan): 2D Lidar scan data.
- `/camera/image_raw` (sensor_msgs/msg/Image): RGB camera image feed.
- `/camera/camera_info` (sensor_msgs/msg/CameraInfo): Camera calibration data.
- `/odom` (nav_msgs/msg/Odometry): Robot odometry (handled by the controller).
- `/clock` (rosgraph_msgs/msg/Clock): Simulation clock.
