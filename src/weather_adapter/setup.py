from setuptools import find_packages, setup

package_name = 'weather_adapter'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(),  # find_packages() 사용 가능
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='jun',
    maintainer_email='jongjun10814@naver.com',
    description='Weather adapter node',
    license='Apache License 2.0',
    data_files=[
        # resource 등록
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        # package.xml 포함
        ('share/' + package_name, ['package.xml']),
        # meshes 폴더 포함
        ('share/' + package_name + '/meshes', ['weather_adapter/meshes/Ship.obj']),
    ],
    entry_points={
        'console_scripts': [
            'weather_adapter_node = weather_adapter.weather_adapter_node:main',
            'weather_grid_to_color = weather_adapter.weather_grid_to_color:main',
            'ship_marker_publisher = weather_adapter.ship_marker_publisher:main',
        ],
    },
)
