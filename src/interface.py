"""OpenCV dashboard for the rock-paper-scissors game."""

import math

import cv2
import numpy as np


# BGR palette: dark navy, mint, lavender and warm amber.
BG = (24, 18, 15)
CARD = (39, 31, 26)
BORDER = (62, 51, 42)
WHITE = (245, 241, 231)
MUTED = (167, 151, 132)
MINT = (179, 231, 100)
LAVENDER = (246, 180, 164)
AMBER = (111, 202, 250)
RED = (130, 125, 250)

GESTURES = {
    "ROCK": "Pierre", "PAPER": "Feuille", "SCISSORS": "Ciseaux",
    "NO HAND": "Aucune main", "WAITING": "En attente",
    "UNKNOWN": "Geste incertain", None: "--",
}


def _panel(ui, x, y, w, h, color=CARD, radius=16):
    cv2.rectangle(ui, (x + radius, y), (x + w - radius, y + h), color, -1)
    cv2.rectangle(ui, (x, y + radius), (x + w, y + h - radius), color, -1)
    for cx, cy in ((x + radius, y + radius), (x + w - radius, y + radius),
                   (x + radius, y + h - radius), (x + w - radius, y + h - radius)):
        cv2.circle(ui, (cx, cy), radius, color, -1, cv2.LINE_AA)


def _text(ui, label, x, y, scale=0.55, color=WHITE, thickness=1):
    cv2.putText(ui, str(label), (x, y), cv2.FONT_HERSHEY_SIMPLEX,
                scale, color, thickness, cv2.LINE_AA)


