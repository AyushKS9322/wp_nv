from glob import glob
import os

from setuptools import find_packages, setup

package_name = 'waypoint_navigator'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'config'),
         glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='your_name',
    maintainer_email='you@example.com',
    description='A simple waypoint follower for differential drive robots',
    license='MIT',
    entry_points={
        'console_scripts': [
            'waypoint_controller = waypoint_navigator.waypoint_controller:main',
            'turtlesim_bridge = waypoint_navigator.turtlesim_bridge:main',
        ],
    },
)
