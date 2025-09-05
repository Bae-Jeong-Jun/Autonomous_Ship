import rclpy
from rclpy.node import Node
from nav_msgs.msg import Path
from geometry_msgs.msg import PoseStamped
from weather_msgs.msg import WeatherGrid
import numpy as np
from heapq import heappush, heappop

class WeatherGlobalPlanner(Node):
    def __init__(self):
        super().__init__('weather_global_planner')
        self.get_logger().info('Weather Global Planner Node started!')

        # Path 퍼블리셔
        self.publisher_ = self.create_publisher(Path, '/plan/global', 10)
        
        # WeatherGrid 구독
        self.subscription = self.create_subscription(
            WeatherGrid,
            '/weather_grid',
            self.weather_grid_callback,
            10
        )

        # 위험도 정보 초기화
        self.latest_risk_map = None
        self.width = 0
        self.height = 0
        self.resolution = 1.0
        self.origin_x = 0.0
        self.origin_y = 0.0

        self.start_cell = (self.width // 2, self.height // 2)  # 중앙
        self.goal_cell = (19, 19)

        # 1초마다 경로 생성
        self.timer = self.create_timer(1.0, self.publish_safe_path)

    def weather_grid_callback(self, msg: WeatherGrid):
        self.latest_risk_map = np.array(msg.risk)
        self.width = msg.width
        self.height = msg.height
        self.resolution = msg.resolution
        self.origin_x = msg.origin_x
        self.origin_y = msg.origin_y

    # A* 경로 탐색
    def a_star(self, start, goal, risk_map, width, height):
        def neighbors(x, y):
            for dx, dy in [(1,0), (-1,0), (0,1), (0,-1)]:
                nx, ny = x+dx, y+dy
                if 0 <= nx < width and 0 <= ny < height:
                    yield nx, ny

        open_set = []
        heappush(open_set, (0, start))
        came_from = {}
        g_score = {start: 0}

        while open_set:
            f, current = heappop(open_set)
            if current == goal:
                # 경로 재구성
                path = []
                while current in came_from:
                    path.append(current)
                    current = came_from[current]
                path.append(start)
                path.reverse()
                return path

            for nx, ny in neighbors(*current):
                idx = ny * width + nx
                risk = risk_map[idx] / 100.0  # 위험도를 0~1로
                tentative_g = g_score[current] + 1 + risk*10  # 위험도 가중치
                if (nx, ny) not in g_score or tentative_g < g_score[(nx, ny)]:
                    g_score[(nx, ny)] = tentative_g
                    f_score = tentative_g + abs(goal[0]-nx) + abs(goal[1]-ny)
                    heappush(open_set, (f_score, (nx, ny)))
                    came_from[(nx, ny)] = current
        return [] 

    # Path 퍼블리시
    def publish_safe_path(self):
        if self.latest_risk_map is None:
            return  # 아직 risk_map 없음

        path_cells = self.a_star(
            self.start_cell,
            self.goal_cell,
            self.latest_risk_map,
            self.width,
            self.height
        )

        if not path_cells:
            self.get_logger().warn("No safe path found")
            return

        path_msg = Path()
        path_msg.header.frame_id = 'map'
        path_msg.header.stamp = self.get_clock().now().to_msg()

        for (x, y) in path_cells:
            pose = PoseStamped()
            pose.header.frame_id = 'map'
            pose.pose.position.x = self.origin_x + x*self.resolution
            pose.pose.position.y = self.origin_y + y*self.resolution
            pose.pose.position.z = 0.0
            path_msg.poses.append(pose)

        self.publisher_.publish(path_msg)
        self.get_logger().info(f"Published safe path with {len(path_cells)} points")

def main(args=None):
    rclpy.init(args=args)
    node = WeatherGlobalPlanner()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