def _center(ui, label, x, y, scale=0.55, color=WHITE, thickness=1):
    width = cv2.getTextSize(str(label), cv2.FONT_HERSHEY_SIMPLEX, scale, thickness)[0][0]
    _text(ui, label, x - width // 2, y, scale, color, thickness)


def _symbol(ui, move, cx, cy, color):
    """Small geometric badges drawn directly with OpenCV."""
    if move == "ROCK":
        pts = np.array([(cx - 20, cy + 14), (cx - 24, cy - 6),
                        (cx - 10, cy - 22), (cx + 15, cy - 20),
                        (cx + 25, cy), (cx + 15, cy + 19)], np.int32)
        cv2.polylines(ui, [pts], True, color, 3, cv2.LINE_AA)
    elif move == "PAPER":
        cv2.rectangle(ui, (cx - 18, cy - 24), (cx + 18, cy + 24), color, 2, cv2.LINE_AA)
        for dy in (-10, 0, 10):
            cv2.line(ui, (cx - 10, cy + dy), (cx + 10, cy + dy), color, 2, cv2.LINE_AA)
    elif move == "SCISSORS":
        for dx in (-13, 13):
            cv2.circle(ui, (cx + dx, cy + 15), 9, color, 2, cv2.LINE_AA)
            cv2.line(ui, (cx + dx, cy + 7), (cx - dx, cy - 24), color, 2, cv2.LINE_AA)
    else:
        _center(ui, "?", cx, cy + 12, 1.1, color, 2)


def draw_interface(frame, stable_gesture, confidence, game_state, remaining,
                   player_score, computer_score, draw_score, player_move,
                   computer_move, round_result, background_ready, status_message=""):
    """Return a fixed-size dashboard; preserve the input image and its overlays."""
    ui = np.full((800, 1120, 3), BG, dtype=np.uint8)
    _panel(ui, 24, 24, 46, 46, MINT, 13)
    _center(ui, "R", 47, 57, 0.8, BG, 2)
    _text(ui, "PIERRE / FEUILLE / CISEAUX", 86, 46, 0.78, WHITE, 2)
    _text(ui, "Un duel de gestes. A vous de jouer.", 87, 70, 0.48, MUTED)
    _panel(ui, 880, 30, 216, 36, CARD, 18)
    cv2.circle(ui, (898, 48), 4, MINT if background_ready else AMBER, -1)
    _text(ui, "PRET A JOUER" if background_ready else "CALIBRAGE REQUIS",
          911, 54, 0.43, MINT if background_ready else AMBER)

    # Camera card, with aspect ratio preserved for any camera resolution.
    _panel(ui, 24, 100, 672, 552)
    _text(ui, "01  /  VOTRE CAMERA", 42, 130, 0.48, MUTED)
    _text(ui, "EN DIRECT", 586, 130, 0.43, MINT)
    height, width = frame.shape[:2]
    ratio = min(640 / width, 480 / height)
    resized = cv2.resize(frame, (max(1, round(width * ratio)), max(1, round(height * ratio))))
    h, w = resized.shape[:2]
    x, y = 40 + (640 - w) // 2, 148 + (480 - h) // 2
    ui[y:y + h, x:x + w] = resized

    _panel(ui, 716, 100, 380, 126)
    _text(ui, "02  /  TABLEAU DES SCORES", 736, 130, 0.48, MUTED)
    for cx, label, score, color in ((784, "VOUS", player_score, MINT),
                                    (906, "EGALITES", draw_score, MUTED),
                                    (1028, "ORDI", computer_score, LAVENDER)):
        _center(ui, score, cx, 182, 1.1, color, 2)
        _center(ui, label, cx, 208, 0.39, MUTED)

    _panel(ui, 716, 242, 380, 146)
    _text(ui, "03  /  DETECTION", 736, 273, 0.48, MUTED)
    _text(ui, GESTURES.get(stable_gesture, stable_gesture), 736, 308, 0.74, WHITE, 2)
    confidence = max(0.0, min(1.0, confidence))
    _text(ui, "Stabilisation (pas precision)", 736, 336, 0.42, MUTED)
    _text(ui, f"{confidence:.0%}", 1030, 336, 0.45, MINT)
    _panel(ui, 736, 351, 340, 8, BORDER, 4)
    if confidence > 0:
        cv2.rectangle(ui, (740, 351), (740 + round(332 * confidence), 359), MINT, -1)

    _panel(ui, 716, 404, 380, 304)
    if not background_ready:
        _text(ui, "PREPARATION", 736, 438, 0.48, AMBER)
        _center(ui, "B", 906, 518, 2.0, AMBER, 2)
        _center(ui, "Retirez la main du cadre vert.", 906, 565, 0.49)
        _center(ui, "Appuyez sur B pour memoriser", 906, 595, 0.49, MUTED)
        _center(ui, "le fond, puis placez votre main.", 906, 620, 0.49, MUTED)
    elif game_state == "COUNTDOWN":
        _text(ui, "MANCHE EN COURS", 736, 438, 0.48, AMBER)
        cv2.circle(ui, (906, 536), 65, BORDER, 5, cv2.LINE_AA)
        _center(ui, max(0, math.ceil(remaining)), 906, 560, 2.3, AMBER, 3)
        _center(ui, "Choisissez votre geste !", 906, 645, 0.57)
        _center(ui, "Gardez la main bien stable.", 906, 677, 0.45, MUTED)
    elif game_state == "RESULT":
        title, color = {"WIN": ("VICTOIRE !", MINT), "LOSE": ("BIEN JOUE !", RED),
                        "DRAW": ("EGALITE", LAVENDER)}.get(round_result, ("A REESSAYER", AMBER))
        _center(ui, title, 906, 448, 0.8, color, 2)
        for cx, move, label, tint in ((810, player_move, "VOUS", MINT),
                                       (1002, computer_move, "ORDI", LAVENDER)):
            _symbol(ui, move, cx, 511, tint)
            _center(ui, GESTURES.get(move, "--"), cx, 562, 0.48)
            _center(ui, label, cx, 586, 0.38, MUTED)
        _center(ui, "VS", 906, 520, 0.5, MUTED)
        detail = {"WIN": "Cette manche est pour vous.", "LOSE": "L'ordinateur gagne la manche.",
                  "DRAW": "Meme geste, aucun gagnant."}.get(round_result, "Geste non reconnu : aucun point.")
        _center(ui, detail, 906, 631, 0.45, color)
        _center(ui, "ESPACE pour rejouer", 906, 678, 0.53)
    else:
        _text(ui, "A VOUS DE JOUER", 736, 438, 0.48, MINT)
        for cx, move in ((802, "ROCK"), (906, "PAPER"), (1010, "SCISSORS")):
            _symbol(ui, move, cx, 507, MINT)
        _center(ui, "Pret pour le duel ?", 906, 576, 0.7, WHITE, 2)
        _center(ui, "Appuyez sur ESPACE", 906, 621, 0.6, MINT)
        _center(ui, "puis montrez votre geste.", 906, 653, 0.48, MUTED)

    _text(ui, "GUIDE / APPRENTISSAGE", 40, 679, 0.4, MINT)
    _text(ui, status_message or "Main verticale, avant-bras vers le bas.", 40, 702, 0.43, MUTED)
    cv2.line(ui, (24, 730), (1096, 730), BORDER, 1)
    for x, key, label in ((24, "B", "Calibrer"), (210, "ESPACE", "Jouer"),
                           (452, "R", "Reinitialiser"), (697, "D", "Debug"), (908, "Q", "Quitter")):
        kw = 82 if key == "ESPACE" else 36
        _panel(ui, x, 750, kw, 30, CARD, 7)
        _center(ui, key, x + kw // 2, 771, 0.42, WHITE)
        _text(ui, label, x + kw + 10, 771, 0.44, MUTED)
    return ui
