"""Shared, game-independent tracking and controller data models."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class Point:
    """A normalized image point. x and y are usually in the range 0..1."""

    x: float
    y: float
    z: float = 0.0
    visibility: float = 1.0


@dataclass
class TrackingFrame:
    """One timestamped sample from the tracking backend."""

    timestamp: float
    face: list[Point] = field(default_factory=list)
    pose: list[Point] = field(default_factory=list)
    left_hand: list[Point] = field(default_factory=list)
    right_hand: list[Point] = field(default_factory=list)
    head_center: Optional[Point] = None
    tracking_ok: bool = False


@dataclass
class VirtualController:
    """Normalized controller state; no real game inputs are sent in v0.1."""

    left_stick_x: float = 0.0
    left_stick_y: float = 0.0
    right_stick_x: float = 0.0
    right_stick_y: float = 0.0
    left_trigger: float = 0.0
    right_trigger: float = 0.0
    left_grip: bool = False
    right_grip: bool = False
    a: bool = False
    b: bool = False
    x: bool = False
    y: bool = False
    menu: bool = False
    tracking_ok: bool = False

    def release_all(self) -> None:
        """Return every control to a neutral state."""
        self.left_stick_x = 0.0
        self.left_stick_y = 0.0
        self.right_stick_x = 0.0
        self.right_stick_y = 0.0
        self.left_trigger = 0.0
        self.right_trigger = 0.0
        self.left_grip = False
        self.right_grip = False
        self.a = self.b = self.x = self.y = self.menu = False
        self.tracking_ok = False
