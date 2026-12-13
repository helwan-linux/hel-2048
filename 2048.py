#!/usr/bin/env python3
import math
import os
import random
import sys
from array import array

import pygame
import helwan_tiles as ht

# ============================================================
# Helwan 2048 - Special Edition + Classic
# Copyright (c) 2026 Saeed Badreldin. All rights reserved.
# ============================================================

# ------------------------------------------------------------
# الأبعاد
# ------------------------------------------------------------

SCREEN_WIDTH = 920
SCREEN_HEIGHT = 640

GRID_SIZE = 4
TILE_SIZE = 110
TILE_MARGIN = 16
TILE_PAD = 14                      # هامش للتوهج حول المربع

BOARD_SIZE = GRID_SIZE * TILE_SIZE + (GRID_SIZE + 1) * TILE_MARGIN
BOARD_X = 40
BOARD_Y = 100
BOARD_RECT = pygame.Rect(BOARD_X, BOARD_Y, BOARD_SIZE, BOARD_SIZE)

SIDE_X = 600
SIDE_W = 280

SLIDE_TIME = 0.11
POP_TIME = 0.20
WIN_TILE = 2048

# مسار ملفات اللعبة
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ICON_PATH = os.path.join(BASE_DIR, "icon.png")

# ملفات حفظ أعلى نتيجة (في مجلد المستخدم)
DATA_DIR = os.path.join(
    os.path.expanduser("~"), ".local", "share", "helwan-2048"
)
SCORE_FILES = {
    "special": os.path.join(DATA_DIR, "score.txt"),          # نفس الملف القديم
    "classic": os.path.join(DATA_DIR, "score_classic.txt"),
}

MODE_ORDER = ["special", "classic"]


# ============================================================
# الألوان والثيمات
# ============================================================

SPECIAL_PALETTE = {
    2: (56, 178, 172),
    4: (49, 151, 149),
    8: (221, 107, 32),
    16: (237, 137, 54),
    32: (246, 173, 85),
    64: (250, 204, 21),
    128: (72, 187, 120),
    256: (56, 161, 105),
    512: (47, 133, 90),
    1024: (129, 140, 248),
    2048: (99, 102, 241),
}
SPECIAL_EXTRA = [
    (236, 72, 153), (217, 70, 239), (244, 63, 94), (251, 146, 60),
]

SPECIAL_TILE_COLORS = {
    -1: (239, 68, 68),      # Bomb
    -2: (168, 85, 247),     # Joker
    -3: (234, 179, 8),      # Virus
    -4: (15, 23, 42),       # Black Hole
    -5: (14, 165, 233),     # Mirror
}

SPECIAL_LABELS = {
    -1: "BOMB", -2: "JOKER", -3: "VIRUS", -4: "HOLE", -5: "MIRROR",
}

CLASSIC_PALETTE = {
    2: (238, 228, 218),
    4: (237, 224, 200),
    8: (242, 177, 121),
    16: (245, 149, 99),
    32: (246, 124, 95),
    64: (246, 94, 59),
    128: (237, 207, 114),
    256: (237, 204, 97),
    512: (237, 200, 80),
    1024: (237, 197, 63),
    2048: (237, 194, 46),
}

THEMES = {
    "special": dict(
        title="SPECIAL EDITION",
        bg_top=(17, 23, 40), bg_bot=(42, 33, 86),
        board=(14, 19, 33), board_edge=(62, 75, 108),
        empty=(33, 42, 64),
        card=(30, 38, 62, 215), card_edge=(72, 86, 124),
        card_label=(160, 174, 192), card_value=(255, 255, 255),
        text=(255, 255, 255), sub=(160, 174, 192),
        accent=(99, 102, 241), gold=(250, 204, 21),
        btn=(52, 64, 94), btn_hover=(76, 92, 134), btn_text=(255, 255, 255),
        shadow_alpha=34,
    ),
    "classic": dict(
        title="CLASSIC",
        bg_top=(251, 248, 239), bg_bot=(240, 233, 217),
        board=(187, 173, 160), board_edge=(165, 150, 138),
        empty=(205, 193, 180),
        card=(187, 173, 160, 255), card_edge=(165, 150, 138),
        card_label=(238, 228, 218), card_value=(255, 255, 255),
        text=(119, 110, 101), sub=(160, 148, 135),
        accent=(237, 194, 46), gold=(255, 255, 255),
        btn=(143, 122, 102), btn_hover=(166, 144, 122),
        btn_text=(249, 246, 242),
        shadow_alpha=26,
    ),
}


# ============================================================
# دوال مساعدة
# ============================================================

def mix(c1, c2, k):
    """مزج لونين."""
    k = max(0.0, min(1.0, k))
    return tuple(int(c1[i] + (c2[i] - c1[i]) * k) for i in range(3))


def lerp(a, b, k):
    return a + (b - a) * k


