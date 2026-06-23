from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch.conditions import IfCondition
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    ld = LaunchDescription()

    ld.add_action(DeclareLaunchArgument(
        'pose_topic',
        default_value='/utlidar/robot_pose',
        description='B2W pose topic used for odometry and perception'
    ))

    ld.add_action(DeclareLaunchArgument(
        'cloud_input_topic',
        default_value='/utlidar/cloud_deskewed',
        description='B2W point cloud topic used for SLAM'
    ))

    ld.add_action(DeclareLaunchArgument(
        'base_frame',
        default_value='base_link',
        description='Robot base frame id'
    ))

    ld.add_action(DeclareLaunchArgument(
        'odom_frame',
        default_value='odom',
        description='Odometry frame id'
    ))

    # 获取包路径
    b2w_core_dir = get_package_share_directory('b2w_core')
    b2w_navigation_dir = get_package_share_directory('b2w_navigation')
    b2w_slam_dir = get_package_share_directory('b2w_slam')
    b2w_perception_dir = get_package_share_directory('b2w_perception')

    # 设置配置文件路径
    rviz_config_path = os.path.join(b2w_core_dir, 'config', 'default.rviz')

    # 1. 启动基础节点
    b2w_base_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(b2w_core_dir, 'launch', 'b2w_base.launch.py')
        ]),
        launch_arguments={
            'video_enable': 'true',
            'image_topic': '/camera/image_raw',
            'tcp_enable': 'true',
            'tcp_host': '127.0.0.1',
            'tcp_port': '5432',
            'target_fps': '30',
            'pose_topic': LaunchConfiguration('pose_topic'),
            'base_frame': LaunchConfiguration('base_frame'),
            'odom_frame': LaunchConfiguration('odom_frame'),
        }.items()
    )

    # 2. 启动点云处理节点
    pointcloud_process_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(b2w_perception_dir, 'launch', 'b2w_pointcloud_process.launch.py')
        ]),
        launch_arguments={
            'cloud_input_topic': LaunchConfiguration('cloud_input_topic'),
            'pose_topic': LaunchConfiguration('pose_topic'),
            'cloud_output_frame': LaunchConfiguration('odom_frame'),
            'scan_target_frame': LaunchConfiguration('base_frame'),
        }.items()
    )

    # 3. 启动SLAM工具箱
    slam_toolbox_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(b2w_slam_dir, 'launch', 'b2w_slamtoolbox.launch.py')
        ])
    )

    # 4. 启动导航系统
    nav2_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(b2w_navigation_dir, 'launch', 'b2w_nav2.launch.py')
        ])
    )

    # 5. 启动可视化工具
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config_path],
        output='screen'
    )

    ld.add_action(b2w_base_launch)
    ld.add_action(pointcloud_process_launch)
    ld.add_action(slam_toolbox_launch)
    ld.add_action(nav2_launch)
    ld.add_action(rviz_node)

    return ld
