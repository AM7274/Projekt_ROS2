# Interfejs sterowania robotem UR5 (ROS 2)

Projekt w środowisku ROS 2 Humble realizujący graficzny interfejs do sterowania manipulatorem UR5 na podstawie obrazu z kamery (OpenCV + `usb_cam`).

## Co jest już zrobione
- **Konfiguracja Dockera (`Dockerfile`)** – obraz oparty na `osrf/ros:humble-desktop` z zainstalowanymi pakietami (`usb_cam`, `cv_bridge`, `ur_robot_driver`, `python3-opencv`).
- **Skrypt uruchomieniowy (`run_docker.sh`)** – automatycznie buduje obraz, udostępnia serwer X11 (okna graficzne), podpina kamerę `/dev/video0` oraz mapuje lokalny folder `src/` do `/ros2_ws/src` w kontenerze.
- **Szkielet paczki ROS 2 (`src/robot_ui_controller`)** – wygenerowana struktura paczki Python (`ament_python`) z podstawowymi zależnościami.

## Jak uruchomić środowisko

1. Sklonuj repozytorium i wejdź do folderu projektu:
```bash
git clone [https://github.com/AM7274/Projekt_ROS2.git](https://github.com/AM7274/Projekt_ROS2.git)
cd Projekt_ROS2
```

2. Nadaj uprawnienia skryptowi i uruchom kontener:
```bash
chmod +x run_docker.sh
./run_docker.sh
```
*(Uwaga: skrypt wymaga dostępu do `/dev/video0`. Jeśli nie masz podpiętej kamery, usuń tymczasowo linię `--device=/dev/video0:/dev/video0` z `run_docker.sh`).*

3. Wewnątrz kontenera zbuduj paczkę:
```bash
cd /ros2_ws
colcon build
source install/setup.bash
```

## Co zostało do zrobienia (TODO)
1. **Stworzenie węzła sterującego (`ui_node.py`)**:
   - Utworzyć plik w `src/robot_ui_controller/robot_ui_controller/ui_node.py`.
   - Subskrypcja obrazu z `/image_raw` i wyświetlenie go w oknie OpenCV.
   - Obsługa kliknięcia (góra/dół ekranu) i publikacja trajektorii na topic `/scaled_joint_trajectory_controller/joint_trajectory` (typ `trajectory_msgs/msg/JointTrajectory`).
   - *(Opcjonalnie +0.5 pkt)*: dodać detekcję znacznika ArUco zamiast kliknięcia myszą.
2. **Konfiguracja paczki**:
   - Upewnić się, że w `package.xml` jest zależność `<depend>trajectory_msgs</depend>`.
   - Zarejestrować `ui_node` w `entry_points` w pliku `setup.py`.
3. **Plik launch (+0.5 pkt)**:
   - Utworzyć folder `src/robot_ui_controller/launch/` i plik `start_ui.launch.py` uruchamiający jednocześnie `usb_cam` oraz `ui_node`.
   - Dodać instalowanie folderu `launch` w `setup.py` (`data_files`).
4. **Testy z manipulatorem UR5**:
   - Uruchomienie sterownika w trybie symulacji (w osobnym terminalu kontenera):
```bash
ros2 launch ur_robot_driver ur_control.launch.py ur_type:=ur5 robot_ip:=yyy.yyy.yyy.yyy use_fake_hardware:=true launch_rviz:=true
```
