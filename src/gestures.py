"""Heuristics for gestures extracted from a segmented hand contour."""

# A fist usually fills most of its convex hull. This starting threshold
# should be checked against real camera images, especially with a visible wrist.
ROCK_MIN_SOLIDITY = 0.90


def is_finger_gap(start, end, far, bounds):
    """Reject wrist notches for an upright hand, with the forearm below it.

    A finger valley lies below both fingertips. A wrist notch typically has
    one hull endpoint down on the forearm instead. Use relative distances
    so this check follows the scale of the contour.
    """
    _, top, _, height = bounds
    tip_margin = 0.04 * height
    return (
        start[1] < far[1] - tip_margin
        and end[1] < far[1] - tip_margin
        and far[1] < top + 0.75 * height
    )


def classify_gesture(defect_count, solidity):
    """Tolerate one spurious notch on a compact fist, without overriding paper."""
    if defect_count == 0:
        return "ROCK"
    if defect_count == 1:
        return "ROCK" if solidity >= ROCK_MIN_SOLIDITY else "SCISSORS"
    if defect_count in (3, 4):
        return "PAPER"
    return "UNKNOWN"


class GestureStabilizer:
    """Require a gesture to stay unchanged for a duration, independent of FPS."""
    def __init__(self, duration=0.35):
        self.duration = duration
        self.reset()

    def reset(self):
        self.candidate = None
        self.since = None

    def update(self, gesture, now):
        if gesture not in ("ROCK", "PAPER", "SCISSORS"):
            self.reset()
            return gesture, 0.0
        if gesture != self.candidate:
            self.candidate, self.since = gesture, now
        progress = min(1.0, max(0.0, (now - self.since) / self.duration))
        return (gesture if progress >= 1.0 else "WAITING"), progress


class GestureProfiles:
    """Optional session-local examples of each gesture; never train on predictions."""
    def __init__(self):
        self.profiles = {}
        self.target = None
        self.samples = []
        self.started = 0.0
        self.last_sample = -1.0
        self.message = ""

    @property
    def ready(self):
        return len(self.profiles) == 3

    def start(self, gesture, now):
        self.target = gesture
        self.samples = []
        self.started = now
        self.last_sample = -1.0

    def collect(self, features, now):
        import numpy as np
        if self.target is None:
            return
        if now - self.started > 8:
            self.message = "Apprentissage annule : main non detectee"
            self.target = None
            return
        # Allow time to release the key and form the requested pose.
        if now - self.started < 1 or features is None or now - self.last_sample < 0.08:
            return
        self.samples.append(features.copy())
        self.last_sample = now
        if len(self.samples) >= 20:
            self.profiles[self.target] = np.median(self.samples, axis=0)
            self.message = "Geste memorise (%d/3)" % len(self.profiles)
            self.target = None

    def predict(self, features, fallback):
        import numpy as np
        if not self.ready or features is None:
            return fallback
        scale = np.array([0.15, 0.2, 0.5, 0.5, 1.0])
        distances = sorted((float(np.linalg.norm((features - value) / scale)), label)
                           for label, value in self.profiles.items())
        best, label = distances[0]
        second = distances[1][0]
        # Reject poses far from every example or ambiguous between two classes.
        if best > 2.0 or second - best < 0.25:
            return "UNKNOWN"
        return label
