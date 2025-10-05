import numpy as np

class KalmanFilter2D:
    def __init__(self, dt=0.1):
        # state vector: x, y, theta, vx, vy
        self.dt = dt
        self.x = np.zeros((5,1))
        self.P = np.eye(5) * 0.1

        # State transition
        self.F = np.array([
            [1,0,0,dt,0],
            [0,1,0,0,dt],
            [0,0,1,0,0],
            [0,0,0,1,0],
            [0,0,0,0,1]
        ])

        # Measurement matrix: LiDAR + Ultrasonic + IMU
        self.H = np.array([
            [1,0,0,0,0],  # x measurement from LiDAR/odometry
            [0,1,0,0,0],  # y measurement
            [0,0,1,0,0]   # theta from IMU
        ])

        # Covariances
        self.R = np.diag([0.2,0.2,0.05])  # measurement noise
        self.Q = np.eye(5)*0.01           # process noise

    def predict(self):
        self.x = self.F @ self.x
        self.P = self.F @ self.P @ self.F.T + self.Q

    def update(self, z):
        # z = [x_meas, y_meas, theta_meas]
        z = np.reshape(z, (3,1))
        y = z - self.H @ self.x
        S = self.H @ self.P @ self.H.T + self.R
        K = self.P @ self.H.T @ np.linalg.inv(S)
        self.x = self.x + K @ y
        self.P = (np.eye(5) - K @ self.H) @ self.P


def read_lidar():
    # Return x, y offset (or distance to nearest obstacle)
    # For simplicity, convert LiDAR scan to (x, y) relative to robot
    return np.random.randn()*0.1, np.random.randn()*0.1

def read_ultrasonic():
    # Returns distance along forward axis
    return np.random.rand()*2.0  # meters

def read_imu():
    # Returns theta in radians
    return np.random.randn()*0.05

##------------------------------------

kf = KalmanFilter2D(dt=0.1)
target = np.array([5.0, 3.0])  # example delivery target

for t in range(200):
    # 1. Predict next state
    kf.predict()

    # 2. Collect measurements
    x_lidar, y_lidar = read_lidar()
    theta_imu = read_imu()
    z = [kf.x[0,0]+x_lidar, kf.x[1,0]+y_lidar, theta_imu]  # fused measurement
    kf.update(z)

    # 3. Path planning (very simple)
    dx = target[0] - kf.x[0,0]
    dy = target[1] - kf.x[1,0]
    angle_to_target = np.arctan2(dy, dx)
    # motor commands example: differential drive
    v = 0.2  # constant speed
    omega = angle_to_target - kf.x[2,0]

    # Send motor command to ESP32 (pseudo-code)
    # send_to_esp32(v, omega)

    print(f"Time {t*0.1:.1f}s | x={kf.x[0,0]:.2f}, y={kf.x[1,0]:.2f}, θ={kf.x[2,0]:.2f}")

##------------------------------------
