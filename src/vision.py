"""Background segmentation and upright-hand analysis, independent of the UI."""
from dataclasses import dataclass
import math

import cv2
import numpy as np

try:
    from .gestures import classify_gesture, is_finger_gap
except ImportError:
    from gestures import classify_gesture, is_finger_gap


@dataclass
class Observation:
    gesture: str
    mask: np.ndarray
    preview: np.ndarray
    features: object = None
    message: str = ""


class HandDetector:
    def __init__(self):
        self.background = None
        self.noise = None
        self.samples = None
        self.started = 0.0

    def calibrate(self, now):
        self.background = None
        self.samples = []
        self.started = now

    def process(self, roi, now):
        preview = roi.copy()
        empty = np.zeros(roi.shape[:2], np.uint8)
        blurred = cv2.GaussianBlur(roi, (5, 5), 0).astype(np.float32)
        if self.samples is not None:
            # Keep a bounded, multi-frame sample during one second.
            if len(self.samples) < 30:
                self.samples.append(blurred)
            if now - self.started >= 1.0 and len(self.samples) >= 5:
                stack = np.stack(self.samples)
                self.background = np.median(stack, axis=0)
                self.noise = np.median(np.abs(stack - self.background), axis=0)
                self.samples = None
            return Observation("WAITING", empty, preview, message="Capture du fond : retirez la main")
        if self.background is None:
            return Observation("WAITING", empty, preview, message="B : capturer le fond sans la main")
        if self.background.shape != blurred.shape:
            self.calibrate(now)
            return Observation("WAITING", empty, preview, message="Taille camera modifiee : recalibrage")

        delta = blurred - self.background
        # Compensate a uniform exposure change using the majority background.
        offset = np.median(delta, axis=(0, 1))
        delta -= offset
        threshold = np.maximum(22.0, 6.0 * self.noise + 12.0)
        mask = (np.any(np.abs(delta) > threshold, axis=2).astype(np.uint8) * 255)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        return analyze_mask(mask, preview)


def analyze_mask(mask, preview=None):
    """Remove the lower forearm before measuring the hand silhouette.

    Assumes fingers point up and the forearm enters from below. Rejects
    masks that are too small, fill the ROI, or clip the fingers at its edges.
    """
    if preview is None:
        preview = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
    else:
        preview = preview.copy()
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    min_area = max(300, mask.size * 0.015)
    contours = [c for c in contours if cv2.contourArea(c) >= min_area]
    if not contours:
        return Observation("NO HAND", mask, preview, message="Placez la main dans le cadre")
    contours.sort(key=cv2.contourArea, reverse=True)
    contour = contours[0]
    if len(contours) > 1 and cv2.contourArea(contours[1]) > cv2.contourArea(contour) * 0.4:
        return Observation("UNKNOWN", mask, preview, message="Plusieurs objets : recapturez le fond")
    if cv2.contourArea(contour) / mask.size > 0.65:
        return Observation("UNKNOWN", mask, preview, message="Reculez la main ou recapturez le fond")
    x, y, w, h = cv2.boundingRect(contour)
    if y <= 1 or x <= 1 or x + w >= mask.shape[1] - 1:
        return Observation("UNKNOWN", mask, preview, message="Gardez la main entiere dans le cadre")
    filled = np.zeros_like(mask)
    cv2.drawContours(filled, [contour], -1, 255, -1)
    distance = cv2.distanceTransform(filled, cv2.DIST_L2, 5)
    # Search the upper part only: the thick forearm must not become the palm.
    search = distance.copy()
    search[y + max(1, round(h * 0.65)):] = 0
    _, radius, _, center = cv2.minMaxLoc(search)
    if radius < 6:
        return Observation("UNKNOWN", mask, preview, message="Main trop petite ou masque incomplet")
    cut = min(mask.shape[0], round(center[1] + 1.25 * radius))
    filled[cut:] = 0
    hand_contours, _ = cv2.findContours(filled, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    contour = max(hand_contours, key=cv2.contourArea)
    contour = cv2.approxPolyDP(contour, max(1.0, radius * 0.025), True)
    area = cv2.contourArea(contour)
    hull = cv2.convexHull(contour)
    hull_area = cv2.contourArea(hull)
    if area < min_area or hull_area <= 0:
        return Observation("UNKNOWN", filled, preview, message="Contour incomplet")
    bounds = cv2.boundingRect(contour)
    x, y, w, h = bounds
    gaps = 0
    indices = cv2.convexHull(contour, returnPoints=False)
    defects = None
    if len(indices) >= 3 and len(contour) > len(indices):
        try:
            defects = cv2.convexityDefects(contour, indices)
        except cv2.error:
            return Observation("UNKNOWN", filled, preview, message="Contour instable")
    if defects is not None:
        for s, e, f, depth in defects.reshape(-1, 4):
            start, end, far = (tuple(contour.reshape(-1, 2)[i]) for i in (s, e, f))
            a, b, c = math.dist(start, end), math.dist(start, far), math.dist(end, far)
            if not b or not c:
                continue
            angle = math.degrees(math.acos(np.clip((b*b + c*c - a*a)/(2*b*c), -1, 1)))
            if angle < 95 and depth / 256 > max(8, radius * 0.35):
                valid = is_finger_gap(start, end, far, bounds)
                if valid:
                    gaps += 1
                cv2.circle(preview, far, 4, (0, 0, 255) if valid else (0, 165, 255), -1)
    solidity = area / hull_area
    features = np.array([solidity, area / (w*h), w / h, gaps / 4,
                         (center[1] - y) / radius], dtype=float)
    gesture = classify_gesture(gaps, solidity)
    cv2.drawContours(preview, [contour], -1, (0, 255, 0), 2)
    cv2.drawContours(preview, [hull], -1, (255, 160, 0), 1)
    cv2.circle(preview, center, round(radius), (255, 255, 0), 1)
    cv2.line(preview, (0, cut), (mask.shape[1] - 1, cut), (0, 165, 255), 2)
    cv2.putText(preview, f"Gaps {gaps} / Solidity {solidity:.2f}", (5, 20),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
    return Observation(gesture, filled, preview, features,
                       "Main verticale, doigts vers le haut")
