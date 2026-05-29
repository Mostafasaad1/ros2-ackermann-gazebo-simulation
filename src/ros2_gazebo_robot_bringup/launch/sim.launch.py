import os
import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import ExecuteProcess, IncludeLaunchDescription, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    pkg_description = get_package_share_directory("ros2_gazebo_robot_description")
    pkg_bringup = get_package_share_directory("ros2_gazebo_robot_bringup")
    pkg_world = get_package_share_directory("ros2_gazebo_robot_world")
    pkg_ros_gz_sim = get_package_share_directory("ros_gz_sim")

    world_path = os.path.join(pkg_world, "worlds", "custom.sdf")
    urdf_path = os.path.join(pkg_description, "urdf", "robot.urdf.xacro")
    
    # Process Xacro to get the raw XML string
    robot_description_config = xacro.process_file(urdf_path)
    robot_description_xml = robot_description_config.toxml()

    robot_state_publisher_node = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        name="robot_state_publisher",
        output="screen",
        parameters=[{"robot_description": robot_description_xml}],
    )

    gazebo_server = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, "launch", "gz_sim.launch.py")
        ),
        launch_arguments={
            "gz_args": f"-r -v4 {world_path}",
            "on_exit_shutdown": "true",
        }.items(),
    )



    spawn_robot = Node(
        package="ros_gz_sim",
        executable="create",
        name="spawn_robot",
        output="screen",
        arguments=[
            "-topic",
            "/robot_description",
            "-name",
            "ros2_gazebo_robot",
            "-x",
            "0.0",
            "-y",
            "0.0",
            "-z",
            "0.2",
        ],
    )

    spawn_controllers = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["ackermann_steering_controller"],
        output="screen",
    )

    spawn_joint_broadcaster = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_state_broadcaster"],
        output="screen",
    )

    # Delay spawning controllers until after spawn_robot exits
    load_joint_state_broadcaster = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=spawn_robot,
            on_exit=[spawn_joint_broadcaster],
        )
    )

    load_ackermann_controller = RegisterEventHandler(
        event_handler=OnProcessExit(
            target_action=spawn_robot,
            on_exit=[spawn_controllers],
        )
    )

    # ros_gz_bridge for topic bridging
    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        name="ros_gz_bridge",
        output="screen",
        arguments=[
            "/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock",
            "/cmd_vel@geometry_msgs/msg/Twist@gz.msgs.Twist",
            "/scan@sensor_msgs/msg/LaserScan@gz.msgs.LaserScan",
            "/camera/image_raw@sensor_msgs/msg/Image@gz.msgs.Image",
            "/camera/camera_info@sensor_msgs/msg/CameraInfo@gz.msgs.CameraInfo",
            "/tf@tf2_msgs/msg/TFMessage@gz.msgs.Pose_V",
        ],
        remappings=[
            ("/tf", "/tf"),
        ],
    )

    twist_stamper = Node(
        package="ros2_gazebo_robot_bringup",
        executable="twist_stamper.py",
        name="twist_stamper",
        output="screen",
        parameters=[{"use_sim_time": True}]
    )

    return LaunchDescription(
        [
            robot_state_publisher_node,
            gazebo_server,
            bridge,
            twist_stamper,
            spawn_robot,
            load_joint_state_broadcaster,
            load_ackermann_controller,
        ]
    )
