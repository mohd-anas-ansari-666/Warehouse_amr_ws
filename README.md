# Warehouse AMR — ROS2 Humble Simulation

A complete **Autonomous Mobile Robot (AMR)** warehouse simulation built
from scratch using ROS2 Humble, Gazebo Classic, SLAM Toolbox, and
Navigation2. The robot performs full autonomous navigation — it maps
the environment, localises itself, plans paths, and avoids obstacles
to reach any goal set in RViz2.

---

## Demo

The robot navigating autonomously through the warehouse,
avoiding shelf racks and box obstacles to reach a goal set in RViz2.

---

## Features

- **Differential-drive AMR** with 360° 2D LiDAR
- **Warehouse environment** — walls, shelf racks, narrow corridors,
  scattered box obstacles
- **SLAM Toolbox** — builds occupancy grid map via teleoperation
- **AMCL localisation** — particle filter localisation on saved map
- **Navigation2** — global path planning (NavFn/A*) + local trajectory
  control (DWB) + recovery behaviours
- **Full RViz2 workflow** — visualise map, costmaps, laser scan,
  robot model, and planned path

---

## Tech Stack

| Component | Technology |
|---|---|
| ROS2 distro | Humble Hawksbill |
| Simulator | Gazebo Classic 11 |
| Robot description | URDF / Xacro |
| Build system | ament_python |
| SLAM | SLAM Toolbox (async) |
| Localisation | AMCL |
| Navigation | Navigation2 (Nav2) |
| Visualisation | RViz2 |
| OS | Ubuntu 22.04 LTS |

---

## Project Structure

```
warehouse_amr_ws/
└── src/
├── amr_description/    # Robot URDF/Xacro, meshes, display launch
├── amr_gazebo/         # Warehouse world file, Gazebo launch
├── amr_navigation/     # SLAM + Nav2 params, maps, nav launch
└── amr_bringup/        # Single-command full system launch
```

---

## Installation

### Prerequisites

Ubuntu 22.04 + ROS2 Humble installed. If not:
```bash
# ROS2 Humble install (abbreviated)
sudo apt install ros-humble-desktop
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
```

### Install dependencies

```bash
sudo apt update && sudo apt install -y \
  ros-humble-gazebo-ros-pkgs \
  ros-humble-slam-toolbox \
  ros-humble-navigation2 \
  ros-humble-nav2-bringup \
  ros-humble-robot-localization \
  ros-humble-joint-state-publisher \
  ros-humble-joint-state-publisher-gui \
  ros-humble-robot-state-publisher \
  ros-humble-xacro \
  ros-humble-teleop-twist-keyboard \
  ros-humble-tf2-tools \
  ros-humble-rviz2 \
  ros-humble-nav2-behaviors \
  python3-colcon-common-extensions
```

### Clone and build

```bash
git clone https://github.com/mohd-anas-ansari-666/warehouse_amr_ws.git
cd warehouse_amr_ws
colcon build --symlink-install
source install/setup.bash
```

---

## Quick Start

### 1. Launch Gazebo simulation

```bash
# Terminal 1
ros2 launch amr_gazebo gazebo.launch.py
```

Wait for: `Spawn status: Successfully spawned entity [warehouse_amr]`

### 2. Launch Navigation2

```bash
# Terminal 2
ros2 launch amr_navigation navigation.launch.py
```

Wait for: `Managed nodes are active`

### 3. Set initial pose

```bash
# Terminal 3
ros2 topic pub --once /initialpose \
  geometry_msgs/msg/PoseWithCovarianceStamped '{
  header: {frame_id: "map"},
  pose: {
    pose: {
      position: {x: 0.0, y: 0.0, z: 0.0},
      orientation: {x: 0.0, y: 0.0, z: 0.0, w: 1.0}
    },
    covariance: [0.25,0,0,0,0,0,0,0.25,0,0,0,0,0,0,0,0,0,0,
                 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0.068]
  }
}'
```

