# Read a recorded ROS 2 run

This optional adapter operates on an existing bag. It never connects to the ROS graph, publishes velocity commands or changes a controller. The test fixture contains simulated motion. No physical AMR or real bag was used for validation.

## Inputs

Use independent, synchronized motion sources. Topic names are configurable. The defaults below are examples.

| Default topic | Message | Fields |
| --- | --- | --- |
| /wheel/odom | nav_msgs/msg/Odometry | position x and y, quaternion orientation |
| /odom_rf2o | nav_msgs/msg/Odometry | independent scan-matched pose |
| /imu/data | sensor_msgs/msg/Imu | angular velocity z in radians per second |

A raw /scan topic alone cannot supply the two motion estimates. Avoid comparing an already fused odometry output against its own inputs. Both odometry sources must describe the same moving frame, including the same reference point. Their fixed origins may differ. The IMU must already be aligned with body yaw. The adapter uses message header time. It cannot discover a clock offset or perform a TF lookup.

## Convert

Use Python 3.12 in a virtual environment. Run from day-075. Replace the example path and topic names with those in your recording.

```sh
python -m pip install -r ros/requirements.txt
python ros/test_bag.py
python ros/bag_to_csv.py path/to/bag motion.csv --wheel /wheel/odom --scan /odom_rf2o --imu /imu/data
node cli.js diagnose motion.csv > diagnosis.json
```

Select **DriftLens → Load CSV** in the offline app for visual inspection. The output file must be new. The converter reads the selected streams into memory. Use a short recording with 2 to 2,000 seconds of shared time.

## Interpretation

The converter linearly interpolates planar poses at common 100 ms boundaries and uses shortest-arc yaw interpolation. It projects the displacement onto the midpoint heading. This estimates signed forward travel for a planar robot with limited lateral motion. It integrates the gyroscope by the trapezoidal rule, including interior samples. It never extrapolates. A gap over 200 ms or a repeated or decreasing timestamp in any input stream fails validation. Truly missing messages can therefore prevent ingestion. The simulated freeze case represents repeated zero motion increments, which is a different failure mode.

This is offline resampling and can use a bracketing message after each requested timestamp. The CSV model itself only uses the trailing window. Inspect the transformed units and clocks before evaluating any real data.

[Reader API](https://ternaris.gitlab.io/rosbags/topics/highlevel.html) · [Odometry](https://docs.ros.org/en/humble/p/nav_msgs/msg/Odometry.html) · [Imu](https://docs.ros.org/en/humble/p/sensor_msgs/msg/Imu.html)
