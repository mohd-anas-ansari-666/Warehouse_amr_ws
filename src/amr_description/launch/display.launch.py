#!/usr/bin/env python3
"""
display.launch.py
-----------------
Purpose: Load the URDF/Xacro, start robot_state_publisher,
         joint_state_publisher_gui (so you can move joints),
         and RViz2 to visualise the robot model.

This is a DEVELOPMENT/DEBUG launch file for Phase 2.
It does NOT start Gazebo.
"""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue  


def generate_launch_description():

    # ── 1. Locate the package's share directory in the install space ──
    # get_package_share_directory looks up the ament index to find where
    # colcon installed this package's share/ folder.
    pkg_share = get_package_share_directory('amr_description')

    # ── 2. Path to our Xacro file ──
    xacro_file = os.path.join(pkg_share, 'urdf', 'amr_robot.urdf.xacro')

    # ── 3. Launch argument: allow overriding the URDF path from CLI ──
    declare_model_arg = DeclareLaunchArgument(
        name='model',
        default_value=xacro_file,
        description='Absolute path to robot URDF/Xacro file'
    )

    # ── 4. Process Xacro → URDF string at launch time ──
    # Command() runs a shell command and captures its output as a string.
    # xacro converts .urdf.xacro → plain .urdf XML that ROS2 nodes consume.
    # ← WRAP Command() in ParameterValue with value_type=str
    robot_description = ParameterValue(
        Command(['xacro ', LaunchConfiguration('model')]),
        value_type=str
    )

    # ── 5. robot_state_publisher ──
    # Reads robot_description parameter (the URDF) + /joint_states topic.
    # Publishes all TF transforms between every link in the robot.
    # RViz2 needs these TF frames to know where each part of the robot is.
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': False,  # No simulation yet
        }]
    )

    # ── 6. joint_state_publisher_gui ──
    # Opens a small GUI window with sliders for each joint.
    # Publishes /joint_states so robot_state_publisher can animate the model.
    # Useful to verify wheel joints are configured correctly.
    joint_state_publisher_gui_node = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        name='joint_state_publisher_gui',
        output='screen',
    )

    # ── 7. RViz2 ──
    # The visualisation tool. No config file yet — we'll configure it manually.
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', os.path.join(pkg_share, 'config', 'display.rviz')]
            if os.path.exists(
                os.path.join(pkg_share, 'config', 'display.rviz')
            ) else [],
    )

    return LaunchDescription([
        declare_model_arg,
        robot_state_publisher_node,
        joint_state_publisher_gui_node,
        rviz_node,
    ])