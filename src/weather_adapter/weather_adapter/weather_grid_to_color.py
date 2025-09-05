import rclpy
from rclpy.node import Node
from visualization_msgs.msg import Marker, MarkerArray
from weather_msgs.msg import WeatherGrid
import numpy as np

class WeatherGridToColorGrid(Node):
    def __init__(self):
        super().__init__('weather_grid_to_color_grid')
        self.get_logger().info('WeatherGrid → Color Grid Node started!')

        # WeatherGrid 구독
        self.subscription = self.create_subscription(
            WeatherGrid,
            'weather_grid',
            self.callback_weather,
            10
        )

        # MarkerArray 퍼블리셔
        self.publisher_ = self.create_publisher(MarkerArray, 'weather_grid_markers', 10)

        # 마지막 MarkerArray 저장 (업데이트 시 이전 Marker 제거용)
        self.last_marker_count = 0

    def callback_weather(self, msg: WeatherGrid):
        marker_array = MarkerArray()

        width = msg.width
        height = msg.height
        resolution = msg.resolution
        origin_x = msg.origin_x
        origin_y = msg.origin_y
        risk_array = np.array(msg.risk).reshape((height, width))

        marker_id = 0
        for i in range(height):
            for j in range(width):
                risk = np.clip(risk_array[i, j] / 100.0, 0.0, 1.0)  # 0~1 정규화

                marker = Marker()
                marker.header.frame_id = "map"
                marker.header.stamp = self.get_clock().now().to_msg()
                marker.ns = "weather_grid"
                marker.id = marker_id
                marker_id += 1
                marker.type = Marker.CUBE
                marker.action = Marker.ADD

                # 위치
                marker.pose.position.x = origin_x + (j + 0.5) * resolution
                marker.pose.position.y = origin_y + (i + 0.5) * resolution
                marker.pose.position.z = 0.02  # z 높이를 살짝 올려 겹침 방지
                marker.pose.orientation.w = 1.0

                # 크기
                marker.scale.x = resolution * 0.9  # 칸 사이 약간 띄워서 겹치지 않도록
                marker.scale.y = resolution * 0.9
                marker.scale.z = 0.05

                # 색상: 위험도 낮으면 하늘색, 높으면 빨강
                marker.color.r = risk
                marker.color.g = 1.0 - risk
                marker.color.b = 1.0 - risk
                marker.color.a = 1.0  # 불투명으로 변경

                marker_array.markers.append(marker)

        # 이전 MarkerArray 삭제 처리
        for old_id in range(marker_id, self.last_marker_count):
            m = Marker()
            m.action = Marker.DELETE
            m.id = old_id
            m.ns = "weather_grid"
            marker_array.markers.append(m)

        self.last_marker_count = marker_id
        self.publisher_.publish(marker_array)
        self.get_logger().info(f'Published color-coded WeatherGrid ({width}x{height})')

def main(args=None):
    rclpy.init(args=args)
    node = WeatherGridToColorGrid()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
