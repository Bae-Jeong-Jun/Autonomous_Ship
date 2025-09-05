본 프로젝트는 컨테이너 선박에서 자율 항해 시뮬레이션을 구현하기 위한 ROS2 기반 시스템입니다.
기상 데이터 수집, 위험도 기반 경로 탐색, 선박 위치 시각화 등 자율운항 핵심 프로세스를 포함합니다.

## 기능
- Weather Adapter Node: Stormglass API 데이터 수집 → WeatherGrid 메시지 발행
- Weather Grid to Color Node: 색상 기반 MarkerArray 생성 → RViz 시각화
- Weather Global Planner Node: 위험도 기반 A* 경로 탐색 → Path 메시지 발행
- Ship Marker Publisher: 경로에 따른 배 Mesh 시각화

## 설치 및 실행
```bash
colcon build --symlink-install
source install/setup.bash
ros2 launch marine_bringup weather_route_demo.launch.py
