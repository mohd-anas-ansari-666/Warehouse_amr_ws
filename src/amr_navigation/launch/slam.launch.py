#!/usr/bin/env python3
"""
slam.launch.py
──────────────
Starts SLAM Toolbox in asynchronous online mapping mode.

This launch file assumes Gazebo is ALREADY running with the
robot spawned (from Phase 4). It adds SLAM on top.

What this launches:
  1. slam_toolbox  — the SLAM node (reads /scan, publishes /map)
  2. rviz2         — with a config showing Map + LaserScan + Robot

Usage:
  Terminal 1:  ros2 launch amr_gazebo gazebo.launch.py
  Terminal 2:  ros2 launch amr_navigation slam.launch.py
  Terminal 3:  ros2 run teleop_twist_keyboard teleop_twist_keyboard
"""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():

    pkg_nav = get_package_share_directory('amr_navigation')

    # Path to our SLAM parameters file
    slam_params_file = os.path.join(
        pkg_nav, 'config', 'slam_toolbox_params.yaml')

    # ── Launch arguments ───────────────────────────────────────────
    declare_use_sim_time = DeclareLaunchArgument(
        name='use_sim_time',
        default_value='true',
        description='Use simulation clock from Gazebo'
    )

    use_sim_time = LaunchConfiguration('use_sim_time')

    # ── 1. SLAM Toolbox node ───────────────────────────────────────
    # async_slam_toolbox_node is the asynchronous version.
    # It processes laser scans without blocking — important in
    # simulation where scan delivery can be bursty.
    #
    # The node reads:
    #   /scan          → builds the map
    #   /tf            → tracks robot motion (odom→base_footprint)
    # The node publishes:
    #   /map           → nav_msgs/OccupancyGrid (the map being built)
    #   /map_metadata  → map dimensions and resolution
    #   /tf            → map→odom transform (SLAM's correction to odometry)
    slam_toolbox_node = Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        output='screen',
        parameters=[
            slam_params_file,
            {'use_sim_time': use_sim_time}
        ],
        # Remappings are not needed here because topic names in
        # slam_toolbox_params.yaml already match our robot's topics.
    )

    # ── 2. RViz2 for SLAM visualisation ───────────────────────────
    # We launch RViz2 without a saved config — you'll add panels
    # manually. In Phase 7 we create a permanent RViz config.
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=[],
    )

    return LaunchDescription([
        declare_use_sim_time,
        slam_toolbox_node,
        rviz_node,
    ])