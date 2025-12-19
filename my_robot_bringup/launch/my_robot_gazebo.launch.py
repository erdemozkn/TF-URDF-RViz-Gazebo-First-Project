from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import Command
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
import os

def generate_launch_description():

    urdf_path = os.path.join(
        FindPackageShare('my_robot_description').find('my_robot_description'),
        'urdf',
        'first_robot.urdf.xacro'
    )

    gazebo_config_path = os.path.join(
        FindPackageShare('my_robot_bringup').find('my_robot_bringup'), 'config', 'gazebo_bridge.yaml'
    )

    robot_description = ParameterValue(
        Command(['xacro ', urdf_path]),
        value_type=str
    )

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description}]
    )

    world_path = os.path.join(
        FindPackageShare('my_robot_bringup').find('my_robot_bringup'), 'worlds', 'new_world.sdf'
    )

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                FindPackageShare('ros_gz_sim').find('ros_gz_sim'),
                'launch',
                'gz_sim.launch.py'
            )
        ),
        launch_arguments={'gz_args': f'{world_path} -r'}.items()
    )

    gazebo_sim = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', 'my_robot',
            '-topic', 'robot_description'
        ],
        output='screen'
    )

    gazebo_bridge = Node(
        package="ros_gz_bridge", executable="parameter_bridge", parameters=[{'config_file' : gazebo_config_path}]
    )

    rviz_config_path = os.path.join(FindPackageShare('my_robot_description').find('my_robot_description'), 'rviz', 'urdf_config.rviz')

    rviz2 = Node(package='rviz2', executable='rviz2', arguments=['-d', rviz_config_path])

    return LaunchDescription([
        gazebo,
        robot_state_publisher,
        gazebo_sim,
        rviz2,
        gazebo_bridge
    ])
