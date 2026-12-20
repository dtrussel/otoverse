"""The logarithmic lateral-wall spiral the canal follows, in the OCF (see generate_cochlea)."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .params import kf, p

# --------------------------------------------------------------------------
# Spiral model
# --------------------------------------------------------------------------


# The angle below 0 deg at which the hook's opening (hook_opening) is given.
HOOK_OPENING_REFERENCE = math.radians(30.0)


@dataclass(frozen=True)
class Spiral:
    """Logarithmic lateral-wall spiral R(t) = c * exp(-b t), t in radians, from the round window
    (0) to the apex. Below 0 lies the hook: the curve opens out from the spiral (hook_opening)."""

    c: float
    b: float
    theta_max: float

    @staticmethod
    def fit(diameter_a: float, theta_max: float, apex_radius: float) -> Spiral:
        # Solve c * (1 + e^{-b pi}) = A and c * e^{-b theta_max} = r_apex for b.
        def residual(b: float) -> float:
            return apex_radius * math.exp(b * theta_max) * (1 + math.exp(-b * math.pi)) - diameter_a

        lo, hi = 1e-6, 2.0
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if residual(mid) > 0:
                hi = mid
            else:
                lo = mid
        b = 0.5 * (lo + hi)
        c = apex_radius * math.exp(b * theta_max)
        return Spiral(c=c, b=b, theta_max=theta_max)

    def lateral_radius(self, t: np.ndarray | float) -> np.ndarray | float:
        ts = np.asarray(t, dtype=float)
        hook = np.minimum(ts, 0.0) / HOOK_OPENING_REFERENCE
        return self.c * np.exp(-self.b * ts) * (1.0 + p("hook_opening") * hook * hook)

    def fraction(self, t: np.ndarray | float) -> np.ndarray:
        return np.clip(np.asarray(t) / self.theta_max, 0.0, 1.0)

    def half_width(self, t: np.ndarray | float) -> np.ndarray:
        """Half the canal's radial width: from its keyframes, capped by the room near the apex."""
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