Or use **2D Pose Estimate** button in RViz2.

### 4. Send a navigation goal

```bash
# Terminal 4
ros2 action send_goal /navigate_to_pose \
  nav2_msgs/action/NavigateToPose "{
  pose: {
    header: {frame_id: 'map'},
    pose: {
      position: {x: 2.0, y: 2.5, z: 0.0},
      orientation: {w: 1.0}
    }
  }
}"
```

Or use **2D Goal Pose** button in RViz2.

---

## SLAM Mapping (building a new map)

If you want to remap the warehouse from scratch:

```bash
# Terminal 1 — Gazebo
ros2 launch amr_gazebo gazebo.launch.py

# Terminal 2 — SLAM Toolbox
ros2 launch amr_navigation slam.launch.py

# Terminal 3 — Teleop
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

Drive the robot around the entire warehouse. When done, save the map:

```bash
cd ~/warehouse_amr_ws/src/amr_navigation/maps/
ros2 run nav2_map_server map_saver_cli \
  -f warehouse_map \
  --ros-args -p use_sim_time:=true
```

Then rebuild:
```bash
cd ~/warehouse_amr_ws
colcon build --symlink-install --packages-select amr_navigation
```

---

## RViz2 Configuration

| Display | Topic | Purpose |
|---|---|---|
| Map | `/map` | Saved warehouse map |
| Map | `/global_costmap/costmap` | Inflated global obstacles |
| Map | `/local_costmap/costmap` | Rolling local obstacle window |
| LaserScan | `/scan` | Live LiDAR readings |
| RobotModel | `/robot_description` | 3D robot visualisation |
| Path | `/plan` | Planned route to goal |
| PoseArray | `/particle_cloud` | AMCL localisation particles |

**Important:** Set all Map displays to `Durability Policy: Transient Local`

---

## Warehouse Environment

| Feature | Specification |
|---|---|
| Dimensions | 20m × 16m |
| Walls | 3m high, 0.3m thick |
| Shelf racks | 8 rows × 3 units, 1.8m tall |
| Box obstacles | 6 scattered boxes + 1 blocking post |
| Entry/exit | 2m gap in south wall |
| Robot spawn | Centre (0, 0, 0) |

---

## Robot Specification

| Component | Specification |
|---|---|
| Drive type | Differential drive |
| Chassis | 0.5m × 0.3m × 0.15m |
| Wheel separation | 0.35m |
| Wheel radius | 0.075m |
| LiDAR | 360°, 12m range, 10Hz |
| Max speed | 0.20 m/s |
| Max turn rate | 0.80 rad/s |

---

## Troubleshooting

**Robot not moving after goal set**
```bash
# Check cmd_vel is publishing
ros2 topic echo /cmd_vel
# Check robot responds manually
ros2 topic pub --once /cmd_vel geometry_msgs/msg/Twist \
  '{linear: {x: 0.2}}'
```

**Map not appearing in RViz2**
- Set Map display → `Durability Policy: Transient Local`
- Set Fixed Frame to `odom` first, then switch to `map` after
  initial pose is set

**`map` frame does not exist**
- AMCL needs an initial pose first
- Run the `ros2 topic pub --once /initialpose` command above

**Goal aborted immediately**
- Check BT XML path in `nav2_params.yaml`:
```yaml
  default_nav_to_pose_bt_xml: "/opt/ros/humble/share/nav2_bt_navigator/
    behavior_trees/navigate_to_pose_w_replanning_and_recovery.xml"
```

**Gazebo running slow**
- Normal on laptops — reduce physics iterations in `warehouse.world`
- Use shorter navigation goals (< 3m) for reliable completion

---

## Package Dependencies

```
amr_bringup
├── amr_description
├── amr_gazebo
└── amr_navigation
```

---

## License

Apache 2.0 — see [LICENSE](LICENSE)

---

## Author

Built as a complete learning project following a structured
10-phase mentored build process covering all aspects of ROS2
autonomous mobile robotics.