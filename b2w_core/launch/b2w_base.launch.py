import os
from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch.conditions import IfCondition
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    ld = LaunchDescription()

    ld.add_action(DeclareLaunchArgument(
        'video_enable',
        default_value='false',
        description='是否启用视频功能'
    ))

    ld.add_action(DeclareLaunchArgument(
        'tcp_enable',
        default_value='false',
        description='是否启用TCP转发功能'
    ))

    ld.add_action(DeclareLaunchArgument(
        'tcp_host',
        default_value='127.0.0.1',
        description='TCP服务器主机地址'
    ))

    ld.add_action(DeclareLaunchArgument(
        'tcp_port',
        default_value='5432',
        description='TCP服务器端口'
    ))

    ld.add_action(DeclareLaunchArgument(
        'target_fps',
        default_value='30',
        description='目标帧率'
    ))

    ld.add_action(DeclareLaunchArgument(
        'image_topic',
        default_value='/camera/image_raw',
        description='图像发布话题'
    ))

    ld.add_action(DeclareLaunchArgument(
        'pose_topic',
        default_value='/utlidar/robot_pose',
        description='B2W pose topic used for odometry/TF'
    ))

    ld.add_action(DeclareLaunchArgument(
        'cmd_vel_topic',
        default_value='/cmd_vel',
        description='Velocity command topic'
    ))

    ld.add_action(DeclareLaunchArgument(
        'sport_request_topic',
        default_value='/api/sport/request',
        description='Unitree sport request topic'
    ))

    ld.add_action(DeclareLaunchArgument(
        'odom_topic',
        default_value='/odom',
        description='Published odometry topic'
    ))

    ld.add_action(DeclareLaunchArgument(
        'odom_frame',
        default_value='odom',
        description='Odometry frame id'
    ))

    ld.add_action(DeclareLaunchArgument(
        'base_frame',
        default_value='base_link',
        description='Robot base frame id'
    ))

    ld.add_action(DeclareLaunchArgument(
        'max_linear_x',
        default_value='0.8',
        description='Maximum absolute forward velocity sent to B2W'
    ))

    ld.add_action(DeclareLaunchArgument(
        'max_linear_y',
        default_value='0.5',
        description='Maximum absolute lateral velocity sent to B2W'
    ))

    ld.add_action(DeclareLaunchArgument(
        'max_angular_z',
        default_value='1.0',
        description='Maximum absolute yaw rate sent to B2W'
    ))

    b2w_base_node = Node(
        package='b2w_core',
        executable='b2w_base',
        name='b2w_base',
        output='screen',
        parameters=[{
            'pose_topic': LaunchConfiguration('pose_topic'),
            'cmd_vel_topic': LaunchConfiguration('cmd_vel_topic'),
            'sport_request_topic': LaunchConfiguration('sport_request_topic'),
            'odom_topic': LaunchConfiguration('odom_topic'),
            'odom_frame': LaunchConfiguration('odom_frame'),
            'base_frame': LaunchConfiguration('base_frame'),
            'max_linear_x': ParameterValue(LaunchConfiguration('max_linear_x'), value_type=float),
            'max_linear_y': ParameterValue(LaunchConfiguration('max_linear_y'), value_type=float),
            'max_angular_z': ParameterValue(LaunchConfiguration('max_angular_z'), value_type=float),
        }]
    )

    video_stream_node = Node(
        package='b2w_core',
        executable='video_stream_node.py',
        name='video_stream_node',
        output='screen',
        condition=IfCondition(LaunchConfiguration('video_enable')),
        parameters=[{
            'tcp_enable': LaunchConfiguration('tcp_enable'),
            'tcp_host': LaunchConfiguration('tcp_host'),
            'tcp_port': LaunchConfiguration('tcp_port'),
            'target_fps': LaunchConfiguration('target_fps'),
            'image_topic': LaunchConfiguration('image_topic')
        }]
    )

    ld.add_action(b2w_base_node)
    ld.add_action(video_stream_node)

    return ld
