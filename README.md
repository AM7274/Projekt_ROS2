
# Interfejs sterowania robotem UR5 (ROS 2)

Projekt w środowisku ROS 2 Humble realizujący graficzny interfejs do sterowania manipulatorem UR5 na podstawie obrazu z kamery (OpenCV + `usb_cam`).

Sterowanie robotem odbywa się za pomocą kliknięć myszką lub położenia znacznika ArUco na obrazie z kamery.

## Co jest już zrobione

- **Konfiguracja Dockera (`Dockerfile`)** – obraz oparty na `osrf/ros:humble-desktop` z zainstalowanymi pakietami niezbędnymi do obsługi kamery, przetwarzania obrazu i sterowania robotem UR5.
- **Skrypt uruchomieniowy (`run_docker.sh`)** – automatycznie buduje obraz, udostępnia serwer X11, podpina kamerę `/dev/video0`, mapuje lokalny folder `src/`, buduje paczkę ROS 2 oraz uruchamia cały projekt.
- **Paczka ROS 2 (`src/robot_ui_controller`)** – paczka Python (`ament_python`) zawierająca węzeł sterujący i plik launch.
- **Interfejs graficzny** – wyświetlanie obrazu z kamery, aktualnego kąta pierwszej osi robota, trybu sterowania oraz statusu aplikacji.
- **Sterowanie myszką** – obrót pierwszej osi manipulatora na podstawie miejsca kliknięcia na obrazie.
- **Sterowanie ArUco** – automatyczny obrót robota na podstawie położenia znacznika.
- **Symulacja UR5** – wykorzystanie sterownika `ur_robot_driver` w trybie `use_fake_hardware` oraz wizualizacja robota w RViz.
- **Plik launch** – jednoczesne uruchamianie wszystkich elementów projektu i ich automatyczne zamykanie po zakończeniu pracy interfejsu.

## Wymagania

- System Linux (projekt testowany na Ubuntu w VMware).
- Zainstalowany i uruchomiony Docker.
- Dostęp do środowiska graficznego X11 oraz polecenia `xhost`.
- Kamera dostępna jako `/dev/video0`.
- Połączenie z Internetem podczas pierwszego budowania obrazu Docker.

Nie jest wymagana lokalna instalacja ROS 2 na komputerze.

## Jak uruchomić środowisko

1. Sklonuj repozytorium i wejdź do folderu projektu:

   ```bash
   git clone https://github.com/AM7274/Projekt_ROS2.git
   cd Projekt_ROS2
   ```

2. Nadaj uprawnienia skryptowi i uruchom projekt:

   ```bash
   chmod +x run_docker.sh
   ./run_docker.sh
   ```

Skrypt automatycznie:

1. Sprawdza dostępność kamery.
2. Buduje obraz Docker.
3. Uruchamia kontener.
4. Buduje paczkę ROS 2 za pomocą `colcon build`.
5. Uruchamia plik `start_ui.launch.py`.
6. Uruchamia symulację UR5, RViz, kamerę oraz interfejs sterowania.

Nie ma potrzeby ręcznego uruchamiania poszczególnych węzłów.

Pierwsze uruchomienie może potrwać dłużej ze względu na pobieranie obrazu i instalację zależności.

## Instrukcja sterowania

### Sterowanie myszką (MOUSE)

Domyślny tryb sterowania po uruchomieniu aplikacji.

- Kliknięcie w górną połowę obrazu – obrót dodatni.
- Kliknięcie w dolną połowę obrazu – obrót ujemny.
- Każde zaakceptowane kliknięcie zmienia pozycję pierwszej osi robota o 0,3 rad, z uwzględnieniem ograniczeń ruchu.

### Sterowanie znacznikiem ArUco (ARUCO)

Do sterowania wykorzystywany jest znacznik ArUco o ID 0 ze słownika `DICT_4X4_50`.

Gotowy znacznik znajduje się w pliku [`src/marker.png`](src/marker.png). Można go wydrukować lub wyświetlić na ekranie telefonu.

- Znacznik w górnej części obrazu – obrót dodatni.
- Znacznik w dolnej części obrazu – obrót ujemny.
- Znacznik w strefie neutralnej – brak nowych poleceń ruchu.
- Brak znacznika – brak nowych poleceń ruchu.

W trybie ArUco kolejne polecenia ruchu mogą być wysyłane automatycznie, dopóki znacznik znajduje się poza strefą neutralną.

### Skróty klawiszowe

| Klawisz | Funkcja |
| --- | --- |
| M | Przełączanie pomiędzy trybem MOUSE i ARUCO |
| Q | Zakończenie działania projektu |
| Esc | Zakończenie działania projektu |

