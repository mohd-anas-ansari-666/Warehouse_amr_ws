#!/usr/bin/env python3
"""
gazebo.launch.py
────────────────
Starts Gazebo Classic with the warehouse world and spawns
the AMR robot. Also starts robot_state_publisher so the
TF tree is available for RViz2 and Nav2.

Nodes launched:
  1. Gazebo server  (gzserver) — physics simulation
  2. Gazebo client  (gzclient) — 3D visualisation GUI
  3. robot_state_publisher    — publishes TF from URDF
  4. spawn_entity             — inserts robot URDF into Gazebo
"""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    ExecuteProcess,
    IncludeLaunchDescription,
)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue  


def generate_launch_description():

    # ── Package share directories ──────────────────────────────────
    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')
    pkg_amr_gazebo = get_package_share_directory('amr_gazebo')
    pkg_amr_description = get_package_share_directory('amr_description')

    # ── File paths ─────────────────────────────────────────────────
    world_file = os.path.join(
        pkg_amr_gazebo, 'worlds', 'warehouse.world')

    xacro_file = os.path.join(
        pkg_amr_description, 'urdf', 'amr_robot.urdf.xacro')

    # ── Launch arguments ───────────────────────────────────────────
    # These can be overridden from CLI:
    #   ros2 launch amr_gazebo gazebo.launch.py use_gui:=false

    declare_use_sim_time = DeclareLaunchArgument(
        name='use_sim_time',
        default_value='true',
        description='Use Gazebo simulation clock'
    )

    declare_use_gui = DeclareLaunchArgument(
        name='use_gui',
        default_value='true',
        description='Set to false to run Gazebo headless (no GUI window)'
    )

    declare_x_pos = DeclareLaunchArgument(
        name='x_pose', default_value='0.0',
        description='Robot spawn X position')

    declare_y_pos = DeclareLaunchArgument(
        name='y_pose', default_value='0.0',
        description='Robot spawn Y position')

    declare_z_pos = DeclareLaunchArgument(
        name='z_pose', default_value='0.20',
        description='Robot spawn Z position (above ground)')

    use_sim_time = LaunchConfiguration('use_sim_time')
    use_gui      = LaunchConfiguration('use_gui')

    # ── 1. Gazebo Server (gzserver) ────────────────────────────────
    # gazebo_ros provides a convenience launch file that handles
    # environment variables and ROS2 bridge setup correctly.
    # We include it rather than calling gzserver directly so that
    # all required Gazebo-ROS2 environment variables are set.
    gzserver = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gzserver.launch.py')
        ),
        launch_arguments={
            'world': world_file,
            'verbose': 'false',
        }.items(),
    )

    # ── 2. Gazebo Client (gzclient) — GUI window ──────────────────
    # Condition on use_gui argument so CI/headless tests can skip it.
    gzclient = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gzclient.launch.py')
        ),
        condition=IfCondition(use_gui),
    )

    # ── 3. robot_state_publisher ──────────────────────────────────
    # Processes the Xacro file → URDF string and stores it as the
    # robot_description parameter. Also publishes TF transforms for
    # all fixed joints (like laser_joint, caster_joint).
    # The wheel TFs come from Gazebo's joint_state_publisher plugin.
    
    robot_description = ParameterValue(
        Command(['xacro ', xacro_file]),
        value_type=str
    )
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': use_sim_time,
        }],
    )

    # ── 4. Spawn the robot into Gazebo ────────────────────────────
    # gazebo_ros provides a spawn_entity.py script that takes the
    # robot_description ROS parameter (published by robot_state_publisher
    # above) and inserts the URDF into the running Gazebo simulation.
    #
    # -entity: the name Gazebo gives this robot model
    # -topic:  where to read the URDF from (robot_state_publisher)
    # -x/y/z:  spawn position in world coordinates
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        name='spawn_amr',
        output='screen',
        arguments=[
            '-entity', 'warehouse_amr',
            '-topic', 'robot_description',
            '-x', LaunchConfiguration('x_pose'),
            '-y', LaunchConfiguration('y_pose'),
            '-z', LaunchConfiguration('z_pose'),
            '-R', '0.0',   # roll
            '-P', '0.0',   # pitch
            '-Y', '0.0',   # yaw — facing +X (east)
        ],
    )

    return LaunchDescription([
        declare_use_sim_time,
        declare_use_gui,
        declare_x_pos,
        declare_y_pos,
        declare_z_pos,
        gzserver,
        gzclient,
        robot_state_publisher,
        spawn_entity,
    ])