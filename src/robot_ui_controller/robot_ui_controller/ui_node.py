import time
import cv2
import rclpy

from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image, JointState
from trajectory_msgs.msg import JointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint
from cv_bridge import CvBridge


class RobotUI(Node):

    def __init__(self):
        super().__init__('ui_node')

        self.bridge = CvBridge()
        self.frame = None
        self.running = True

        self.joint_positions = {}
        self.last_joint_update = 0.0
        self.last_image_update = 0.0
        self.last_command = float('-inf')

        # Parametry ruchu robota
        self.step = 0.3
        self.min_angle = -3.14
        self.max_angle = 3.14

        # Tryb sterowania
        self.mode = 'MOUSE'
        self.neutral_zone = 0.15

        # Konfiguracja ArUco
        self.marker_id = 0

        self.aruco_dict = cv2.aruco.Dictionary_get(
            cv2.aruco.DICT_4X4_50
        )

        self.aruco_params = (
            cv2.aruco.DetectorParameters_create()
        )

        self.joint_names = [
            'shoulder_pan_joint',
            'shoulder_lift_joint',
            'elbow_joint',
            'wrist_1_joint',
            'wrist_2_joint',
            'wrist_3_joint'
        ]

        # Subskrypcja obrazu z kamery
        self.image_sub = self.create_subscription(
            Image,
            '/image_raw',
            self.image_callback,
            qos_profile_sensor_data
        )

        # Subskrypcja pozycji przegubow
        self.joint_sub = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_callback,
            qos_profile_sensor_data
        )

        # Publikowanie trajektorii robota
        self.trajectory_pub = self.create_publisher(
            JointTrajectory,
            '/scaled_joint_trajectory_controller/joint_trajectory',
            10
        )

        # Konfiguracja okna OpenCV
        self.window_name = 'UR5 Robot Controller'

        cv2.namedWindow(self.window_name)

        cv2.setMouseCallback(
            self.window_name,
            self.mouse_callback
        )

        self.timer = self.create_timer(
            0.03,
            self.update_window
        )

        self.get_logger().info('Robot UI started')

    def image_callback(self, msg):

        self.frame = self.bridge.imgmsg_to_cv2(
            msg,
            desired_encoding='bgr8'
        )

        self.last_image_update = time.monotonic()

    def joint_callback(self, msg):

        self.joint_positions = dict(
            zip(msg.name, msg.position)
        )

        self.last_joint_update = time.monotonic()

    def mouse_callback(self, event, x, y, flags, param):

        if self.mode != 'MOUSE':
            return

        if event != cv2.EVENT_LBUTTONDOWN:
            return

        if self.frame is None:
            return

        height = self.frame.shape[0]

        if y < height // 2:
            self.move_robot(self.step)

        elif y > height // 2:
            self.move_robot(-self.step)

    def move_robot(self, delta):

        now = time.monotonic()

        # Sprawdzenie aktualnosci obrazu
        if now - self.last_image_update > 1.0:
            return

        # Sprawdzenie aktualnosci pozycji
        if now - self.last_joint_update > 1.0:
            return

        # Sprawdzenie dostepnosci wszystkich osi
        if not all(
            name in self.joint_positions
            for name in self.joint_names
        ):
            return

        # Odstep pomiedzy kolejnymi ruchami
        if now - self.last_command < 2.5:
            return

        positions = [
            self.joint_positions[name]
            for name in self.joint_names
        ]

        current_angle = positions[0]

        # Zmiana pozycji pierwszej osi
        positions[0] += delta

        # Ograniczenie zakresu ruchu
        positions[0] = max(
            self.min_angle,
            min(self.max_angle, positions[0])
        )

        # Nie wysylaj ponownie tej samej pozycji
        if abs(positions[0] - current_angle) < 0.001:
            return

        trajectory = JointTrajectory()
        trajectory.joint_names = self.joint_names

        point = JointTrajectoryPoint()
        point.positions = positions
        point.time_from_start.sec = 2

        trajectory.points = [point]

        self.trajectory_pub.publish(trajectory)
        self.last_command = now

        self.get_logger().info(
            f'Target angle: {positions[0]:.2f} rad'
        )

    def detect_aruco(self, frame):

        gray = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2GRAY
        )

        corners, ids, rejected = cv2.aruco.detectMarkers(
            gray,
            self.aruco_dict,
            parameters=self.aruco_params
        )

        if ids is None:
            return 'NO MARKER'

        cv2.aruco.drawDetectedMarkers(
            frame,
            corners,
            ids
        )

        height = frame.shape[0]

        upper_limit = int(
            height * (0.5 - self.neutral_zone / 2)
        )

        lower_limit = int(
            height * (0.5 + self.neutral_zone / 2)
        )

        for i, marker_id in enumerate(ids.flatten()):

            if marker_id != self.marker_id:
                continue

            points = corners[i].reshape((4, 2))

            center_x = int(points[:, 0].mean())
            center_y = int(points[:, 1].mean())

            # Srodek znacznika
            cv2.circle(
                frame,
                (center_x, center_y),
                5,
                (0, 0, 255),
                -1
            )

            if center_y < upper_limit:

                self.move_robot(self.step)
                return 'POSITIVE ROTATION'

            elif center_y > lower_limit:

                self.move_robot(-self.step)
                return 'NEGATIVE ROTATION'

            else:

                return 'NEUTRAL'

        return 'MARKER ID 0 NOT FOUND'

    def update_window(self):

        if self.frame is not None:

            frame = self.frame.copy()
            height, width = frame.shape[:2]

            status = 'CLICK TO MOVE'

            if self.mode == 'ARUCO':

                status = self.detect_aruco(frame)

                upper_limit = int(
                    height * (0.5 - self.neutral_zone / 2)
                )

                lower_limit = int(
                    height * (0.5 + self.neutral_zone / 2)
                )

                # Granice strefy neutralnej
                cv2.line(
                    frame,
                    (0, upper_limit),
                    (width, upper_limit),
                    (0, 255, 255),
                    2
                )

                cv2.line(
                    frame,
                    (0, lower_limit),
                    (width, lower_limit),
                    (0, 255, 255),
                    2
                )

            else:

                # Podzial obrazu w trybie myszki
                cv2.line(
                    frame,
                    (0, height // 2),
                    (width, height // 2),
                    (0, 255, 255),
                    2
                )

            cv2.putText(
                frame,
                'POSITIVE ROTATION',
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                'NEGATIVE ROTATION',
                (20, height - 90),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2
            )

            # Panel informacyjny
            cv2.rectangle(
                frame,
                (0, height - 75),
                (width, height),
                (0, 0, 0),
                -1
            )

            angle = self.joint_positions.get(
                'shoulder_pan_joint',
                0.0
            )

            cv2.putText(
                frame,
                f'Mode: {self.mode} | Angle: {angle:.2f} rad',
                (10, height - 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1
            )

            cv2.putText(
                frame,
                f'Status: {status}',
                (10, height - 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1
            )

            cv2.putText(
                frame,
                'M - Change mode | Q - Exit',
                (10, height - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (255, 255, 255),
                1
            )

            cv2.imshow(self.window_name, frame)

        key = cv2.waitKey(1) & 0xFF

        if key in (ord('m'), ord('M')):

            if self.mode == 'MOUSE':
                self.mode = 'ARUCO'
            else:
                self.mode = 'MOUSE'

            self.get_logger().info(
                f'Control mode: {self.mode}'
            )

        if key in (ord('q'), ord('Q'), 27):
            self.running = False


def main(args=None):

    rclpy.init(args=args)
    node = RobotUI()

    try:

        while rclpy.ok() and node.running:
            rclpy.spin_once(node, timeout_sec=0.1)

    except KeyboardInterrupt:
        pass

    finally:

        cv2.destroyAllWindows()
        cv2.waitKey(1)
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
