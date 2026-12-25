"""Offline-only ROS 2 motion log adapter. No ROS graph or motion commands."""
import argparse
import csv
import math
from bisect import bisect_left, bisect_right
from pathlib import Path

STEP = 100_000_000
GAP = 200_000_000
FIELDS = 'time_s wheel_m scan_m wheel_rad imu_rad scan_rad'.split()


def wrap(angle):
    return math.atan2(math.sin(angle), math.cos(angle))


def yaw(q):
    norm = math.sqrt(q.x*q.x + q.y*q.y + q.z*q.z + q.w*q.w)
    if not .98 <= norm <= 1.02:
        raise ValueError('Invalid orientation quaternion')
    return math.atan2(2*(q.w*q.z + q.x*q.y), norm*norm - 2*(q.y*q.y + q.z*q.z))


def read(path, topics):
    from rosbags.highlevel import AnyReader
    from rosbags.typesys import Stores, get_typestore
    if len(topics) != 3 or len(set(topics)) != 3:
        raise ValueError('Specify three distinct input topics')
    frames, streams = {}, [[], [], []]
    with AnyReader([Path(path)], default_typestore=get_typestore(Stores.ROS2_HUMBLE)) as reader:
        conns = [c for c in reader.connections if c.topic in topics]
        if {c.topic for c in conns} != set(topics):
            raise ValueError('Missing topic. Verify both odometry sources and the IMU.')
        for connection, _, raw in reader.messages(connections=conns):
            i = topics.index(connection.topic)
            expected = 'sensor_msgs/msg/Imu' if i == 2 else 'nav_msgs/msg/Odometry'
            if connection.msgtype != expected:
                raise ValueError(f'{connection.topic} must be {expected}')
            msg = reader.deserialize(raw, expected)
            stamp = msg.header.stamp
            t = stamp.sec*1_000_000_000 + stamp.nanosec
            if i == 2:
                if msg.angular_velocity_covariance[0] == -1:
                    raise ValueError('IMU angular velocity marked unavailable')
                entry = (t, msg.angular_velocity.z)
                frame = (msg.header.frame_id,)
            else:
                pose = msg.pose.pose
                entry = (t, pose.position.x, pose.position.y, yaw(pose.orientation))
                frame = (msg.header.frame_id, msg.child_frame_id)
            if not all(frame) or frames.setdefault(i, frame) != frame:
                raise ValueError(f'Missing or changing frame on {connection.topic}')
            streams[i].append(entry)
    if not all(streams):
        raise ValueError('An input stream is empty')
    if frames[0][1] != frames[1][1]:
        raise ValueError('Odometry child frames must match. Align them before analysis.')
    return streams


class Track:
    def __init__(self, rows):
        self.rows = rows
        self.times = [r[0] for r in rows]
        if len(rows) < 2 or any(not math.isfinite(v) for r in rows for v in r):
            raise ValueError('Expected finite sensor samples')
        if any(not 0 < b-a <= GAP for a, b in zip(self.times, self.times[1:])):
            raise ValueError('Timestamps must increase with no gap over 200 ms')

    def at(self, t):
        if not self.times[0] <= t <= self.times[-1]:
            raise ValueError('Cannot extrapolate motion')
        k = bisect_left(self.times, t)
        if self.times[k] == t:
            return self.rows[k][1:]
        a, b = self.rows[k-1], self.rows[k]
        f = (t-a[0]) / (b[0]-a[0])
        return tuple(x + f*(wrap(y-x) if i == 2 else y-x)
                     for i, (x, y) in enumerate(zip(a[1:], b[1:])))

    def angle(self, a, b):
        middle = self.rows[bisect_right(self.times, a):bisect_left(self.times, b)]
        grid = [(a, *self.at(a)), *middle, (b, *self.at(b))]
        return sum((w+v)*(t-s)/2e9 for (s, w), (t, v) in zip(grid, grid[1:]))


def motion(track, a, b):
    x, y, theta = track.at(a)
    u, v, phi = track.at(b)
    turn = wrap(phi-theta)
    mid = theta + turn/2
    return (u-x)*math.cos(mid) + (v-y)*math.sin(mid), turn


def convert(streams):
    wheel, scan, imu = tracks = [Track(s) for s in streams]
    start = max(t.times[0] for t in tracks)
    stop = min(t.times[-1] for t in tracks)
    n = (stop-start)//STEP
    if not 20 <= n <= 20000:
        raise ValueError('Select a shared interval between 2 and 2000 seconds')
    for i in range(n):
        a, b = start + i*STEP, start + (i+1)*STEP
        wm, wr = motion(wheel, a, b)
        sm, sr = motion(scan, a, b)
        yield ((i+1)/10, wm, sm, wr, imu.angle(a, b), sr)


def export(path, topics, out):
    rows = list(convert(read(path, topics)))
    with Path(out).open('x', encoding='utf8', newline='') as target:
        writer = csv.writer(target, lineterminator='\n')
        writer.writerow(FIELDS)
        for row in rows:
            writer.writerow([f'{x:.9f}' for x in row])
    return len(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bag')
    parser.add_argument('out')
    parser.add_argument('--wheel', default='/wheel/odom')
    parser.add_argument('--scan', default='/odom_rf2o')
    parser.add_argument('--imu', default='/imu/data')
    args = parser.parse_args()
    try:
        count = export(args.bag, [args.wheel, args.scan, args.imu], args.out)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(f'Wrote {count} motion samples to {args.out}')
