#include <rclcpp/rclcpp.hpp>
#include <geometry_msgs/msg/pose_stamped.hpp>
#include <geometry_msgs/msg/point_stamped.hpp>
#include <geometry_msgs/msg/twist.hpp>
#include <tf2_ros/transform_broadcaster.h>
#include <geometry_msgs/msg/transform_stamped.hpp>
#include <nav_msgs/msg/odometry.hpp>
#include <tf2/LinearMath/Matrix3x3.h>
#include <tf2/LinearMath/Quaternion.h>
#include <mutex>
#include <cmath>
#include <algorithm>
#include <array>
#include <string>

// For real robot
#include "unitree_api/msg/request.hpp"
#include "common/ros2_sport_client.h"

using namespace std::chrono_literals;

class B2WBase : public rclcpp::Node {
public:
    B2WBase() : Node("b2w_base") {
        pose_topic_ = declare_parameter<std::string>("pose_topic", "/utlidar/robot_pose");
        cmd_vel_topic_ = declare_parameter<std::string>("cmd_vel_topic", "/cmd_vel");
        sport_request_topic_ = declare_parameter<std::string>("sport_request_topic", "/api/sport/request");
        odom_topic_ = declare_parameter<std::string>("odom_topic", "/odom");
        odom_frame_ = declare_parameter<std::string>("odom_frame", "odom");
        base_frame_ = declare_parameter<std::string>("base_frame", "base_link");
        max_linear_x_ = declare_parameter<double>("max_linear_x", 0.8);
        max_linear_y_ = declare_parameter<double>("max_linear_y", 0.5);
        max_angular_z_ = declare_parameter<double>("max_angular_z", 1.0);

        sport_client_ = std::make_shared<SportClient>();
        
        tf_broadcaster_ = std::make_unique<tf2_ros::TransformBroadcaster>(*this);
        
        pose_sub_ = create_subscription<geometry_msgs::msg::PoseStamped>(
            pose_topic_, 10,
            [this](const geometry_msgs::msg::PoseStamped::SharedPtr msg) {
                handlePose(msg);
            });
            
        cmd_vel_sub_ = create_subscription<geometry_msgs::msg::Twist>(
            cmd_vel_topic_, 10,
            [this](const geometry_msgs::msg::Twist::SharedPtr msg) {
                handleVelocity(msg);
            });
        
        odom_pub_ = create_publisher<nav_msgs::msg::Odometry>(odom_topic_, 10);
        
        sport_pub_ = create_publisher<unitree_api::msg::Request>(sport_request_topic_, 10);

        RCLCPP_INFO(
            get_logger(),
            "B2W base bridge: pose=%s cmd_vel=%s sport_request=%s odom=%s",
            pose_topic_.c_str(),
            cmd_vel_topic_.c_str(),
            sport_request_topic_.c_str(),
            odom_topic_.c_str());
    }

private:
    double clamp(double value, double limit) const {
        return std::max(-limit, std::min(value, limit));
    }

    // 处理位姿消息
    void handlePose(const geometry_msgs::msg::PoseStamped::SharedPtr msg) {
        geometry_msgs::msg::TransformStamped t;
        
        t.header.stamp = this->now();
        t.header.frame_id = odom_frame_;
        t.child_frame_id = base_frame_;
        
        // 设置位置
        t.transform.translation.x = msg->pose.position.x;
        t.transform.translation.y = msg->pose.position.y;
        t.transform.translation.z = msg->pose.position.z;
        
        // 设置旋转
        t.transform.rotation = msg->pose.orientation;
        
        // 发布变换
        tf_broadcaster_->sendTransform(t);

        nav_msgs::msg::Odometry odom_msg;
        odom_msg.header.stamp = t.header.stamp;
        odom_msg.header.frame_id = t.header.frame_id;
        odom_msg.child_frame_id = t.child_frame_id;
        odom_msg.pose.pose = msg->pose;
        odom_pub_->publish(odom_msg);
    }

    void handleVelocity(const geometry_msgs::msg::Twist::SharedPtr msg) {
        const double vx = clamp(msg->linear.x, max_linear_x_);
        const double vy = clamp(msg->linear.y, max_linear_y_);
        const double vyaw = clamp(msg->angular.z, max_angular_z_);

        if (vx == 0.0 && vy == 0.0 && vyaw == 0.0) {
            stopRobot();
            return;
        }

        unitree_api::msg::Request req;
        sport_client_->Move(req, 
                          static_cast<float>(vx),
                          static_cast<float>(vy),
                          static_cast<float>(vyaw));
        sport_pub_->publish(req);
    }

    void stopRobot() {
        unitree_api::msg::Request req;
        sport_client_->StopMove(req);
        sport_pub_->publish(req);
    }

    std::shared_ptr<SportClient> sport_client_;
    std::unique_ptr<tf2_ros::TransformBroadcaster> tf_broadcaster_;
    
    rclcpp::Subscription<geometry_msgs::msg::PoseStamped>::SharedPtr pose_sub_;
    rclcpp::Subscription<geometry_msgs::msg::Twist>::SharedPtr cmd_vel_sub_;
    rclcpp::Publisher<nav_msgs::msg::Odometry>::SharedPtr odom_pub_;
    rclcpp::Publisher<unitree_api::msg::Request>::SharedPtr sport_pub_;

    std::string pose_topic_;
    std::string cmd_vel_topic_;
    std::string sport_request_topic_;
    std::string odom_topic_;
    std::string odom_frame_;
    std::string base_frame_;
    double max_linear_x_;
    double max_linear_y_;
    double max_angular_z_;
};

int main(int argc, char** argv) {
    rclcpp::init(argc, argv);
    rclcpp::spin(std::make_shared<B2WBase>());
    rclcpp::shutdown();
    return 0;
}
