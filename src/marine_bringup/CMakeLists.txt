cmake_minimum_required(VERSION 3.8)
project(marine_bringup)

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(weather_msgs REQUIRED)

# launch 폴더 설치
install(DIRECTORY launch
  DESTINATION share/${PROJECT_NAME}/
)

ament_package()
