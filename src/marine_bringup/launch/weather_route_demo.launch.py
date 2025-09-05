# 여러 노드 동시 실행 위한 런치파일

from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([

        # weather publisher
        Node(
            package='weather_adapter',
            executable='weather_adapter_node',
            name='weather_adapter',
            output='screen'
        ),
        # ColorGrid 변환
        Node(
            package='weather_adapter',
            executable='weather_grid_to_color',
            name='weather_grid_to_color',
            output='screen'
        ),
        # Planner 노드
        Node(
            package='weather_planner',
            executable='weather_global_planner',
            name='weather_global_planner',
            output='screen'
        ),
        # 4. 선박 Marker 퍼블리셔
        Node(
            package='weather_adapter',
            executable='ship_marker_publisher',
            name='ship_marker_publisher',
            output='screen'
        ),

        # Static TF: map → odom
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='map_to_odom_tf',
            arguments=['0','0','0','0','0','0','map','odom']
        ),
    ])
