FROM osrf/ros:humble-desktop

RUN apt-get update && apt-get install -y \
    ros-humble-usb-cam \
    ros-humble-cv-bridge \
    ros-humble-ur-robot-driver \
    python3-opencv \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /ros2_ws
