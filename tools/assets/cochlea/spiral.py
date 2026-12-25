"""The lateral-wall spiral the canal follows, in the OCF (see generate_cochlea)."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .params import kf, p

def smoothstep(x: np.ndarray | float) -> np.ndarray:
    """0 below 0, 1 above 1, and the cubic 3x^2 - 2x^3 in between: a smooth blend."""
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


# --------------------------------------------------------------------------
# Spiral model
# --------------------------------------------------------------------------


# The angle below 0 deg at which the hook's opening (hook_opening) is given.
HOOK_OPENING_REFERENCE = math.radians(30.0)


@dataclass(frozen=True)
class Spiral:
    """Lateral-wall spiral R(t) = limit + c * exp(-b t), t in radians, from the round window (0)
    to the apex: a logarithmic spiral whose radius shrinks towards a limit instead of the axis, so
    the apical turn tightens less. Below 0 lies the hook: the curve opens out from the spiral
    (hook_opening)."""

    c: float
    b: float
    limit: float
    theta_max: float

    @staticmethod
    def from_parameters() -> Spiral:
        """The model's spiral. Its limit is our illustrative choice; given it, its scale and decay
        are fitted to measured lateral-wall lengths."""
        return Spiral(
            c=p("lateral_wall_spiral_scale"),
            b=p("lateral_wall_spiral_decay"),
            limit=p("lateral_wall_spiral_limit"),
            theta_max=math.radians(p("angular_length")),
        )

    def lateral_radius(self, t: np.ndarray | float) -> np.ndarray | float:
        ts = np.asarray(t, dtype=float)
        hook = np.minimum(ts, 0.0) / HOOK_OPENING_REFERENCE
        return (self.limit + self.c * np.exp(-self.b * ts)) * (1.0 + p("hook_opening") * hook * hook)

    def fraction(self, t: np.ndarray | float) -> np.ndarray:
        return np.clip(np.asarray(t) / self.theta_max, 0.0, 1.0)

    def half_width(self, t: np.ndarray | float) -> np.ndarray:
        """Half the canal's radial width: from its keyframes, capped near the apex so that the canal is
        at most 80 % of the lateral-wall radius wide (canal_width's note)."""
        ts = np.asarray(t, dtype=float)
        w = np.vectorize(lambda x: 0.5 * kf("canal_width", x), otypes=[float])(ts)
        return np.minimum(w, 0.4 * self.lateral_radius(ts))

    def center_radius(self, t: np.ndarray | float) -> np.ndarray:
        return self.lateral_radius(t) - self.half_width(t)

    def center_z(self, t: np.ndarray | float) -> np.ndarray:
        s = self.fraction(t)
        return p("centerline_rise") * s ** p("rise_exponent")

    def point(self, t: float, u: float, v: float) -> np.ndarray:
        """OCF point at angle t with in-section offsets (u radial, v axial)."""
        r = float(self.center_radius(t)) + u
        return np.array([r * math.cos(t), r * math.sin(t), float(self.center_z(t)) + v])
