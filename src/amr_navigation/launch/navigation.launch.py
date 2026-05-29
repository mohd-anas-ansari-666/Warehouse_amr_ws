#!/usr/bin/env python3
"""
navigation.launch.py
─────────────────────
Launches the full Nav2 stack using the saved warehouse map.

Prerequisites (must be running before this launch):
  - Gazebo with robot spawned  (amr_gazebo gazebo.launch.py)

What this starts:
  1. map_server       — loads warehouse_map.yaml → publishes /map
  2. amcl             — localises robot on the map using /scan
  3. planner_server   — global path planning (NavFn/A*)
  4. controller_server— local trajectory control (DWB)
  5. recoveries_server— spin/backup/wait recovery behaviours
  6. bt_navigator     — behaviour tree mission coordinator
  7. lifecycle_manager— starts all nodes in correct order
  8. rviz2            — visualisation
"""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():

    # ── Package directories ────────────────────────────────────────
    pkg_nav     = get_package_share_directory('amr_navigation')
    pkg_nav2_bringup = get_package_share_directory('nav2_bringup')

    # ── File paths ─────────────────────────────────────────────────
    nav2_params_file = os.path.join(pkg_nav, 'config', 'nav2_params.yaml')

    map_file = os.path.join(pkg_nav, 'maps', 'warehouse_map.yaml')

    # ── Launch arguments ───────────────────────────────────────────
    declare_use_sim_time = DeclareLaunchArgument(
        name='use_sim_time',
        default_value='true',
        description='Use simulation clock'
    )
    declare_map = DeclareLaunchArgument(
        name='map',
        default_value=map_file,
        description='Full path to the map yaml file'
    )
    declare_params = DeclareLaunchArgument(
        name='params_file',
        default_value=nav2_params_file,
        description='Full path to nav2 params yaml file'
    )

    use_sim_time = LaunchConfiguration('use_sim_time')
    map_yaml     = LaunchConfiguration('map')
    params_file  = LaunchConfiguration('params_file')

    # ── 1. Map Server ──────────────────────────────────────────────
    # Reads the .pgm + .yaml map files and publishes nav_msgs/OccupancyGrid
    # on /map. AMCL and the global costmap both subscribe to this.
    map_server = Node(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        output='screen',
        parameters=[
            params_file,
            {'yaml_filename': map_yaml,
             'use_sim_time': use_sim_time}
        ],
    )

    # ── 2. AMCL ────────────────────────────────────────────────────
    # Particle filter localisation. Reads /scan and /map,
    # publishes the map→odom TF transform.
    amcl = Node(
        package='nav2_amcl',
        executable='amcl',
        name='amcl',
        output='screen',
        parameters=[
            params_file,
            {'use_sim_time': use_sim_time}
        ],
    )

    # ── 3. Controller Server ───────────────────────────────────────
    # Runs the DWB local planner at 20Hz.
    # Subscribes to /plan (from planner_server) and /scan,
    # publishes /cmd_vel to drive the robot.
    controller_server = Node(
        package='nav2_controller',
        executable='controller_server',
        name='controller_server',
        output='screen',
        parameters=[
            params_file,
            {'use_sim_time': use_sim_time}
        ],
    )

    # ── 4. Planner Server ──────────────────────────────────────────
    # Runs NavFn global planner.
    # Called once per new goal to compute the full path.
    planner_server = Node(
        package='nav2_planner',
        executable='planner_server',
        name='planner_server',
        output='screen',
        parameters=[
            params_file,
            {'use_sim_time': use_sim_time}
        ],
    )

    # ── 5. Recoveries Server ───────────────────────────────────────
    recoveries_server = Node(
        package='nav2_behaviors',
        executable='behavior_server',
        name='recoveries_server',
        output='screen',
        parameters=[
            params_file,
            {'use_sim_time': use_sim_time}
        ],
    )

    # ── 6. BT Navigator ────────────────────────────────────────────
    # The top-level action server that receives NavigateToPose goals
    # (from RViz2's Nav2 Goal button) and orchestrates the full
    # plan→control→recover pipeline via a behaviour tree.
    bt_navigator = Node(
        package='nav2_bt_navigator',
        executable='bt_navigator',
        name='bt_navigator',
        output='screen',
        parameters=[
            params_file,
            {'use_sim_time': use_sim_time}
        ],
    )

    # ── 7. Lifecycle Manager ───────────────────────────────────────
    # Brings all Nav2 nodes through their lifecycle states in order.
    # Without this, the nodes stay in "unconfigured" and do nothing.
    lifecycle_manager = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_navigation',
        output='screen',
        parameters=[{
            'use_sim_time': use_sim_time,
            'autostart': True,
            'node_names': [
                'map_server',
                'amcl',
                'controller_server',
                'recoveries_server',
                'bt_navigator',
                'planner_server',
            ],
        }],
    )

    # ── 8. RViz2 ───────────────────────────────────────────────────
    # We'll configure this manually in Phase 7.
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=[],
    )

    return LaunchDescription([
        declare_use_sim_time,
        declare_map,
        declare_params,
        map_server,
        amcl,
        controller_server,
        planner_server,
        recoveries_server,
        bt_navigator,
        lifecycle_manager,
        rviz_node,
    ])