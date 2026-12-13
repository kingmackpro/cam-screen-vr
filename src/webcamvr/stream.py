"""Local UDP tracking publisher for the webcam-to-OpenXR bridge."""

from __future__ import annotations

import json
import socket
from typing import Any

from .models import Point, TrackingFrame, VirtualController

PROTOCOL = "webcamvr.tracking"
PROTOCOL_VERSION = 1


def _point(point: Point | None) -> dict[str, float] | None:
    if point is None:
        return None
    return {
        "x": round(point.x, 6),
        "y": round(point.y, 6),
        "z": round(point.z, 6),
        "visibility": round(point.visibility, 4),
    }


def _points(points: list[Point]) -> list[dict[str, float]]:
    return [_point(point) for point in points]


def tracking_message(
    frame: TrackingFrame,
    controller: VirtualController,
    sequence: int,
) -> dict[str, Any]:
    """Build one versioned, JSON-serializable tracking packet.

    Coordinates are MediaPipe normalized image coordinates. This protocol
    intentionally sends landmarks as well as derived controls so the OpenXR
    side can improve pose estimation without changing the camera process.
    """
    face_indices = (1, 10, 152, 234, 454)
    face_anchors = {
        str(index): _point(frame.face[index])
        for index in face_indices
        if index < len(frame.face)
    }
    pose_indices = (0, 11, 12, 13, 14, 15, 16, 23, 24)
    pose_anchors = {
        str(index): _point(frame.pose[index])
        for index in pose_indices
        if index < len(frame.pose)
    }
    return {
        "protocol": PROTOCOL,
        "version": PROTOCOL_VERSION,
        "sequence": sequence,
        "timestamp": frame.timestamp,
        "tracking_ok": bool(frame.tracking_ok),
        "head": {
            "center": _point(frame.head_center),
            "face_anchors": face_anchors,
        },
        "body": pose_anchors,
        "hands": {
            "left": _points(frame.left_hand),
            "right": _points(frame.right_hand),
        },
        "controllers": {
            "left_stick": [controller.left_stick_x, controller.left_stick_y],
            "right_stick": [controller.right_stick_x, controller.right_stick_y],
            "left_trigger": controller.left_trigger,
            "right_trigger": controller.right_trigger,
            "left_grip": controller.left_grip,
            "right_grip": controller.right_grip,
            "buttons": {
                "a": controller.a,
                "b": controller.b,
                "x": controller.x,
                "y": controller.y,
                "menu": controller.menu,
            },
        },
    }


class UdpTrackingPublisher:
    """Send tracking packets to a local consumer; no network listener is opened."""

    def __init__(self, host: str = "127.0.0.1", port: int = 4242) -> None:
        if not 1 <= port <= 65535:
            raise ValueError("UDP port must be between 1 and 65535")
        self._destination = (host, port)
        self._socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self._sequence = 0

    def publish(self, frame: TrackingFrame, controller: VirtualController) -> None:
        self._sequence += 1
        packet = tracking_message(frame, controller, self._sequence)
        encoded = json.dumps(packet, separators=(",", ":")).encode("utf-8")
        if len(encoded) > 65507:
            raise ValueError("Tracking packet exceeds the maximum UDP payload size")
        self._socket.sendto(encoded, self._destination)

    def close(self) -> None:
        self._socket.close()
