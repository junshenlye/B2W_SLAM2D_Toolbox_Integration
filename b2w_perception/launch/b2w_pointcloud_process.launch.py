from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            'cloud_input_topic',
            default_value='/utlidar/cloud_deskewed',
            description='B2W point cloud topic to accumulate'
        ),
        DeclareLaunchArgument(
            'pose_topic',
            default_value='/utlidar/robot_pose',
            description='B2W pose topic used by perception nodes'
        ),
        DeclareLaunchArgument(
            'cloud_output_frame',
            default_value='odom',
            description='Frame id for accumulated point cloud output'
        ),
        DeclareLaunchArgument(
            'scan_target_frame',
            default_value='base_link',
            description='Frame id for generated LaserScan output'
        ),
        Node(
            package='b2w_perception', executable='cloud_accumulation',
            remappings=[
                ('cloud', '/trans_cloud')
                ],
            parameters=[{
                'input_topic': LaunchConfiguration('cloud_input_topic'),
                'output_topic': 'cloud',
                'output_frame': LaunchConfiguration('cloud_output_frame')
            }],
            name='cloud_accumulation'
        ),
        Node(
            package='b2w_perception', executable='pointcloud_to_laserscan_node',
            remappings=[
                ('cloud_in', '/trans_cloud'), 
                ('scan', '/scan')
                ],
            parameters=[{
                'target_frame': LaunchConfiguration('scan_target_frame'),
                'pose_topic': LaunchConfiguration('pose_topic'),
                'transform_tolerance': 0.01,
                'min_height': -0.1,
                'max_height': 1.0,
                'angle_min': -3.14,  # -M_PI/2
                'angle_max': 3.14,  # M_PI/2
                'angle_increment': 0.0087,  # M_PI/360.0
                'scan_time': 0.25,
                'range_min': 0.10,
                'range_max': 20.0,
                'use_inf': True,
                'inf_epsilon': 1.0
            }],
            name='pointcloud_to_laserscan_node'
        )
    ])
