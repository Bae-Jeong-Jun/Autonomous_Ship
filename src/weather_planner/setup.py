from setuptools import find_packages, setup

package_name = 'weather_planner'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='jun',
    maintainer_email='jongjun10814@naver.com',
    description='Weather aware planner',
    license='Apache License 2.0',
    entry_points={
        'console_scripts': [
            'weather_global_planner = weather_planner.weather_global_planner:main'
        ],
    },
)