Zamknięcie interfejsu klawiszem Q lub Esc powoduje zatrzymanie pozostałych procesów uruchomionych przez plik launch oraz zakończenie działania kontenera.

## Parametry sterowania

| Parametr | Wartość |
| --- | --- |
| Sterowana oś | shoulder_pan_joint |
| Krok obrotu | 0,3 rad |
| Minimalny kąt | -3,14 rad |
| Maksymalny kąt | 3,14 rad |
| Czas wykonania trajektorii | 2 s |
| Minimalny odstęp między poleceniami | 2,5 s |
| Strefa neutralna ArUco | 15% wysokości obrazu |
| Słownik ArUco | DICT_4X4_50 |
| ID znacznika | 0 |

## Komunikacja ROS 2

Węzeł `ui_node` subskrybuje obraz z kamery oraz aktualne pozycje przegubów robota. Na podstawie wybranego trybu sterowania wyznacza nową pozycję pierwszej osi i publikuje trajektorię robota.

| Topic | Typ wiadomości | Funkcja |
| --- | --- | --- |
| `/image_raw` | `sensor_msgs/msg/Image` | Odbieranie obrazu z kamery |
| `/joint_states` | `sensor_msgs/msg/JointState` | Odczyt aktualnych pozycji przegubów |
| `/scaled_joint_trajectory_controller/joint_trajectory` | `trajectory_msgs/msg/JointTrajectory` | Wysyłanie trajektorii robota |

Pozostałe osie robota zachowują aktualne pozycje podczas wyznaczania nowej trajektorii.

Program sprawdza aktualność danych z kamery i pozycji przegubów, ogranicza zakres ruchu pierwszej osi oraz częstotliwość wysyłania poleceń.

## Struktura projektu

```text
Projekt_ROS2/
├── Dockerfile
├── run_docker.sh
├── README.md
├── .gitignore
└── src/
    ├── marker.png
    └── robot_ui_controller/
        ├── launch/
        │   └── start_ui.launch.py
        ├── resource/
        ├── robot_ui_controller/
        │   ├── __init__.py
        │   └── ui_node.py
        ├── package.xml
        ├── setup.cfg
        └── setup.py
```

## Lista zrealizowanych zadań (TODO)

### 1. Stworzenie węzła sterującego (`ui_node.py`)

- [x] Utworzenie pliku `ui_node.py`.
- [x] Subskrypcja obrazu z `/image_raw`.
- [x] Wyświetlanie obrazu w oknie OpenCV.
- [x] Obsługa kliknięć w górnej i dolnej części obrazu.
- [x] Publikowanie trajektorii na odpowiednim topicu.
- [x] Detekcja znacznika ArUco i sterowanie robotem na podstawie jego położenia.

### 2. Konfiguracja paczki

- [x] Dodanie zależności `trajectory_msgs` w `package.xml`.
- [x] Rejestracja `ui_node` w `entry_points` w pliku `setup.py`.
- [x] Konfiguracja pozostałych wymaganych zależności.

### 3. Plik launch

- [x] Utworzenie folderu `launch`.
- [x] Utworzenie pliku `start_ui.launch.py`.
- [x] Automatyczne uruchamianie `usb_cam` oraz `ui_node`.
- [x] Dodanie instalowania folderu `launch` w `setup.py`.
- [x] Automatyczne uruchamianie symulacji UR5 i RViz.
- [x] Automatyczne zatrzymywanie procesów po zamknięciu interfejsu.

### 4. Testy z manipulatorem UR5

- [x] Uruchomienie sterownika w trybie symulacji.
- [x] Sprawdzenie komunikacji ze sterownikiem robota.
- [x] Test sterowania myszką.
- [x] Test sterowania znacznikiem ArUco.
- [x] Test przełączania trybów sterowania.
- [x] Test automatycznego uruchamiania projektu.
- [x] Test poprawnego zamykania aplikacji.

### 5. Docker Plug & Play

- [x] Konfiguracja wszystkich wymaganych zależności.
- [x] Automatyczne budowanie paczki ROS 2.
- [x] Uruchamianie całego projektu jednym poleceniem.
- [x] Test działania kompletnego projektu w kontenerze.

## Wykorzystane technologie

- ROS 2 Humble
- Python 3
- OpenCV
- ArUco
- Docker
- RViz
- Universal Robots ROS 2 Driver

## Podsumowanie

Projekt umożliwia sterowanie pierwszą osią manipulatora UR5 za pomocą myszki lub znacznika ArUco. Wszystkie elementy środowiska są uruchamiane automatycznie za pomocą skryptu `run_docker.sh`.

Projekt został przetestowany w środowisku symulacyjnym UR5. Nie wymaga podłączenia fizycznego manipulatora.
