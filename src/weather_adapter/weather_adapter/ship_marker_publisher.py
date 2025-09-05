import rclpy
from rclpy.node import Node
from visualization_msgs.msg import Marker
from nav_msgs.msg import Path
import math
from tf_transformations import quaternion_from_euler

class ShipMarkerPublisher(Node):
    def __init__(self):
        super().__init__('ship_marker_publisher')

        # === 퍼블리셔 ===
        self.ship_pub = self.create_publisher(Marker, 'ship_marker', 10)

        # === Path 구독 ===
        self.subscription = self.create_subscription(
            Path,
            '/plan/global',
            self.path_callback,
            10
        )

        # === 배 상태 초기화 ===
        self.path_points = []
        self.current_index = 0
        self.current_pos = None
        self.speed = 0.05
        self.prev_yaw = 0.0

        # === 타이머 ===
        self.timer = self.create_timer(0.1, self.timer_callback)

    def path_callback(self, msg: Path):
        """Path를 받아서 배 경로를 설정"""
        new_path = [pose.pose.position for pose in msg.poses]
        if new_path != self.path_points:
            self.path_points = new_path
            if self.current_pos is None and self.path_points:
                self.current_pos = self.path_points[0]
            self.get_logger().info(f"Received path with {len(self.path_points)} points")

    def timer_callback(self):
        """배 이동 및 Marker 업데이트"""
        if not self.path_points or self.current_pos is None:
            return

        target = self.path_points[self.current_index]
        dx = target.x - self.current_pos.x
        dy = target.y - self.current_pos.y
        distance = math.hypot(dx, dy)

        # 위치 업데이트
        if distance < self.speed:
            self.current_pos = target
            if self.current_index < len(self.path_points) - 1:
                self.current_index += 1
        else:
            self.current_pos.x += self.speed * dx / distance
            self.current_pos.y += self.speed * dy / distance

        # 방향 계산
        if distance > 1e-6:
            yaw = math.atan2(dy, dx)
            self.prev_yaw = yaw
        else:
            yaw = self.prev_yaw

        # Mesh 회전 보정
        roll = -math.pi / 2
        pitch = math.pi
        yaw -= math.pi / 2
        q = quaternion_from_euler(roll, pitch, yaw)

        # Marker 생성
        marker = Marker()
        marker.header.frame_id = "map"
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.ns = "marine"
        marker.id = 0
        marker.type = Marker.MESH_RESOURCE
        marker.action = Marker.ADD
        marker.pose.position.x = self.current_pos.x
        marker.pose.position.y = self.current_pos.y
        marker.pose.position.z = 0.2
        marker.pose.orientation.x = q[0]
        marker.pose.orientation.y = q[1]
        marker.pose.orientation.z = q[2]
        marker.pose.orientation.w = q[3]
        marker.scale.x = 0.02
        marker.scale.y = 0.02
        marker.scale.z = 0.02
        marker.color.a = 1.0
        marker.mesh_resource = "package://weather_adapter/meshes/Ship.obj"
        marker.mesh_use_embedded_materials = True
        self.ship_pub.publish(marker)


def main(args=None):
    rclpy.init(args=args)
    node = ShipMarkerPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
