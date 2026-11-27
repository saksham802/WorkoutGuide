import os
import threading

import av
import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from streamlit_webrtc import VideoProcessorBase

from detectors.bicep_curls import BicepCurlDetector
from detectors.lunges import LungeDetector
from detectors.pushups import PushUpDetector
from detectors.shoulder_press import ShoulderPress
from detectors.squat import SquatDector
from services.config.workout_config import POSE_CONNECTIONS


class VideoProcessor(VideoProcessorBase):
    def __init__(self):
        self._lock = threading.Lock()
        self._latest_metrics = None
        self._exercise_type = "Squats"

        model_path = os.path.join(os.getcwd(), "ml_models", "pose_landmarker_full.task")
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.PoseLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            min_pose_detection_confidence=0.7,
            min_tracking_confidence=0.7,
            min_pose_presence_confidence=0.7,
            output_segmentation_masks=False,
        )
        self._landmarker = vision.PoseLandmarker.create_from_options(options)
        self._detectors = {
            "Squats": SquatDector(),
            "Push-ups": PushUpDetector(),
            "Shoulder Press": ShoulderPress(),
            "Biceps Curls (Dumbbell)": BicepCurlDetector(),
            "Lunges": LungeDetector(),
        }
        self._frame_timestamp_ms = 0
        self._workout_id = None

    def set_latest_metrics(self, metrics):
        with self._lock:
            self._latest_metrics = metrics.copy()

    def get_latest_metrics(self):
        with self._lock:
            return None if self._latest_metrics is None else self._latest_metrics.copy()

    def set_exercise(self, exercise_type):
        with self._lock:
            self._exercise_type = exercise_type

    def start_workout(self, workout_id, exercise_type):
        with self._lock:
            self._exercise_type = exercise_type
            if workout_id != self._workout_id:
                detector = self._detectors.get(exercise_type)
                if detector is not None:
                    detector.rest()
                self._latest_metrics = None
                self._workout_id = workout_id

    def get_exercise(self):
        with self._lock:
            return self._exercise_type

    def _draw_skeleton(self, image, landmarks):
        height, width = image.shape[:2]
        # Draw glowing connection lines (BGR format: (240, 200, 0) is a sleek cyan-blue)
        for start_idx, end_idx in POSE_CONNECTIONS:
            p1, p2 = landmarks[start_idx], landmarks[end_idx]
            if p1.visibility > 0.65 and p2.visibility > 0.65:
                cv2.line(
                    image,
                    (int(p1.x * width), int(p1.y * height)),
                    (int(p2.x * width), int(p2.y * height)),
                    (0, 230, 118),  # Vibrant Neon Green/Emerald
                    3,
                    cv2.LINE_AA,
                )
        # Draw joint landmark circles
        for landmark in landmarks:
            if landmark.visibility > 0.65:
                center = (int(landmark.x * width), int(landmark.y * height))
                # Outer ring
                cv2.circle(image, center, 6, (255, 255, 255), -1, cv2.LINE_AA)
                # Inner glowing core
                cv2.circle(image, center, 4, (230, 150, 0), -1, cv2.LINE_AA)

    def _draw_status(self, image, metrics, exercise):
        height, width = image.shape[:2]
        reps = metrics.get("reps", 0)

        # Semi-transparent HUD footer bar
        overlay = image.copy()
        hud_height = 56
        cv2.rectangle(
            overlay,
            (0, height - hud_height),
            (width, height),
            (15, 23, 42),  # Deep slate #0F172A
            -1,
        )
        cv2.addWeighted(overlay, 0.75, image, 0.25, 0, image)

        # Top border accent on HUD bar
        cv2.line(
            image,
            (0, height - hud_height),
            (width, height - hud_height),
            (0, 230, 118),
            2,
            cv2.LINE_AA,
        )

        # Build exercise specific status line
        if exercise == "Squats":
            status = f"REPS: {reps}  |  KNEE: {metrics.get('knee_angle', 0)}°  |  DEPTH: {metrics.get('depth_status', 'N/A')}"
        elif exercise == "Push-ups":
            status = f"REPS: {reps}  |  BODY: {metrics.get('body_alignment', 'N/A')}  |  HIP: {metrics.get('hip_status', 'N/A')}"
        elif exercise == "Biceps Curls (Dumbbell)":
            status = f"REPS: {reps}  |  ELBOW: {metrics.get('elbow_angle', 0)}°  |  SWING: {metrics.get('swing_status', 'N/A')}"
        elif exercise == "Lunges":
            status = f"REPS: {reps}  |  KNEE: {metrics.get('front_knee_angle', 0)}°  |  BALANCE: {metrics.get('balance_status', 'N/A')}"
        else:
            status = f"REPS: {reps}  |  ELBOW: {metrics.get('elbow_angle', 0)}°  |  EXTENSION: {metrics.get('extension_status', 'N/A')}"

        # Draw HUD text
        cv2.putText(
            image,
            status,
            (24, height - 20),
            cv2.FONT_HERSHEY_DUPLEX,
            0.65,
            (255, 255, 255),
            1,
            cv2.LINE_AA,
        )

    def _draw_no_pose_warnings(self, image):
        height, width = image.shape[:2]
        # Overlay warning banner at top
        overlay = image.copy()
        cv2.rectangle(overlay, (20, 20), (width - 20, 70), (20, 20, 30), -1)
        cv2.addWeighted(overlay, 0.8, image, 0.2, 0, image)
        cv2.rectangle(image, (20, 20), (width - 20, 70), (0, 165, 255), 2)  # Amber border

        cv2.putText(
            image,
            "STEP INTO CAMERA FRAME TO RESUME TRACKING",
            (40, 52),
            cv2.FONT_HERSHEY_DUPLEX,
            0.65,
            (0, 215, 255),
            2,
            cv2.LINE_AA,
        )

    def recv(self, frame):
        image = cv2.flip(frame.to_ndarray(format="bgr24"), 1)
        image = np.ascontiguousarray(image)
        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=cv2.cvtColor(image, cv2.COLOR_BGR2RGB),
        )
        self._frame_timestamp_ms += 33
        result = self._landmarker.detect_for_video(mp_image, self._frame_timestamp_ms)

        if result.pose_landmarks:
            landmarks = result.pose_landmarks[0]
            self._draw_skeleton(image, landmarks)
            exercise = self.get_exercise()
            detector = self._detectors.get(exercise)
            if detector is not None:
                metrics = detector.process(landmarks)
                metrics["pose_detected"] = True
                self._draw_status(image, metrics, exercise)
                self.set_latest_metrics(metrics)
        else:
            self._draw_no_pose_warnings(image)
            with self._lock:
                if self._latest_metrics is None:
                    self._latest_metrics = {"pose_detected": False}
                else:
                    self._latest_metrics["pose_detected"] = False

        return av.VideoFrame.from_ndarray(image, format="bgr24")