def ease_out(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def ease_out_back(p):
    p = max(0.0, min(1.0, p))
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


def load_font(size, bold=True):
    names = (
        "inter,dejavusans,ubuntu,cantarell,notosans,segoeui,"
        "liberationsans,arial,helvetica"
    )
    try:
        path = pygame.font.match_font(names, bold=bold)
    except Exception:
        path = None
    if path:
        return pygame.font.Font(path, size)
    return pygame.font.Font(None, int(size * 1.25))


def vgrad(w, h, top, bot):
    """سطح بتدرج رأسي."""
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    for y in range(h):
        k = y / max(1, h - 1)
        pygame.draw.line(surf, mix(top, bot, k), (0, y), (w, y))
    return surf


def round_mask(surf, radius):
    """قص زوايا السطح بشكل دائري."""
    mask = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
    pygame.draw.rect(
        mask, (255, 255, 255, 255), mask.get_rect(), border_radius=radius
    )
    surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    return surf


def wrap_text(text, font, width):
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        test = (cur + " " + word).strip()
        if font.size(test)[0] <= width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text(surf, text, font, color, pos, anchor="center",
              shadow=None, alpha=255):
    img = font.render(text, True, color)
    if alpha < 255:
        img.set_alpha(alpha)
    rect = img.get_rect()
    setattr(rect, anchor, (int(pos[0]), int(pos[1])))
    if shadow:
        sh = font.render(text, True, shadow[0])
        sh.set_alpha(shadow[1] if alpha >= 255 else min(shadow[1], alpha))
        surf.blit(sh, rect.move(0, shadow[2]))
    surf.blit(img, rect)
    return rect


def panel(surf, rect, color, radius=14, edge=None, edge_w=2):
    """لوحة بزوايا دائرية تدعم الشفافية."""
    tmp = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
    pygame.draw.rect(tmp, color, tmp.get_rect(), border_radius=radius)
    if edge:
        pygame.draw.rect(
            tmp, edge, tmp.get_rect(), edge_w, border_radius=radius
        )
    surf.blit(tmp, rect.topleft)


_SHADOW_CACHE = {}


def soft_shadow(surf, rect, radius=16, alpha=40, spread=14, dy=8):
    key = (rect.w, rect.h, radius, alpha, spread)
    sh = _SHADOW_CACHE.get(key)
    if sh is None:
        sh = pygame.Surface(
            (rect.w + spread * 2, rect.h + spread * 2), pygame.SRCALPHA
        )
        steps = 7
        for i in range(steps):
            grow = spread - int(spread * i / steps)
            a = max(1, int(alpha / steps * 1.4))
            r = pygame.Rect(
                spread - grow, spread - grow,
                rect.w + grow * 2, rect.h + grow * 2,
            )
            tmp = pygame.Surface(r.size, pygame.SRCALPHA)
            pygame.draw.rect(
                tmp, (0, 0, 0, a), tmp.get_rect(),
                border_radius=radius + grow,
            )
            sh.blit(tmp, r.topleft)
        _SHADOW_CACHE[key] = sh
    surf.blit(sh, (rect.x - spread, rect.y - spread + dy))


def cell_pos(r, c):
    """الإحداثي العلوي الأيسر للخلية."""
    return (
        BOARD_X + TILE_MARGIN + c * (TILE_SIZE + TILE_MARGIN),
        BOARD_Y + TILE_MARGIN + r * (TILE_SIZE + TILE_MARGIN),
    )


def cell_center(r, c):
    x, y = cell_pos(r, c)
    return (x + TILE_SIZE / 2, y + TILE_SIZE / 2)


# ============================================================
# الصوت (يتم توليده برمجياً، بدون ملفات خارجية)
# ============================================================

class SoundBank:
    def __init__(self):
        self.enabled = True
        self.ok = False
        self.fx = {}
        try:
            pygame.mixer.init(22050, -16, 1, 512)
            info = pygame.mixer.get_init()
            self.rate = info[0]
            self.channels = info[2]
            self.ok = True
            self.fx["move"] = self._render([(250, 190, 0.05, 0.1)], 0.16)
            self.fx["merge"] = self._render([(420, 640, 0.09, 0.0)], 0.28)
            self.fx["big"] = self._render(
                [(523, 523, 0.07, 0.0), (659, 659, 0.07, 0.0),
                 (784, 784, 0.12, 0.0)], 0.3)
            self.fx["bomb"] = self._render([(160, 40, 0.38, 0.75)], 0.5)
            self.fx["eat"] = self._render([(520, 140, 0.16, 0.2)], 0.3)
            self.fx["click"] = self._render([(600, 500, 0.04, 0.0)], 0.2)
            self.fx["over"] = self._render(
                [(330, 300, 0.16, 0.0), (277, 250, 0.16, 0.0),
                 (220, 150, 0.4, 0.0)], 0.32)
            self.fx["win"] = self._render(
                [(523, 523, 0.1, 0.0), (659, 659, 0.1, 0.0),
                 (784, 784, 0.1, 0.0), (1046, 1046, 0.3, 0.0)], 0.32)
        except (pygame.error, OSError, NotImplementedError):
            self.ok = False

    def _render(self, notes, vol):
        buf = array("h")
        phase = 0.0
        for f0, f1, dur, noise in notes:
            n = max(1, int(self.rate * dur))
            for i in range(n):
                k = i / n
                f = f0 + (f1 - f0) * k
                phase += 2 * math.pi * f / self.rate
                env = ((1 - k) ** 1.4) * min(1.0, i / 60.0)
                s = (
                    math.sin(phase) * (1 - noise)
                    + random.uniform(-1, 1) * noise
                )
                val = int(32767 * vol * env * s)
                for _ in range(self.channels):
                    buf.append(val)
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def play(self, name):
        if self.ok and self.enabled:
            snd = self.fx.get(name)
            if snd:
                snd.play()


# ============================================================
# منطق اللعبة (بدون أي اعتماد على الرسم)
# ============================================================

def load_score(mode):
    try:
        path = SCORE_FILES[mode]
        if os.path.isfile(path):
            with open(path, "r", encoding="utf-8") as f:
                return int(f.read().strip())
    except (OSError, ValueError):
        pass
    return 0


def save_score(mode, value):
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(SCORE_FILES[mode], "w", encoding="utf-8") as f:
            f.write(str(value))
    except OSError:
        pass


class Game2048:
    """منطق اللعبة: وضع special (الخلايا الخاصة) أو classic."""

    def __init__(self, mode="special"):
        self.mode = mode
        self.high_score = load_score(mode)
        self.reset()

    # --------------------------------------------------------
    def reset(self):
        self.grid = [[0] * GRID_SIZE for _ in range(GRID_SIZE)]
        self.score = 0
        self.moves = 0
        self.prev_grid = None
        self.prev_score = 0
        self.state = "play"          # play | won | over
        self.keep_going = False
        self.anim = None
        self.add_new_tile()
        self.add_new_tile()

    # --------------------------------------------------------
    # High Score
    # --------------------------------------------------------
    def update_high_score(self):
        if self.score > self.high_score:
            self.high_score = self.score
            save_score(self.mode, self.high_score)
            return True
        return False

    # --------------------------------------------------------
    # Undo
    # --------------------------------------------------------
    def undo(self):
        if self.prev_grid is None:
            return False
        self.grid = [row[:] for row in self.prev_grid]
        self.score = self.prev_score
        self.prev_grid = None
        self.prev_score = 0
        self.anim = None
        self.state = "play"
        return True

    # --------------------------------------------------------
    # خلايا جديدة
    # --------------------------------------------------------
    def add_new_tile(self):
        empty = [
            (r, c)
            for r in range(GRID_SIZE)
            for c in range(GRID_SIZE)
            if self.grid[r][c] == 0
        ]
        if not empty:
            return None

        r, c = random.choice(empty)

        if self.mode == "special":
            rv = random.random()
            if rv < 0.04:
                self.grid[r][c] = -1       # Bomb
            elif rv < 0.08:
                self.grid[r][c] = -2       # Joker
            elif rv < 0.12:
                self.grid[r][c] = -3       # Virus
            elif rv < 0.15:
                self.grid[r][c] = -4       # Black Hole
            elif rv < 0.18:
                self.grid[r][c] = -5       # Mirror
            else:
                self.grid[r][c] = 4 if random.random() > 0.9 else 2
        else:
            self.grid[r][c] = 4 if random.random() > 0.9 else 2

        return (r, c)

    # --------------------------------------------------------
    # Virus
    # --------------------------------------------------------
    def process_virus_tick(self):
        """الفيروس يدمر خلية عادية مجاورة عند كل حركة ناجحة."""
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if self.grid[r][c] != -3:
                    continue
                for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                    if not (0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE):
                        continue
                    if self.grid[nr][nc] > 0:
                        self.grid[nr][nc] = 0
                        break

    # --------------------------------------------------------
    # ضغط ودمج صف واحد (نفس القواعد الأصلية + تتبّع للحركة)
    # --------------------------------------------------------
    def compress(self, row):
        """
        يرجع: (الصف النهائي، زيادة النقاط، فهارس الدمج،
               مسارات الحركة [(من، إلى، يختفي)]، موضع القنبلة أو None)
        """
        items = [[v, [i]] for i, v in enumerate(row) if v != 0]

        score_increase = 0
        merged = []
        bomb_at = None
        bomb_tracks = None

        i = 0
        while i < len(items) - 1:
            val1 = items[i][0]
            val2 = items[i + 1][0]

            # Bomb
            if val1 == -1 or val2 == -1:
                score_increase += 100
                merged.append(i)
                bomb_at = i if val1 == -1 else i + 1
                bomb_tracks = [
                    (src, k, True)
                    for k, it in enumerate(items)
                    for src in it[1]
                ]
                items = []
                break

            # Black Hole
            elif val1 == -4 and val2 != 0:
                score_increase += 150
                merged.append(i)
                items[i][1] += items[i + 1][1]
                items.pop(i + 1)

            elif val2 == -4 and val1 != 0:
                score_increase += 150
                merged.append(i)
                items[i + 1][1] += items[i][1]
                items.pop(i)

            # Mirror
            elif val1 == -5 and val2 > 0:
                items[i][0] = val2
                score_increase += val2
                merged.append(i)

            elif val2 == -5 and val1 > 0:
                items[i + 1][0] = val1
                score_increase += val1
                merged.append(i + 1)

            # Joker
            elif val1 == -2 and val2 > 0:
                items[i][0] = val2 * 2
                score_increase += val2 * 2
                merged.append(i)
                items[i][1] += items[i + 1][1]
                items.pop(i + 1)

            elif val2 == -2 and val1 > 0:
                items[i][0] = val1 * 2
                score_increase += val1 * 2
                merged.append(i)
                items[i][1] += items[i + 1][1]
                items.pop(i + 1)

            # الدمج العادي
            elif val1 == val2 and val1 > 0:
                items[i][0] *= 2
                score_increase += items[i][0]
                merged.append(i)
                items[i][1] += items[i + 1][1]
                items.pop(i + 1)

            i += 1

        final_row = [it[0] for it in items if it[0] != 0]
        final_row += [0] * (GRID_SIZE - len(final_row))

        if bomb_tracks is not None:
            tracks = bomb_tracks
        else:
            tracks = [
                (src, j, False)
                for j, it in enumerate(items)
                for src in it[1]
            ]

        return final_row, score_increase, merged, tracks, bomb_at

    # --------------------------------------------------------
    # تنفيذ حركة
    # --------------------------------------------------------
    @staticmethod
    def _line_coords(direction, L):
        n = GRID_SIZE
        if direction == "left":
            return [(L, c) for c in range(n)]
        if direction == "right":
            return [(L, c) for c in range(n - 1, -1, -1)]
        if direction == "up":
            return [(r, L) for r in range(n)]
        return [(r, L) for r in range(n - 1, -1, -1)]      # down

    @staticmethod
    def _consumed(before, after):
        out = []
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if before[r][c] > 0 and after[r][c] == 0:
                    out.append((r, c, before[r][c]))
        return out

    def move(self, direction):
        """يرجع None إذا لم تحدث حركة، وإلا قاموس بكل تفاصيل الحركة."""
        if self.state != "play":
            return None

        orig = [row[:] for row in self.grid]
        orig_score = self.score

        new_grid = [row[:] for row in self.grid]
        moved = False
        gain = 0
        tracks = []
        merged = set()
        bomb_cells = []

        for L in range(GRID_SIZE):
            coords = self._line_coords(direction, L)
            line = [orig[r][c] for r, c in coords]

            final, inc, mi, trk, bomb_at = self.compress(line)

            if final != line:
                moved = True

            for (r, c), v in zip(coords, final):
                new_grid[r][c] = v

            gain += inc

            for idx in mi:
                merged.add(coords[idx])

            for src, dst, fade in trk:
                tracks.append((coords[src], coords[dst], line[src], fade))

            if bomb_at is not None:
                bomb_cells.append(coords[bomb_at])

        if not moved:
            return None

        # حفظ حالة Undo
        self.prev_grid = orig
        self.prev_score = orig_score

        self.grid = new_grid
        self.score += gain
        self.moves += 1

        ghosts = []

        before = [row[:] for row in self.grid]
        self.process_virus_tick()
        for r, c, v in self._consumed(before, self.grid):
            ghosts.append((r, c, v, "virus"))

        before = [row[:] for row in self.grid]
        ht.process_black_hole_effect(self.grid, GRID_SIZE)
        for r, c, v in self._consumed(before, self.grid):
            ghosts.append((r, c, v, "hole"))

        new_best = self.update_high_score()

        spawn = self.add_new_tile()

        merged_cells = [
            (r, c, self.grid[r][c])
            for (r, c) in merged
            if self.grid[r][c] != 0
        ]

        # حالة اللعبة
        top = max(v for row in self.grid for v in row)
        if self.check_game_over() == "LOSE":
            self.state = "over"
        elif not self.keep_going and top >= WIN_TILE:
            self.state = "won"

        return {
            "tracks": tracks,
            "merged": merged_cells,
            "ghosts": ghosts,
            "bombs": bomb_cells,
            "spawn": spawn,
            "gain": gain,
            "new_best": new_best,
        }

    # --------------------------------------------------------
    # Game Over
    # --------------------------------------------------------
    def check_game_over(self):
        if any(0 in row for row in self.grid):
            return None

        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE - 1):
                a = self.grid[r][c]
                b = self.grid[r][c + 1]
                if a == b or a < 0 or b < 0:
                    return None

        for c in range(GRID_SIZE):
            for r in range(GRID_SIZE - 1):
                a = self.grid[r][c]
                b = self.grid[r + 1][c]
                if a == b or a < 0 or b < 0:
                    return None

        return "LOSE"


