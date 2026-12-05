from launch import LaunchDescription
from launch.actions import RegisterEventHandler, EmitEvent
from launch.actions import IncludeLaunchDescription
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

from ament_index_python.packages import get_package_share_directory

import os


def generate_launch_description():

    # Symulacja robota UR5
    ur5_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('ur_robot_driver'),
                'launch',
                'ur_control.launch.py'
            )
        ),
        launch_arguments={
            'ur_type': 'ur5',
            'robot_ip': '192.168.0.100',
            'use_fake_hardware': 'true',
            'launch_rviz': 'true'
        }.items()
    )

    # Kamera
    camera_node = Node(
        package='usb_cam',
        executable='usb_cam_node_exe',
        name='usb_cam',
        output='screen',
        parameters=[
            {'video_device': '/dev/video0'}
        ]
    )

    # Interfejs sterowania
    ui_node = Node(
        package='robot_ui_controller',
        executable='ui_node',
        name='ui_node',
        output='screen'
    )

    # Zamykanie calego projektu po wyjsciu z UI
    shutdown_handler = RegisterEventHandler(
        OnProcessExit(
            target_action=ui_node,
            on_exit=[
                EmitEvent(
                    event=Shutdown(
                        reason='Robot UI closed'
                    )
                )
            ]
        )
    )

    return LaunchDescription([
        shutdown_handler,
        ur5_launch,
        camera_node,
        ui_node
    ])
