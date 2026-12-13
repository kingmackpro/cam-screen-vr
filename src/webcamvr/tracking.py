"""MediaPipe Holistic tracking adapter."""

from __future__ import annotations

import time

import cv2

from .models import Point, TrackingFrame


class TrackingUnavailable(RuntimeError):
    """Raised when the optional MediaPipe tracking dependency is unavailable."""


class HolisticTracker:
    """Track face, pose and both hands using one camera frame."""

    def __init__(self, detection_confidence: float = 0.55, tracking_confidence: float = 0.55):
        try:
            import mediapipe as mp
        except ImportError as exc:
            raise TrackingUnavailable(
                "MediaPipe is not installed. Install tracking support with: "
                "pip install -e '.[tracking]'"
            ) from exc

        if not hasattr(mp, "solutions"):
            raise TrackingUnavailable(
                "This MediaPipe build does not expose the legacy Solutions API used by "
                "this prototype. Install a compatible MediaPipe release or update the adapter."
            )

        self._mp = mp
        self._drawing = mp.solutions.drawing_utils
        self._styles = mp.solutions.drawing_styles
        self._holistic = mp.solutions.holistic.Holistic(
            static_image_mode=False,
            model_complexity=1,
            smooth_landmarks=True,
            enable_segmentation=False,
            refine_face_landmarks=False,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence,
        )

    @staticmethod
    def _points(landmarks) -> list[Point]:
        if landmarks is None:
            return []
        return [
            Point(float(p.x), float(p.y), float(p.z), float(getattr(p, "visibility", 1.0)))
            for p in landmarks.landmark
        ]

    def process(self, frame_bgr) -> tuple[TrackingFrame, object]:
        """Return normalized landmarks and an annotated BGR preview."""
        rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        rgb.flags.writeable = False
        results = self._holistic.process(rgb)
        rgb.flags.writeable = True

        face = self._points(results.face_landmarks)
        pose = self._points(results.pose_landmarks)
        left = self._points(results.left_hand_landmarks)
        right = self._points(results.right_hand_landmarks)

        head_center = None
        if face:
            # Approximate face center from forehead/nose/chin landmarks.
            selected = [face[i] for i in (1, 10, 152) if i < len(face)]
            if selected:
                head_center = Point(
                    sum(p.x for p in selected) / len(selected),
                    sum(p.y for p in selected) / len(selected),
                    sum(p.z for p in selected) / len(selected),
                )

        sample = TrackingFrame(
            timestamp=time.monotonic(),
            face=face,
            pose=pose,
            left_hand=left,
            right_hand=right,
            head_center=head_center,
            tracking_ok=bool(face or pose or left or right),
        )

        annotated = frame_bgr.copy()
        if results.face_landmarks:
            self._drawing.draw_landmarks(
                annotated,
                results.face_landmarks,
                self._mp.solutions.holistic.FACEMESH_CONTOURS,
                landmark_drawing_spec=None,
                connection_drawing_spec=self._styles.get_default_face_mesh_contours_style(),
            )
        if results.pose_landmarks:
            self._drawing.draw_landmarks(
                annotated,
                results.pose_landmarks,
                self._mp.solutions.holistic.POSE_CONNECTIONS,
                landmark_drawing_spec=self._styles.get_default_pose_landmarks_style(),
            )
        if results.left_hand_landmarks:
            self._drawing.draw_landmarks(
                annotated,
                results.left_hand_landmarks,
                self._mp.solutions.hands.HAND_CONNECTIONS,
            )
        if results.right_hand_landmarks:
            self._drawing.draw_landmarks(
                annotated,
                results.right_hand_landmarks,
                self._mp.solutions.hands.HAND_CONNECTIONS,
            )
        return sample, annotated

    def close(self) -> None:
        self._holistic.close()
