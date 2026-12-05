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
        self.last_command = float('-inf')

        self.step = 0.3
        self.min_angle = -3.14
        self.max_angle = 3.14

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

    def joint_callback(self, msg):
        self.joint_positions = dict(
            zip(msg.name, msg.position)
        )
        self.last_joint_update = time.monotonic()

    def mouse_callback(self, event, x, y, flags, param):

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

        # Sprawdzenie aktualnosci danych
        if now - self.last_joint_update > 1.0:
            self.get_logger().warning(
                'No recent joint states'
            )
            return

        # Sprawdzenie dostepnosci wszystkich osi
        if not all(
            name in self.joint_positions
            for name in self.joint_names
        ):
            return

        # Oczekiwanie na zakonczenie poprzedniego ruchu
        if now - self.last_command < 2.5:
            return

        positions = [
            self.joint_positions[name]
            for name in self.joint_names
        ]

        # Zmiana pozycji pierwszej osi
        positions[0] += delta

        # Ograniczenie zakresu ruchu
        positions[0] = max(
            self.min_angle,
            min(self.max_angle, positions[0])
        )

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

    def update_window(self):

        if self.frame is not None:

            frame = self.frame.copy()
            height, width = frame.shape[:2]

            # Linia dzielaca obraz na dwie strefy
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
                (20, height - 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),
                2
            )

            cv2.imshow(self.window_name, frame)

        key = cv2.waitKey(1) & 0xFF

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