# ============================================================
# رسم المربعات (مع كاش)
# ============================================================

class TileArt:
    def __init__(self):
        self.fonts = {}
        self.cache = {}
        self.small_cache = {}
        self.label_font = load_font(15)
        self.size = TILE_SIZE + TILE_PAD * 2

    def font(self, size):
        f = self.fonts.get(size)
        if f is None:
            f = load_font(size)
            self.fonts[size] = f
        return f

    # ---------------- الألوان ----------------
    @staticmethod
    def color_for(mode, value):
        if value < 0:
            return SPECIAL_TILE_COLORS.get(value, (116, 144, 178))
        if mode == "classic":
            col = CLASSIC_PALETTE.get(value)
            return col if col else (60, 58, 50)
        col = SPECIAL_PALETTE.get(value)
        if col:
            return col
        idx = max(0, int(math.log2(max(value, 2))) - 12)
        return SPECIAL_EXTRA[idx % len(SPECIAL_EXTRA)]

    # ---------------- الجسم ----------------
    def body(self, color, glow=0.0, radius=14):
        s = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        p = TILE_PAD
        if glow > 0:
            for i in range(p, 0, -2):
                a = int(glow * ((1 - i / p) ** 2) * 90)
                pygame.draw.rect(
                    s, (*color, a),
                    (p - i, p - i, TILE_SIZE + 2 * i, TILE_SIZE + 2 * i),
                    border_radius=radius + i,
                )
        dark = mix(color, (0, 0, 0), 0.28)
        pygame.draw.rect(
            s, dark, (p, p, TILE_SIZE, TILE_SIZE), border_radius=radius
        )
        face = vgrad(
            TILE_SIZE, TILE_SIZE - 5, mix(color, (255, 255, 255), 0.16), color
        )
        round_mask(face, radius)
        s.blit(face, (p, p))

        gloss = pygame.Surface(
            (TILE_SIZE - 12, (TILE_SIZE - 5) // 2 - 4), pygame.SRCALPHA
        )
        pygame.draw.rect(
            gloss, (255, 255, 255, 30), gloss.get_rect(), border_radius=10
        )
        s.blit(gloss, (p + 6, p + 4))
        return s

    # ---------------- مربعات الأرقام ----------------
    def number_tile(self, mode, value):
        key = (mode, value)
        s = self.cache.get(key)
        if s is not None:
            return s

        color = self.color_for(mode, value)
        glow = 0.0
        if mode == "special" and value >= 128:
            glow = min(1.0, 0.45 + 0.08 * math.log2(value / 128))
        elif mode == "classic" and value >= 128:
            glow = min(1.0, 0.25 + 0.1 * math.log2(value / 128))

        s = self.body(color, glow)

        digits = len(str(value))
        size = 46 if digits <= 2 else 40 if digits == 3 else 33 if digits == 4 else 27
        f = self.font(size)

        if mode == "classic" and value <= 4:
            txt_col = (119, 110, 101)
            shadow = None
        else:
            txt_col = (255, 255, 255)
            shadow = ((0, 0, 0), 60, 2) if mode == "special" else None

        cx = cy = TILE_PAD + TILE_SIZE // 2
        draw_text(s, str(value), f, txt_col, (cx, cy - 2), shadow=shadow)

        self.cache[key] = s
        return s

    # ---------------- المربعات الخاصة (متحركة) ----------------
    def special_tile(self, value, now):
        color = SPECIAL_TILE_COLORS.get(value, (116, 144, 178))
        pulse = 0.55 + 0.25 * math.sin(now * 4 + value)
        s = self.body(color, glow=pulse)
        p = TILE_PAD
        cx = p + TILE_SIZE // 2
        cy = p + int(TILE_SIZE * 0.42)
        label_col = (255, 255, 255)

        if value == -1:                      # Bomb
            pygame.draw.circle(s, (38, 20, 28), (cx - 3, cy + 5), 21)
            pygame.draw.circle(s, (92, 64, 78), (cx - 10, cy - 2), 5)
            pygame.draw.rect(s, (70, 52, 60), (cx - 3, cy - 21, 12, 8),
                             border_radius=3)
            pygame.draw.line(s, (252, 232, 180),
                             (cx + 5, cy - 20), (cx + 14, cy - 28), 3)
            sr = 4 + 2 * math.sin(now * 22)
            pygame.draw.circle(s, (251, 146, 60), (cx + 15, cy - 29), int(sr + 3))
            pygame.draw.circle(s, (253, 224, 71), (cx + 15, cy - 29), int(sr))

        elif value == -2:                    # Joker
            pts = []
            rot = now * 0.9
            for k in range(10):
                ang = rot + k * math.pi / 5 - math.pi / 2
                rad = 26 if k % 2 == 0 else 11
                pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
            pygame.draw.polygon(s, (253, 230, 138), pts)
            pygame.draw.polygon(s, (255, 255, 255), pts, 3)
            pygame.draw.circle(s, (168, 85, 247), (cx, cy), 5)

        elif value == -3:                    # Virus
            label_col = (84, 52, 4)
            dark = (92, 58, 6)
            r = 14 + int(2 * math.sin(now * 6))
            for k in range(8):
                ang = k * math.pi / 4 + now * 0.7
                x1 = cx + (r + 1) * math.cos(ang)
                y1 = cy + (r + 1) * math.sin(ang)
                x2 = cx + (r + 11) * math.cos(ang)
                y2 = cy + (r + 11) * math.sin(ang)
                pygame.draw.line(s, dark, (x1, y1), (x2, y2), 3)
                pygame.draw.circle(s, dark, (int(x2), int(y2)), 4)
            pygame.draw.circle(s, dark, (cx, cy), r)
            pygame.draw.circle(s, (253, 224, 71), (cx - 4, cy - 4), 3)
            pygame.draw.circle(s, (253, 224, 71), (cx + 5, cy + 3), 2)

        elif value == -4:                    # Black Hole
            for k in range(4):
                rad = 27 - k * 6
                col = mix((167, 139, 250), (30, 41, 59), k / 4.0)
                pygame.draw.circle(s, col, (cx, cy), rad, 3)
            pygame.draw.circle(s, (0, 0, 0), (cx, cy), 9)
            for k in range(3):
                ang = now * 2.2 + k * 2.094
                px = cx + 24 * math.cos(ang)
                py = cy + 24 * math.sin(ang)
                pygame.draw.circle(s, (233, 213, 255), (int(px), int(py)), 3)

        elif value == -5:                    # Mirror
            pts = [(cx, cy - 27), (cx + 22, cy), (cx, cy + 27), (cx - 22, cy)]
            pygame.draw.polygon(s, (186, 230, 253), pts)
            inner = [(cx, cy - 19), (cx + 15, cy), (cx, cy + 19), (cx - 15, cy)]
            pygame.draw.polygon(s, (125, 211, 252), inner)
            sweep = 8 * math.sin(now * 2.4)
            pygame.draw.line(
                s, (255, 255, 255),
                (cx + sweep - 5, cy + 9), (cx + sweep + 5, cy - 9), 4,
            )
            pygame.draw.polygon(s, (255, 255, 255), pts, 3)

        draw_text(
            s, SPECIAL_LABELS.get(value, ""), self.label_font, label_col,
            (cx, p + int(TILE_SIZE * 0.83)),
        )
        return s

    def get(self, mode, value, now=0.0):
        if value < 0:
            return self.special_tile(value, now)
        return self.number_tile(mode, value)

    def small(self, mode, value, size):
        key = (mode, value, size)
        s = self.small_cache.get(key)
        if s is None:
            base = self.get(mode, value, 0.0)
            crop = base.subsurface(
                (TILE_PAD, TILE_PAD, TILE_SIZE, TILE_SIZE)
            ).copy()
            s = pygame.transform.smoothscale(crop, (size, size))
            self.small_cache[key] = s
        return s


# ============================================================
# التطبيق (القائمة + اللعب + المؤثرات)
# ============================================================

class App:
    def __init__(self):
        pygame.init()

        try:
            self.screen = pygame.display.set_mode(
                (SCREEN_WIDTH, SCREEN_HEIGHT),
                pygame.SCALED | pygame.RESIZABLE,
            )
        except pygame.error:
            self.screen = pygame.display.set_mode(
                (SCREEN_WIDTH, SCREEN_HEIGHT)
            )

        pygame.display.set_caption("Helwan 2048")
        try:
            pygame.display.set_icon(pygame.image.load(ICON_PATH))
        except (pygame.error, OSError):
            pass

        self.clock = pygame.time.Clock()
        self.art = TileArt()
        self.sound = SoundBank()

        self.f_title = load_font(64)
        self.f_big = load_font(40)
        self.f_h1 = load_font(30)
        self.f_h2 = load_font(22)
        self.f_md = load_font(18)
        self.f_sm = load_font(14)
        self.f_xs = load_font(12)

        self.backgrounds = {}
        self.stars = [
            [random.uniform(0, SCREEN_WIDTH), random.uniform(0, SCREEN_HEIGHT),
             random.uniform(4, 16), random.choice((1, 1, 2)),
             random.uniform(0, 6.28)]
            for _ in range(70)
        ]

        self.scores = {m: load_score(m) for m in MODE_ORDER}
        self.scene = "menu"
        self.menu_index = 0
        self.lift = [0.0, 0.0]
        self.game = None
        self.mode = "special"

        self.show_about = False
        self.particles = []
        self.floats = []
        self.shake = 0.0
        self.disp_score = 0.0
        self.best_flash = 0.0
        self.overlay_at = 0.0
        self.press = None

        self.btn_rects = {
            "new": pygame.Rect(SIDE_X, 196, SIDE_W, 46),
            "undo": pygame.Rect(SIDE_X, 254, SIDE_W, 46),
            "menu": pygame.Rect(SIDE_X, 312, SIDE_W, 46),
            "about": pygame.Rect(SIDE_X, 370, SIDE_W, 46),
            "sound": pygame.Rect(SIDE_X + SIDE_W - 40, 26, 40, 40),
        }
        cx = BOARD_X + BOARD_SIZE // 2
        self.ov_left = pygame.Rect(cx - 205, 410, 195, 52)
        self.ov_right = pygame.Rect(cx + 10, 410, 195, 52)

        self.card_rects = [
            pygame.Rect(50, 128, 390, 420),
            pygame.Rect(480, 128, 390, 420),
        ]

    # ========================================================
    # بدء لعبة
    # ========================================================
    def start(self, mode):
        self.mode = mode
        self.game = Game2048(mode)
        self.scene = "play"
        self.show_about = False
        self.particles.clear()
        self.floats.clear()
        self.disp_score = 0.0
        self.overlay_at = 0.0
        self.sound.play("click")

    def new_game(self):
        self.game.reset()
        self.particles.clear()
        self.floats.clear()
        self.disp_score = 0.0
        self.overlay_at = 0.0
        self.sound.play("click")

    # ========================================================
    # الحركة والمؤثرات
    # ========================================================
    def do_move(self, direction, now):
        g = self.game
        if g.state != "play":
            return
        if g.anim:
            self.finish_anim(g.anim)
            g.anim = None

        res = g.move(direction)
        if not res:
            return

        res["t0"] = now
        res["fx"] = False
        g.anim = res
        self.sound.play("move")

        if g.state != "play":
            self.overlay_at = now + SLIDE_TIME + POP_TIME + 0.35

    def finish_anim(self, anim):
        if not anim["fx"]:
            self.trigger_fx(anim)
            anim["fx"] = True

    def trigger_fx(self, a):
        g = self.game
        theme = THEMES[self.mode]

        for r, c in a["bombs"]:
            x, y = cell_center(r, c)
            self.burst(x, y, (239, 68, 68), 34, 260, 5)
            self.burst(x, y, (253, 186, 60), 22, 180, 4)
            self.particles.append(dict(
                kind="ring", x=x, y=y, life=0.0, max=0.45,
                color=(253, 186, 60),
            ))
            self.shake = 9.0
        if a["bombs"]:
            self.sound.play("bomb")

        top = 0
        for r, c, v in a["merged"]:
            top = max(top, v)
            if v >= 64 or v < 0:
                x, y = cell_center(r, c)
                col = self.art.color_for(self.mode, v)
                n = 8 if v < 512 else 18
                self.burst(x, y, mix(col, (255, 255, 255), 0.35), n, 150, 3)
        if top >= 256:
            self.sound.play("big")
        elif top > 0:
            self.sound.play("merge")

        for r, c, v, kind in a["ghosts"]:
            x, y = cell_center(r, c)
            col = (167, 139, 250) if kind == "hole" else (250, 204, 21)
            self.burst(x, y, col, 12, 120, 3)
        if a["ghosts"]:
            self.sound.play("eat")

        if a["gain"] > 0:
            self.floats.append(dict(
                text="+%d" % a["gain"], x=SIDE_X + 68, y=148,
                t0=pygame.time.get_ticks() / 1000.0,
                color=theme["gold"] if self.mode == "special" else (119, 110, 101),
            ))

        if a["new_best"]:
            self.best_flash = 1.0

        if g.state == "over":
            self.sound.play("over")
        elif g.state == "won":
            self.sound.play("win")

    def burst(self, x, y, color, n, speed, size):
        for _ in range(n):
            ang = random.uniform(0, math.tau)
            sp = random.uniform(0.3, 1.0) * speed
            life = random.uniform(0.35, 0.8)
            self.particles.append(dict(
                kind="dot", x=x, y=y,
                vx=math.cos(ang) * sp, vy=math.sin(ang) * sp - 30,
                life=0.0, max=life, color=color,
                r=random.uniform(size * 0.6, size * 1.2),
            ))

    def update_fx(self, dt, now):
        g = self.game
        if g and g.anim and not g.anim["fx"]:
            if now - g.anim["t0"] >= SLIDE_TIME:
                self.trigger_fx(g.anim)
                g.anim["fx"] = True

        alive = []
        for p in self.particles:
            p["life"] += dt
            if p["life"] >= p["max"]:
                continue
            if p["kind"] == "dot":
                p["x"] += p["vx"] * dt
                p["y"] += p["vy"] * dt
                p["vy"] += 420 * dt
                p["vx"] *= 0.985
            alive.append(p)
        self.particles = alive

        self.floats = [f for f in self.floats if now - f["t0"] < 0.9]

        self.shake = max(0.0, self.shake - dt * 28)
        self.best_flash = max(0.0, self.best_flash - dt * 1.6)

        if g:
            diff = g.score - self.disp_score
            if abs(diff) < 1:
                self.disp_score = float(g.score)
            else:
                self.disp_score += diff * min(1.0, dt * 12)

        for i in range(2):
            target = 10.0 if (self.scene == "menu" and self.menu_index == i) else 0.0
            self.lift[i] += (target - self.lift[i]) * min(1.0, dt * 14)

    # ========================================================
    # الخلفية
    # ========================================================
    def background(self, mode):
        bg = self.backgrounds.get(mode)
        if bg is not None:
            return bg
        th = THEMES[mode]
        bg = vgrad(SCREEN_WIDTH, SCREEN_HEIGHT, th["bg_top"], th["bg_bot"])
        if mode == "special":
            for cx, cy, rad, col in (
                (120, 90, 340, (99, 102, 241)),
                (800, 560, 380, (168, 85, 247)),
                (760, 60, 220, (56, 178, 172)),
            ):
                glow = pygame.Surface((rad * 2, rad * 2), pygame.SRCALPHA)
                for rr in range(rad, 0, -8):
                    a = int(9 * (1 - rr / rad) ** 1.5) + 1
                    pygame.draw.circle(glow, (*col, a), (rad, rad), rr)
                bg.blit(glow, (cx - rad, cy - rad))
        self.backgrounds[mode] = bg
        return bg

    def draw_background(self, mode, now, dt):
        self.screen.blit(self.background(mode), (0, 0))
        if mode != "special":
            return
        for st in self.stars:
            st[0] -= st[2] * dt
            if st[0] < -3:
                st[0] = SCREEN_WIDTH + 3
                st[1] = random.uniform(0, SCREEN_HEIGHT)
            tw = 0.5 + 0.5 * math.sin(now * 1.5 + st[4])
            col = mix((60, 70, 110), (230, 235, 255), tw)
            pygame.draw.circle(
                self.screen, col, (int(st[0]), int(st[1])), st[3]
            )

    # ========================================================
    # رسم زر
    # ========================================================
    def draw_button(self, rect, label, hint=None, enabled=True):
        th = THEMES[self.mode if self.scene == "play" else "special"]
        mx, my = pygame.mouse.get_pos()
        hover = rect.collidepoint(mx, my) and enabled
        col = th["btn_hover"] if hover else th["btn"]
        if not enabled:
            col = mix(col, th["bg_bot"], 0.55)
        soft_shadow(self.screen, rect, radius=12, alpha=26, spread=8, dy=4)
        face = rect.move(0, -2 if hover else 0)
        dark = mix(col, (0, 0, 0), 0.25)
        pygame.draw.rect(self.screen, dark, rect.move(0, 2), border_radius=12)
        pygame.draw.rect(self.screen, col, face, border_radius=12)
        tc = th["btn_text"] if enabled else mix(th["btn_text"], col, 0.5)
        draw_text(self.screen, label, self.f_md, tc, face.center)
        if hint:
            draw_text(
                self.screen, hint, self.f_xs, mix(tc, col, 0.45),
                (face.right - 14, face.centery), anchor="midright",
            )

    # ========================================================
    # مشهد اللعب
    # ========================================================
    def draw_play(self, now, dt):
        g = self.game
        th = THEMES[self.mode]
        scr = self.screen

        self.draw_background(self.mode, now, dt)

        # ---------- العنوان ----------
        draw_text(
            scr, "2048", self.f_title, th["text"], (BOARD_X, 14),
            anchor="topleft",
            shadow=((0, 0, 0), 70, 3) if self.mode == "special" else None,
        )
        bw = self.f_sm.size(th["title"])[0] + 26
        badge = pygame.Rect(BOARD_X + 160, 40, bw, 28)
        panel(scr, badge, (*th["accent"], 255 if self.mode == "classic" else 70),
              radius=14, edge=(*th["accent"], 255), edge_w=2)
        draw_text(
            scr, th["title"], self.f_sm,
            (255, 255, 255) if self.mode == "classic" else th["text"],
            badge.center,
        )
        draw_text(
            scr, "Join the tiles, reach 2048!", self.f_sm, th["sub"],
            (BOARD_X + 2, 78), anchor="topleft",
        )

        # ---------- اللوحة ----------
        ox = oy = 0.0
        if self.shake > 0.05:
            ox = random.uniform(-1, 1) * self.shake
            oy = random.uniform(-1, 1) * self.shake
        self.draw_board(now, ox, oy)

        # ---------- الجسيمات ----------
        self.draw_particles(now)

        # ---------- اللوحة الجانبية ----------
        self.draw_sidebar(now)

        # ---------- طبقات التراكب ----------
        if g.state != "play" and now >= self.overlay_at:
            self.draw_end_overlay(now)

        if self.show_about:
            self.draw_about()

    def draw_board(self, now, ox, oy):
        g = self.game
        th = THEMES[self.mode]
        scr = self.screen
        art = self.art
        mode = self.mode

        rect = BOARD_RECT.move(int(ox), int(oy))
        soft_shadow(scr, rect, radius=20, alpha=th["shadow_alpha"] + 10,
                    spread=16, dy=10)
        pygame.draw.rect(scr, th["board"], rect, border_radius=20)
        pygame.draw.rect(scr, th["board_edge"], rect, 2, border_radius=20)

        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                x, y = cell_pos(r, c)
                pygame.draw.rect(
                    scr, th["empty"],
                    (x + int(ox), y + int(oy), TILE_SIZE, TILE_SIZE),
                    border_radius=14,
                )

        def blit_tile(value, cx, cy, scale=1.0, alpha=255):
            surf = art.get(mode, value, now)
            if abs(scale - 1.0) > 0.01:
                w = max(1, int(surf.get_width() * scale))
                surf = pygame.transform.smoothscale(surf, (w, w))
            if alpha < 255:
                surf = surf.copy()
                surf.set_alpha(max(0, alpha))
            rr = surf.get_rect(center=(int(cx + ox), int(cy + oy)))
            scr.blit(surf, rr)

        anim = g.anim
        phase = "idle"
        pe = 0.0
        p = 0.0
        if anim:
            el = now - anim["t0"]
            if el < SLIDE_TIME:
                phase = "slide"
                p = ease_out(el / SLIDE_TIME)
            else:
                pe = (el - SLIDE_TIME) / POP_TIME
                if pe >= 1.0:
                    g.anim = None
                    anim = None
                else:
                    phase = "pop"

        if phase == "slide":
            for (r0, c0), (r1, c1), value, fade in anim["tracks"]:
                x0, y0 = cell_center(r0, c0)
                x1, y1 = cell_center(r1, c1)
                al = int(255 * (1 - 0.7 * p)) if fade else 255
                blit_tile(value, lerp(x0, x1, p), lerp(y0, y1, p), 1.0, al)
            return

        merged = set()
        spawn = None
        if phase == "pop":
            merged = {(r, c) for r, c, _ in anim["merged"]}
            spawn = anim["spawn"]
            for r, c, v, kind in anim["ghosts"]:
                x, y = cell_center(r, c)
                blit_tile(v, x, y, 1.0 - 0.5 * pe, int(255 * (1 - pe)))

        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                v = g.grid[r][c]
                if v == 0:
                    continue
                x, y = cell_center(r, c)
                sc = 1.0
                al = 255
                if (r, c) in merged:
                    sc = 1.0 + 0.17 * math.sin(math.pi * pe)
                if spawn == (r, c):
                    sc = max(0.05, ease_out_back(pe))
                    al = int(min(1.0, pe * 3) * 255)
                blit_tile(v, x, y, sc, al)

    def draw_particles(self, now):
        scr = self.screen
        bg = THEMES[self.mode]["bg_bot"]
        for p in self.particles:
            k = p["life"] / p["max"]
            if p["kind"] == "dot":
                rad = max(1, int(p["r"] * (1 - k)))
                pygame.draw.circle(
                    scr, mix(p["color"], bg, k * 0.6),
                    (int(p["x"]), int(p["y"])), rad,
                )
            else:
                rad = int(14 + 150 * ease_out(k))
                w = max(1, int(6 * (1 - k)))
                pygame.draw.circle(
                    scr, mix(p["color"], bg, k),
                    (int(p["x"]), int(p["y"])), rad, w,
                )

        for f in self.floats:
            k = (now - f["t0"]) / 0.9
            img = self.f_h2.render(f["text"], True, f["color"])
            img.set_alpha(max(0, int(255 * (1 - k))))
            scr.blit(
                img,
                img.get_rect(center=(int(f["x"]), int(f["y"] - 34 * ease_out(k)))),
            )

    def draw_sidebar(self, now):
        g = self.game
        th = THEMES[self.mode]
        scr = self.screen

        # ---------- بطاقات النتيجة ----------
        cards = [
            ("SCORE", str(int(round(self.disp_score))),
             pygame.Rect(SIDE_X, 100, 136, 80)),
            ("BEST", str(g.high_score),
             pygame.Rect(SIDE_X + SIDE_W - 136, 100, 136, 80)),
        ]
        for i, (label, val, rect) in enumerate(cards):
            soft_shadow(scr, rect, radius=14, alpha=30, spread=10, dy=5)
            col = th["card"]
            edge = th["card_edge"]
            if i == 1 and self.best_flash > 0:
                col = (*mix(col[:3], th["gold"], self.best_flash * 0.5), col[3])
                edge = th["gold"]
            panel(scr, rect, col, radius=14, edge=edge, edge_w=2)
            draw_text(scr, label, self.f_sm, th["card_label"],
                      (rect.centerx, rect.y + 20))
            vcol = th["card_value"]
            if i == 1 and self.mode == "special":
                vcol = th["gold"]
            f = self.f_h1 if len(val) < 7 else self.f_h2
            draw_text(scr, val, f, vcol, (rect.centerx, rect.y + 52))

        # ---------- الأزرار ----------
        self.draw_button(self.btn_rects["new"], "New Game", "N")
        self.draw_button(self.btn_rects["undo"], "Undo", "U",
                         enabled=g.prev_grid is not None)
        self.draw_button(self.btn_rects["menu"], "Main Menu", "Esc")
        self.draw_button(self.btn_rects["about"], "About", "I")

        # زر الصوت
        sr = self.btn_rects["sound"]
        mx, my = pygame.mouse.get_pos()
        hov = sr.collidepoint(mx, my)
        pygame.draw.rect(
            scr, th["btn_hover"] if hov else th["btn"], sr, border_radius=12
        )
        ic = th["btn_text"]
        pygame.draw.polygon(scr, ic, [
            (sr.x + 11, sr.centery - 4), (sr.x + 17, sr.centery - 4),
            (sr.x + 24, sr.centery - 10), (sr.x + 24, sr.centery + 10),
            (sr.x + 17, sr.centery + 4), (sr.x + 11, sr.centery + 4),
        ])
        if self.sound.enabled and self.sound.ok:
            pygame.draw.arc(scr, ic, (sr.x + 20, sr.centery - 8, 14, 16),
                            -1.0, 1.0, 2)
        else:
            pygame.draw.line(scr, (239, 68, 68),
                             (sr.x + 27, sr.centery - 6),
                             (sr.x + 35, sr.centery + 6), 3)
            pygame.draw.line(scr, (239, 68, 68),
                             (sr.x + 35, sr.centery - 6),
                             (sr.x + 27, sr.centery + 6), 3)

        # ---------- اللوحة السفلية ----------
        info = pygame.Rect(SIDE_X, 436, SIDE_W, 184)
        panel(scr, info, th["card"], radius=16, edge=th["card_edge"])

        if self.mode == "special":
            draw_text(scr, "SPECIAL TILES", self.f_sm, th["card_label"],
                      (info.x + 16, info.y + 14), anchor="midleft")
            rows = [
                (-1, "Clears the whole line"),
                (-2, "Doubles the tile it meets"),
                (-3, "Eats a neighbor each move"),
                (-4, "Swallows what touches it"),
                (-5, "Copies a neighbor's value"),
            ]
            for i, (val, txt) in enumerate(rows):
                y = info.y + 42 + i * 28
                scr.blit(self.art.small("special", val, 24), (info.x + 16, y - 12))
                draw_text(scr, SPECIAL_LABELS[val], self.f_xs, th["text"],
                          (info.x + 50, y), anchor="midleft")
                draw_text(scr, txt, self.f_xs, th["sub"],
                          (info.x + 108, y), anchor="midleft")
        else:
            draw_text(scr, "HOW TO PLAY", self.f_sm, th["card_label"],
                      (info.x + 16, info.y + 14), anchor="midleft")
            lines = []
            for para in (
                "Use the arrow keys, WASD or swipe to slide all tiles.",
                "When two tiles with the same number touch, they merge!",
                "Reach the 2048 tile to win.",
            ):
                lines += wrap_text(para, self.f_sm, SIDE_W - 32) + [""]
            y = info.y + 40
            for ln in lines:
                if ln:
                    draw_text(scr, ln, self.f_sm, th["card_value"],
                              (info.x + 16, y), anchor="midleft")
                    y += 20
                else:
                    y += 6

    # ========================================================
    # التراكبات
    # ========================================================
    def draw_end_overlay(self, now):
        g = self.game
        th = THEMES[self.mode]
        scr = self.screen

        k = min(1.0, (now - self.overlay_at) / 0.3)
        dim = pygame.Surface(BOARD_RECT.size, pygame.SRCALPHA)
        col = (238, 228, 218) if self.mode == "classic" else (10, 14, 26)
        pygame.draw.rect(
            dim, (*col, int(205 * k)), dim.get_rect(), border_radius=20
        )
        scr.blit(dim, BOARD_RECT.topleft)

        cx = BOARD_RECT.centerx
        won = g.state == "won"
        head = "YOU WIN!" if won else "GAME OVER"
        if won:
            hc = th["gold"] if self.mode == "special" else (237, 194, 46)
        else:
            hc = (239, 68, 68) if self.mode == "special" else (119, 110, 101)
        yoff = int((1 - ease_out(k)) * 30)
        draw_text(scr, head, self.f_big, hc, (cx, 270 + yoff),
                  shadow=((0, 0, 0), 60, 3) if self.mode == "special" else None)
        draw_text(scr, "Score  %d" % g.score, self.f_h2,
                  th["text"], (cx, 330 + yoff))
        if g.score >= g.high_score and g.score > 0:
            draw_text(scr, "New best!", self.f_md,
                      th["gold"] if self.mode == "special" else (237, 150, 40),
                      (cx, 362 + yoff))

        if won:
            self.draw_button(self.ov_left, "Keep Going", "Enter")
            self.draw_button(self.ov_right, "New Game", "N")
        else:
            self.draw_button(self.ov_left, "Try Again", "Enter")
            self.draw_button(self.ov_right, "Main Menu", "Esc")

    def draw_about(self):
        scr = self.screen
        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 150))
        scr.blit(dim, (0, 0))

        rect = pygame.Rect(150, 120, 620, 400)
        soft_shadow(scr, rect, radius=22, alpha=70, spread=20, dy=10)
        panel(scr, rect, (26, 32, 52, 255), radius=22, edge=(99, 102, 241))

        draw_text(scr, "Helwan 2048", self.f_big, (255, 255, 255),
                  (rect.centerx, rect.y + 52))
        draw_text(scr, "Special Edition  +  Classic", self.f_md,
                  (56, 178, 172), (rect.centerx, rect.y + 92))
        draw_text(scr, "Developed by Saeed Badreldin", self.f_md,
                  (160, 174, 192), (rect.centerx, rect.y + 124))

        rows = [
            ("Arrows / WASD / Swipe", "Move the tiles"),
            ("N", "New game"),
            ("U  or  Backspace", "Undo last move"),
            ("M", "Sound on / off"),
            ("Esc", "Back to the main menu"),
            ("F11", "Fullscreen"),
        ]
        y = rect.y + 170
        for key, txt in rows:
            draw_text(scr, key, self.f_sm, (250, 204, 21),
                      (rect.x + 70, y), anchor="midleft")
            draw_text(scr, txt, self.f_sm, (226, 232, 240),
                      (rect.x + 320, y), anchor="midleft")
            y += 29

        draw_text(scr, "Made exclusively for Helwan Linux", self.f_sm,
                  (160, 174, 192), (rect.centerx, rect.bottom - 62))
        draw_text(scr, "Click anywhere to close", self.f_sm, (250, 204, 21),
                  (rect.centerx, rect.bottom - 30))

    # ========================================================
    # القائمة الرئيسية
    # ========================================================
    def draw_menu(self, now, dt):
        scr = self.screen
        th = THEMES["special"]
        self.draw_background("special", now, dt)

        draw_text(scr, "HELWAN 2048", self.f_title, (255, 255, 255),
                  (SCREEN_WIDTH // 2, 52), shadow=((0, 0, 0), 80, 4))
        draw_text(scr, "Choose how you want to play", self.f_md, th["sub"],
                  (SCREEN_WIDTH // 2, 98))

        previews = {
            "special": [[2, 4, 8, -1], [0, 16, -2, 32],
                        [64, 0, -4, 128], [-3, 256, -5, 2]],
            "classic": [[2, 4, 8, 16], [0, 32, 64, 0],
                        [128, 256, 512, 0], [2, 0, 1024, 2048]],
        }
        info = {
            "special": ("SPECIAL EDITION",
                        "Bomb, Joker, Virus, Black Hole and Mirror tiles "
                        "twist the rules. Risk it all!"),
            "classic": ("CLASSIC",
                        "The timeless 2048. Pure numbers, pure strategy. "
                        "Merge your way to 2048."),
        }
        keys = ["1", "2"]

        for i, mode in enumerate(MODE_ORDER):
            base = self.card_rects[i]
            rect = base.move(0, -int(self.lift[i]))
            sel = (self.menu_index == i)
            mth = THEMES[mode]

            soft_shadow(scr, rect, radius=24, alpha=60 if sel else 40,
                        spread=18, dy=12)

            if mode == "special":
                body = vgrad(rect.w, rect.h, (36, 42, 82), (22, 26, 52))
            else:
                body = vgrad(rect.w, rect.h, (251, 246, 234), (232, 222, 203))
            round_mask(body, 24)
            scr.blit(body, rect.topleft)

            edge = mth["accent"] if sel else (
                (70, 84, 124) if mode == "special" else (205, 193, 180)
            )
            if sel:
                glow = pygame.Surface((rect.w + 24, rect.h + 24), pygame.SRCALPHA)
                for g_i in range(5):
                    pygame.draw.rect(
                        glow, (*mth["accent"], 22 - g_i * 4),
                        glow.get_rect().inflate(-g_i * 5, -g_i * 5),
                        3, border_radius=30,
                    )
                scr.blit(glow, (rect.x - 12, rect.y - 12))
            pygame.draw.rect(scr, edge, rect, 3 if sel else 2, border_radius=24)

            # لوحة المعاينة
            tile = 58
            gap = 8
            size = 4 * tile + 5 * gap
            px = rect.x + (rect.w - size) // 2
            py = rect.y + 20
            prect = pygame.Rect(px, py, size, size)
            pygame.draw.rect(scr, mth["board"], prect, border_radius=14)
            for r in range(4):
                for c in range(4):
                    tx = px + gap + c * (tile + gap)
                    ty = py + gap + r * (tile + gap)
                    v = previews[mode][r][c]
                    if v == 0:
                        pygame.draw.rect(scr, mth["empty"],
                                         (tx, ty, tile, tile), border_radius=9)
                    else:
                        scr.blit(self.art.small(mode, v, tile), (tx, ty))

            name, desc = info[mode]
            tcol = (255, 255, 255) if mode == "special" else (119, 110, 101)
            scol = (160, 174, 192) if mode == "special" else (143, 130, 118)
            draw_text(scr, name, self.f_h1, tcol,
                      (rect.centerx, rect.y + 318))
            for j, ln in enumerate(wrap_text(desc, self.f_sm, rect.w - 56)):
                draw_text(scr, ln, self.f_sm, scol,
                          (rect.centerx, rect.y + 350 + j * 19))

            best = self.scores.get(mode, 0)
            draw_text(scr, "BEST  %d" % best, self.f_sm,
                      (250, 204, 21) if mode == "special" else (237, 150, 40),
                      (rect.x + 24, rect.bottom - 24), anchor="midleft")
            draw_text(scr, "Press " + keys[i], self.f_sm,
                      mth["accent"] if mode == "special" else (143, 122, 102),
                      (rect.right - 24, rect.bottom - 24), anchor="midright")

        draw_text(
            scr, "Left / Right to choose   -   Enter or click to play   -   F11 fullscreen",
            self.f_sm, th["sub"], (SCREEN_WIDTH // 2, 584),
        )
        draw_text(scr, "Developed by Saeed Badreldin   -   Made for Helwan Linux",
                  self.f_xs, mix(th["sub"], th["bg_bot"], 0.35),
                  (SCREEN_WIDTH // 2, 614))

    # ========================================================
    # الأحداث
    # ========================================================
    def swipe_dir(self, dx, dy):
        if max(abs(dx), abs(dy)) < 32:
            return None
        if abs(dx) > abs(dy):
            return "right" if dx > 0 else "left"
        return "down" if dy > 0 else "up"

    def handle_menu_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_a):
                self.menu_index = 0
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.menu_index = 1
            elif event.key in (pygame.K_1, pygame.K_KP1):
                self.start("special")
            elif event.key in (pygame.K_2, pygame.K_KP2):
                self.start("classic")
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER,
                               pygame.K_SPACE):
                self.start(MODE_ORDER[self.menu_index])
            elif event.key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
            elif event.key == pygame.K_ESCAPE:
                return False
        elif event.type == pygame.MOUSEMOTION:
            for i, rect in enumerate(self.card_rects):
                if rect.collidepoint(event.pos):
                    self.menu_index = i
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.card_rects):
                if rect.collidepoint(event.pos):
                    self.menu_index = i
                    self.start(MODE_ORDER[i])
        return True

    def back_to_menu(self):
        self.scores = {m: load_score(m) for m in MODE_ORDER}
        self.scene = "menu"
        self.menu_index = MODE_ORDER.index(self.mode)
        self.show_about = False
        self.sound.play("click")

    def handle_play_event(self, event, now):
        g = self.game

        if event.type == pygame.KEYDOWN:
            key = event.key

            if self.show_about:
                self.show_about = False
                return

            if key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
            elif key == pygame.K_ESCAPE:
                self.back_to_menu()
            elif key in (pygame.K_n, pygame.K_r):
                self.new_game()
            elif key in (pygame.K_u, pygame.K_BACKSPACE) or (
                key == pygame.K_z and event.mod & pygame.KMOD_CTRL
            ):
                if g.undo():
                    self.sound.play("click")
            elif key in (pygame.K_i, pygame.K_F1):
                self.show_about = True
            elif key == pygame.K_m:
                self.sound.enabled = not self.sound.enabled
            elif g.state != "play":
                if key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    self.overlay_action("left")
            else:
                d = {
                    pygame.K_LEFT: "left", pygame.K_a: "left",
                    pygame.K_RIGHT: "right", pygame.K_d: "right",
                    pygame.K_UP: "up", pygame.K_w: "up",
                    pygame.K_DOWN: "down", pygame.K_s: "down",
                }.get(key)
                if d:
                    self.do_move(d, now)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            if self.show_about:
                self.show_about = False
                return

            overlay_on = g.state != "play" and now >= self.overlay_at
            if overlay_on:
                if self.ov_left.collidepoint(pos):
                    self.overlay_action("left")
                elif self.ov_right.collidepoint(pos):
                    self.overlay_action("right")
                return

            b = self.btn_rects
            if b["new"].collidepoint(pos):
                self.new_game()
            elif b["undo"].collidepoint(pos):
                if g.undo():
                    self.sound.play("click")
            elif b["menu"].collidepoint(pos):
                self.back_to_menu()
            elif b["about"].collidepoint(pos):
                self.show_about = True
            elif b["sound"].collidepoint(pos):
                self.sound.enabled = not self.sound.enabled
            elif BOARD_RECT.collidepoint(pos):
                self.press = pos

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.press is not None:
                dx = event.pos[0] - self.press[0]
                dy = event.pos[1] - self.press[1]
                self.press = None
                d = self.swipe_dir(dx, dy)
                if d and not self.show_about:
                    self.do_move(d, now)

    def overlay_action(self, which):
        g = self.game
        if g.state == "won":
            if which == "left":
                g.keep_going = True
                g.state = "play"
                self.sound.play("click")
            else:
                self.new_game()
        else:
            if which == "left":
                self.new_game()
            else:
                self.back_to_menu()

    # ========================================================
    # الحلقة الرئيسية
    # ========================================================
    def run(self):
        running = True
        while running:
            dt = min(0.05, self.clock.tick(60) / 1000.0)
            now = pygame.time.get_ticks() / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif self.scene == "menu":
                    if not self.handle_menu_event(event):
                        running = False
                else:
                    self.handle_play_event(event, now)

            self.update_fx(dt, now)

            if self.scene == "menu":
                self.draw_menu(now, dt)
            else:
                self.draw_play(now, dt)

            pygame.display.flip()

        pygame.quit()


def main():
    App().run()


if __name__ == "__main__":
    main()
    sys.exit(0)
