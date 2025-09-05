import rclpy
from rclpy.node import Node
from weather_msgs.msg import WeatherGrid
import numpy as np
import requests

class WeatherAdapterNode(Node):
    def __init__(self):
        super().__init__('weather_adapter')
        self.get_logger().info('Weather Adapter Node started!')

        # WeatherGrid 퍼블리셔
        self.publisher_ = self.create_publisher(WeatherGrid, '/weather_grid', 10)

        # Stormglass API 정보
        self.api_key = "b8f9ed6a-833e-11f0-a59f-0242ac130006-b8f9ee00-833e-11f0-a59f-0242ac130006"
        self.lat = 35.2665
        self.lon = 128.4780
        self.stormglass_url = (
            f"https://api.stormglass.io/v2/weather/point?"
            f"lat={self.lat}&lng={self.lon}&params=windSpeed,precipitation,swellHeight&source=sg"
        )

        self.publish_weather()

        # Timer: 600초마다 publish_weather 호출
        self.timer = self.create_timer(600.0, self.publish_weather)

    def publish_weather(self):
        msg = WeatherGrid()
        msg.header.frame_id = 'map'
        msg.header.stamp = self.get_clock().now().to_msg()

        # Grid 정보
        msg.width = 20
        msg.height = 20
        msg.resolution = 1.0
        msg.origin_x = 0.0
        msg.origin_y = 0.0

        risk_array = np.zeros(msg.width * msg.height, dtype=np.float32)

        try:
            headers = {'Authorization': self.api_key}
            response = requests.get(self.stormglass_url, headers=headers)
            if response.status_code != 200:
                self.get_logger().error(f"Stormglass API HTTP {response.status_code}: {response.text}")
                raise RuntimeError("Stormglass API error")

            data = response.json()

            # 현재 시간 기준 데이터
            wind_speed = data['hours'][0]['windSpeed']['sg']
            precipitation = data['hours'][0]['precipitation']['sg']
            swell = data['hours'][0]['swellHeight']['sg']

            # 위험도 계산 (예시: 가중치 적용)
            risk_value = wind_speed * 4 + precipitation * 2 + swell * 5
            risk_value = min(risk_value, 100.0)  # 최대 100으로 제한

            # Grid 전체에 동일하게 적용
            risk_array[:] = risk_value

            self.get_logger().info(
                f"WeatherGrid risk updated: wind={wind_speed}, rain={precipitation}, swell={swell}, risk={risk_value}"
            )

        except Exception as e:
            self.get_logger().error(f"Stormglass API error: {e}")
            # 실패 시 랜덤값 fallback
            risk_array = (np.random.rand(msg.width * msg.height) * 100).astype(np.float32)

        msg.risk = list(risk_array)
        self.publisher_.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = WeatherAdapterNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
