import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('mobile_robot_lab5')

    urdf_path = os.path.join(pkg_share, 'urdf', 'mobile_robot.urdf')
    world_path = os.path.join(pkg_share, 'worlds', 'training_room.sdf')
    bridge_config = os.path.join(pkg_share, 'config', 'gz_bridge.yaml')

    with open(urdf_path, 'r', encoding='utf-8') as f:
        robot_description = f.read()

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description}]
    )

    gazebo = ExecuteProcess(
        cmd=['gz', 'sim', '-r', world_path],
        output='screen'
    )

    spawn_robot = ExecuteProcess(
        cmd=[
            'ros2', 'run', 'ros_gz_sim', 'create',
            '-name', 'mobile_robot',
            '-topic', 'robot_description',
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.12'
        ],
        output='screen'
    )

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        name='ros_gz_bridge',
        output='screen',
        parameters=[{'config_file': bridge_config}]
    )

    wheel_controller = Node(
        package='mobile_robot_lab5',
        executable='wheel_controller',
        name='wheel_controller',
        output='screen',
        parameters=[{
            'wheel_radius': 0.06,
            'wheel_separation': 0.36,
            'cmd_timeout': 0.5,
            'publish_rate': 50.0,
        }]
    )

    return LaunchDescription([
        robot_state_publisher,
        gazebo,
        spawn_robot,
        bridge,
        wheel_controller,
    ])
