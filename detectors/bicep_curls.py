from core.base_exercise import BaseExercise


class BicepCurlDetector(BaseExercise):
    CURL_UP_THRESHOLD = 45
    CURL_DOWN_THRESHOLD = 150
    MIN_VISIBILITY = 0.7

    LEFT_SHOULDER = 11
    RIGHT_SHOULDER = 12
    LEFT_ELBOW = 13
    RIGHT_ELBOW = 14
    LEFT_WRIST = 15
    RIGHT_WRIST = 16
    LEFT_HIP = 23
    RIGHT_HIP = 24

    def __init__(self):
        super().__init__()
        self.reset()

    def reset(self):
        self.reps = 0
        self.stage = "down"

    def rest(self):
        self.reset()

    def process(self, landmarks):
        left_vis = landmarks[self.LEFT_ELBOW].visibility
        right_vis = landmarks[self.RIGHT_ELBOW].visibility

        if left_vis >= right_vis:
            shoulder_idx = self.LEFT_SHOULDER
            elbow_idx = self.LEFT_ELBOW
            wrist_idx = self.LEFT_WRIST
            hip_idx = self.LEFT_HIP
        else:
            shoulder_idx = self.RIGHT_SHOULDER
            elbow_idx = self.RIGHT_ELBOW
            wrist_idx = self.RIGHT_WRIST
            hip_idx = self.RIGHT_HIP

        elbow_angle = self.calculate_angle(
            self.get_point(landmarks, shoulder_idx),
            self.get_point(landmarks, elbow_idx),
            self.get_point(landmarks, wrist_idx),
        )

        torso_angle = self.calculate_angle(
            self.get_point(landmarks, elbow_idx),
            self.get_point(landmarks, shoulder_idx),
            self.get_point(landmarks, hip_idx),
        )

        key_visible = (
            landmarks[shoulder_idx].visibility >= self.MIN_VISIBILITY
            and landmarks[elbow_idx].visibility >= self.MIN_VISIBILITY
            and landmarks[wrist_idx].visibility >= self.MIN_VISIBILITY
        )

        if key_visible:
            if elbow_angle < self.CURL_UP_THRESHOLD and self.stage != "up":
                self.stage = "up"
            elif elbow_angle > self.CURL_DOWN_THRESHOLD and self.stage == "up":
                self.stage = "down"
                self.reps += 1

        # Form checks
        shoulder_status = "STABLE" if torso_angle < 35 else "ELBOW DRIFTING"
        swing_status = "CONTROLLED" if torso_angle < 25 else "SWINGING"

        return {
            "reps": self.reps,
            "elbow_angle": int(elbow_angle),
            "shoulder_status": shoulder_status,
            "swing_status": swing_status,
        }
