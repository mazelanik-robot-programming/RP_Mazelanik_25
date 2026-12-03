# RP_Mazelanik_25 · `ROS` branch

**Robot Programming · Universidad Carlos III de Madrid**

This branch holds my ROS practice work for the Robot Programming course. The game (first
assessment) lives on the [`Game` branch](https://github.com/mazelanikjakub-prog/RP_Mazelanik_25/tree/Game).

## Progress

| Lesson | Hands-on exercise | Where | Status |
|---|---|---|---|
| 7.1–7.2 ROS 1 packages | `catkin_ws` workspace, `robot_info` package (`rospy`, `std_msgs`) | `catkin_ws/src/robot_info` | Done |
| 7.3 Publisher | `talker_node.py` publishing a String at 1 Hz (renamed to `publisher_node.py` in lesson 8) | `scripts/publisher_node.py` | Done |
| 8.1 Subscriber | `subscriber_node.py` | `scripts/subscriber_node.py` | Done |
| 8.2–8.4 Custom msgs | `robotinfo_msgs` package with `RobotInfo.msg`, its `CMakeLists.txt` and `package.xml` | `catkin_ws/src/robotinfo_msgs` | Done |
| 8.5 Publishing custom msgs | Publisher sends `/robot_info_str` (String) and `/robot_info_msg` (RobotInfo); subscriber logs both | `scripts/` | Done |
| 9.1 Server (std_srvs) | `server_node.py`, SetBool on `/robot_info_service` | `scripts/server_node.py` | Done |
| 9.2 Client from terminal | `rosservice call /robot_info_service "data: true"` | (terminal only) | Done |
| 9.3 Client node (std_srvs) | `client_node.py`, `send_request()` | `scripts/client_node.py` | Done |
| 9.4 Custom service | `GetLocation.srv`; publisher serves `/robot_info_get_location`, client calls it | `robotinfo_msgs/srv`, `scripts/` | Done |
| 9.5 Launchers | `robot_info_launcher.launch` starts all four nodes | `launch/robot_info_launcher.launch` | Done |
| 9.6 Parameters | `rate` and `robot_name` parameters in the launcher | | Not started |
| 10–11 ROS 2 Foxy | Install, `robot_info2` package, linters, rosbag | | Not started |

## Layout

```
catkin_ws/
└── src/
    ├── robot_info/            # Python nodes
    │   ├── CMakeLists.txt
    │   ├── package.xml
    │   ├── launch/
    │   │   └── robot_info_launcher.launch
    │   └── scripts/
    │       ├── publisher_node.py   # String + RobotInfo publisher, GetLocation server
    │       ├── subscriber_node.py  # logs /robot_info_str and /robot_info_msg
    │       ├── server_node.py      # std_srvs/SetBool server
    │       └── client_node.py      # SetBool + GetLocation client
    └── robotinfo_msgs/        # custom message and service definitions
        ├── CMakeLists.txt
        ├── package.xml
        ├── msg/RobotInfo.msg
        └── srv/GetLocation.srv
```

## Build and run (ROS Noetic, Ubuntu 20.04)

Copy or link the two packages into your own workspace (or use this `catkin_ws` directly),
then build from the workspace root:

```bash
cp -r catkin_ws/src/robot_info catkin_ws/src/robotinfo_msgs ~/catkin_ws/src/
cd ~/catkin_ws
catkin_make
source devel/setup.bash
```

Run everything at once with the launcher (it starts `roscore` too):

```bash
roslaunch robot_info robot_info_launcher.launch
```

Or run the nodes one by one, each in its own terminal after `roscore`:

```bash
rosrun robot_info publisher_node.py
rosrun robot_info subscriber_node.py
rosrun robot_info server_node.py
rosrun robot_info client_node.py
rosservice call /robot_info_service "data: true"
rosservice call /robot_info_get_location "robot_name: 'UR10'"
```

## Notes

- The lesson 9.4 slide returns `GetLocationResponse(location=False)` for an unknown robot,
  but `GetLocation.srv` has no `location` field, so that line would raise an error. The
  handler logs a warning and returns a zero pose instead.
- `client_node.py` keeps the lesson 9.3 SetBool call in `main()` as a comment; the lesson 9.4
  step replaces `main()` with the GetLocation call.

## Author

Jakub Mazelanik
