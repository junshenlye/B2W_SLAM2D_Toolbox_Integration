# B2W ROS2 Toolbox

[![ROS2](https://img.shields.io/badge/ROS2-Humble-green.svg)](https://docs.ros.org/en/humble/)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Ubuntu%2022.04-orange.svg)](https://ubuntu.com/)

[🇨🇳 中文版 README](./README_zh.md)

A ROS2 toolbox adapted for the Unitree B2W robot, providing SLAM and navigation capabilities for autonomous operation.

If you find this project helpful, please give it a Star ⭐️ to support us!

<div align="center">
  <img src="asset/demo.gif" alt="B2W ROS2 Toolbox Demo" width="100%" style="background-color: #1a1a1a;">
</div>

## 🚀 Features

- **LiDAR Integration**: Real-time point cloud processing and accumulation
- **Camera Support**: GStreamer-based camera capture and streaming
- **SLAM Capabilities**: Integration with SLAM Toolbox for mapping
- **Navigation Stack**: Full Navigation2 integration for autonomous navigation
- **ROS2 Native**: Verified with ROS2 Humble on Ubuntu 22.04

## 📋 Prerequisites

> **⚠️ Note: This fork swaps the sport-mode command client and bundled Unitree ROS2 messages to Unitree's current SDK2 ROS2 B2/B2W API surface. Validate motion behavior on blocks or with wheels unloaded before commanding the robot on the ground.**

Target environment:

- **OS**: Ubuntu 22.04
- **ROS2**: Humble
- **Robot**: Unitree B2W using Unitree SDK2 ROS2 topics
- **Sensor topics**: Defaults expect `/utlidar/robot_pose` and `/utlidar/cloud_deskewed`; override the launch arguments if your B2W sensor stack publishes different topic names.

## 🛠️ Installation

### 1. Install Official Unitree ROS2 Package / SDK2 Runtime

First, install the official Unitree ROS2 package and CycloneDDS setup for the B2W:

```bash
# Follow the official installation guide
# https://github.com/unitreerobotics/unitree_ros2
```

### 2. Install Dependencies

#### ROS2 Packages

```bash
sudo apt-get install python3-colcon-common-extensions \
                     ros-humble-ros-base \
                     ros-humble-navigation2 \
                     ros-humble-nav2-bringup \
                     ros-humble-pcl-ros \
                     ros-humble-tf-transformations \
                     ros-humble-slam-toolbox \
                     ros-humble-cv-bridge \
                     ros-humble-laser-geometry \
                     ros-humble-tf2-sensor-msgs \
                     ros-humble-message-filters \
                     ros-humble-rclcpp-components \
                     ros-humble-rosidl-generator-dds-idl
```

### 3. Build the Workspace

```bash
# Create workspace
mkdir -p b2w_ros2_ws/src
cd b2w_ros2_ws/src

# Clone repository
git clone https://github.com/andy-zhuo-02/b2w_ros2_toolbox.git

# Build
cd ..
colcon build
```

## 🎯 Usage

### Quick Start

```bash
# Source the workspace
source install/setup.bash

# Launch the robot
ros2 launch b2w_core b2w_startup.launch.py
```

If your B2W publishes different lidar or pose topics:

```bash
ros2 launch b2w_core b2w_startup.launch.py \
  pose_topic:=/your/pose_topic \
  cloud_input_topic:=/your/pointcloud_topic
```

### SLAM Operations

- **Map Serialization**: Save generated maps for later use
- **Map Deserialization**: Load previously saved maps

### Navigation

1. Open RViz2
2. Select the 'Navigation2 Goal' button
3. Click on the map to set navigation goals
4. Drag to adjust the target orientation

## 🔧 Development

### Frame Reference

| Frame          | Description     | Source                      |
| -------------- | --------------- | --------------------------- |
| `/odom`      | Odometry frame  | Unitree B2W odometry topic  |
| `/map`       | Map frame       | SLAM Toolbox                |
| `/base_link` | Base link frame | Unitree B2W odometry topic |

### ROS Topics

#### Publishers

| Component           | Topic                       | Type        | Frame     |
| ------------------- | --------------------------- | ----------- | --------- |
| Robot Pose          | `/utlidar/robot_pose`     | PoseStamped | `/odom` |
| LiDAR (Unitree)     | `/utlidar/cloud_deskewed` | PointCloud2 | `/odom` |
| LiDAR (Accumulated) | `/trans_cloud`            | PointCloud2 | `/odom` |
| Camera Image        | `/camera/image_raw`       | Image       | -         |

#### Subscribers

| Component        | Topic        | Type  | Frame        |
| ---------------- | ------------ | ----- | ------------ |
| Velocity Command | `/cmd_vel`   | Twist | `/base_link` |

## 🤝 Contributing

We welcome contributions! Please feel free to submit issues and pull requests.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Unitree Robotics for the SDK2 ROS2 packages and B2W platform
- ROS2 community for the excellent navigation and SLAM tools
- Contributors and users of this toolbox

## 📞 Support

If you encounter any issues or have questions, please:

1. Check the [Issues](https://github.com/andy-zhuo-02/b2w_ros2_toolbox/issues) page
2. Create a new issue with detailed information
3. Include system information and error logs

---

**Note**: This is an unofficial toolbox and is not affiliated with Unitree Robotics.
