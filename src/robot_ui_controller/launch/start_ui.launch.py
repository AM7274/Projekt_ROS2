from launch import LaunchDescription
from launch.actions import RegisterEventHandler, EmitEvent
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown
from launch_ros.actions import Node


def generate_launch_description():

    camera_node = Node(
        package='usb_cam',
        executable='usb_cam_node_exe',
        name='usb_cam',
        output='screen',
        parameters=[
            {'video_device': '/dev/video0'}
        ]
    )

    ui_node = Node(
        package='robot_ui_controller',
        executable='ui_node',
        name='ui_node',
        output='screen'
    )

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
        camera_node,
        ui_node
    ])
