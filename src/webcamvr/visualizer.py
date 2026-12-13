"""OpenCV virtual-controller diagnostics overlay."""

from __future__ import annotations

import cv2

from .models import VirtualController


def draw_controller(frame, state: VirtualController, fps: float):
    height, width = frame.shape[:2]
    panel_w = 310
    overlay = frame.copy()
    cv2.rectangle(overlay, (width - panel_w, 0), (width, height), (18, 22, 28), -1)
    cv2.addWeighted(overlay, 0.82, frame, 0.18, 0, frame)

    x0 = width - panel_w + 18
    y = 30
    color = (235, 240, 245)
    muted = (155, 170, 185)
    cv2.putText(frame, "WEBCAMVR  |  v0.1", (x0, y), cv2.FONT_HERSHEY_SIMPLEX, 0.58, color, 2)
    y += 34
    status = "TRACKING" if state.tracking_ok else "NO TRACKING"
    status_color = (80, 220, 120) if state.tracking_ok else (80, 110, 245)
    cv2.putText(frame, status, (x0, y), cv2.FONT_HERSHEY_SIMPLEX, 0.55, status_color, 2)
    y += 28
    cv2.putText(frame, f"FPS: {fps:.1f}", (x0, y), cv2.FONT_HERSHEY_SIMPLEX, 0.48, muted, 1)
    y += 36

    def stick(label: str, sx: float, sy: float):
        nonlocal y
        cv2.putText(frame, label, (x0, y), cv2.FONT_HERSHEY_SIMPLEX, 0.48, color, 1)
        y += 12
        cx, cy, radius = x0 + 55, y + 42, 38
        cv2.circle(frame, (cx, cy), radius, muted, 1)
        px = int(cx + sx * radius)
        py = int(cy - sy * radius)
        cv2.circle(frame, (px, py), 8, (70, 200, 255), -1)
        cv2.putText(frame, f"X {sx:+.2f}  Y {sy:+.2f}", (x0 + 112, y + 47),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, muted, 1)
        y += 100

    stick("LEFT STICK", state.left_stick_x, state.left_stick_y)
    stick("RIGHT STICK", state.right_stick_x, state.right_stick_y)

    def bar(label: str, value: float):
        nonlocal y
        cv2.putText(frame, f"{label}: {value:.2f}", (x0, y), cv2.FONT_HERSHEY_SIMPLEX, 0.43, color, 1)
        y += 9
        cv2.rectangle(frame, (x0, y), (x0 + 250, y + 9), (65, 75, 85), -1)
        cv2.rectangle(frame, (x0, y), (x0 + int(250 * value), y + 9), (70, 200, 255), -1)
        y += 25

    bar("LEFT TRIGGER", state.left_trigger)
    bar("RIGHT TRIGGER", state.right_trigger)
    buttons = [
        ("L GRIP", state.left_grip), ("R GRIP", state.right_grip),
        ("A", state.a), ("B", state.b), ("X", state.x), ("Y", state.y),
    ]
    cv2.putText(frame, "BUTTONS", (x0, y), cv2.FONT_HERSHEY_SIMPLEX, 0.46, color, 1)
    y += 24
    for label, pressed in buttons:
        c = (70, 210, 120) if pressed else muted
        cv2.putText(frame, f"[{'ON' if pressed else '  '}] {label}", (x0, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, c, 1)
        y += 22

    cv2.putText(frame, "Q / ESC: quit", (x0, height - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.42, muted, 1)
    return frame
