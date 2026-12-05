FROM osrf/ros:humble-desktop

RUN apt-get update && apt-get install -y \
    ros-humble-usb-cam \
    ros-humble-cv-bridge \
    ros-humble-ur-robot-driver \
    ros-humble-ros2controlcli \
    python3-opencv \
    python3-colcon-common-extensions \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /ros2_ws
