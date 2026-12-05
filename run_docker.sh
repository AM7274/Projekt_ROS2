#!/bin/bash

set -e

# Przejscie do katalogu projektu
cd "$(dirname "$0")"

# Sprawdzenie dostepnosci kamery
if [ ! -e /dev/video0 ]; then
    echo "Blad: Nie znaleziono kamery /dev/video0"
    exit 1
fi

# Zezwolenie na polaczenia graficzne
xhost +si:localuser:root

# Cofniecie uprawnien po zakonczeniu
trap 'xhost -si:localuser:root' EXIT

# Zbudowanie obrazu Docker
docker build -t ros2_projekt_image .

# Uruchomienie kontenera
docker run -it --rm \
    --net=host \
    --env="DISPLAY" \
    --volume="/tmp/.X11-unix:/tmp/.X11-unix:rw" \
    --device=/dev/video0:/dev/video0 \
    --volume="$(pwd)/src:/ros2_ws/src:rw" \
    ros2_projekt_image bash -c "
        source /opt/ros/humble/setup.bash &&
        cd /ros2_ws &&
        colcon build --symlink-install &&
        source install/setup.bash &&
        ros2 launch robot_ui_controller start_ui.launch.py
    "
