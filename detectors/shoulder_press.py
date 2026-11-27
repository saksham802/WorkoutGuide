

from core.base_exercise import BaseExercise


class ShoulderPress(BaseExercise):
    DOWN_THRESHOLD = 90

    UP_THRESHOLD = 165

    MIN_VISIBILITY = 0.7
    LEFT_SHOULDER = 11

    RIGHT_SHOULDER = 12
    LEFT_ELBOW=13
    RIGHT_ELBOW=14
    LEFT_WRIST=15
    RIGHT_WRIST=16

    def __init__(self):
        super().__init__()
        self.rest()
    def rest(self):
        self.reps=0
        self.stage="None"

    def process(self,landmarks):
        left_elbow_angle=self.calculate_angle(self.get_point(landmarks,self.LEFT_SHOULDER),self.get_point(landmarks,self.LEFT_ELBOW),self.get_point(landmarks,self.LEFT_WRIST))
        right_elbow_angle = self.calculate_angle(self.get_point(landmarks, self.RIGHT_SHOULDER),
                                                self.get_point(landmarks, self.RIGHT_ELBOW),
                                                self.get_point(landmarks, self.RIGHT_WRIST))

        left_vis=landmarks[self.LEFT_ELBOW].visibility
        right_vis=landmarks[self.RIGHT_ELBOW].visibility
        if left_vis>=right_vis:
            elbow_angle=left_elbow_angle
            elbow_idx=self.LEFT_ELBOW
            wrist_idx=self.LEFT_WRIST
            shoulder_idx=self.LEFT_SHOULDER
        else:
            elbow_angle = right_elbow_angle
            elbow_idx = self.RIGHT_ELBOW
            wrist_idx = self.RIGHT_WRIST
            shoulder_idx = self.RIGHT_SHOULDER

        key_landmark_visible = (
                landmarks[elbow_idx].visibility >= self.MIN_VISIBILITY
                and landmarks[wrist_idx].visibility >= self.MIN_VISIBILITY
                and landmarks[shoulder_idx].visibility >= self.MIN_VISIBILITY
        )
        if key_landmark_visible:
            if elbow_angle > self.UP_THRESHOLD:
                self.stage = "up"

            if elbow_angle < self.DOWN_THRESHOLD and self.stage == "up":
                self.stage = "down"
                self.reps += 1

        if elbow_angle >= self.UP_THRESHOLD:
            extension_status = "FULL EXTENSION"
        elif elbow_angle >= 130:
            extension_status = "NEARLY EXTENDED"
        elif elbow_angle >= self.DOWN_THRESHOLD:
            extension_status = "PRESSING"
        else:
            extension_status = "START POSITION"

        return {
            "reps": self.reps,
            "elbow_angle": int(elbow_angle),
            "extension_status": extension_status,
        }

