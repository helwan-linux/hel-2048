#!/usr/bin/env python3
import os
import random
import sys

import pygame
import helwan_tiles as ht

# ============================================================
# Helwan 2048 - Special Edition
# Copyright (c) 2026 Saeed Badreldin. All rights reserved.
# ============================================================

# إعدادات الشاشة (تم توسيع الشاشة قليلاً لإعطاء مرونة كاملة للوحة الجانبية)
# SCREEN_WIDTH = 780
# SCREEN_HEIGHT = 550
# GRID_SIZE = 4
# TILE_SIZE = 115
# TILE_MARGIN = 12
# FONT_SIZE = 30

SCREEN_WIDTH = 840
SCREEN_HEIGHT = 600
GRID_SIZE = 4
TILE_SIZE = 125
TILE_MARGIN = 14
FONT_SIZE = 34

# مسار ملفات اللعبة القابلة للتغيير
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ICON_PATH = os.path.join(BASE_DIR, "icon.png")

# ملف حفظ أعلى نتيجة:
# يتم وضعه في مجلد المستخدم بدل مجلد البرنامج المثبت.
DATA_DIR = os.path.join(
    os.path.expanduser("~"),
    ".local",
    "share",
    "helwan-2048"
)
SCORE_PATH = os.path.join(DATA_DIR, "score.txt")


# ============================================================
# الألوان
# ============================================================

BACKGROUND_COLOR = (45, 55, 72)
PANEL_COLOR = (26, 32, 44)
TEXT_COLOR = (255, 255, 255)
BUTTON_COLOR = (74, 85, 104)

TILE_COLORS = {
    0: (74, 85, 104),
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

    # الخلايا الخاصة
    -1: (239, 68, 68),     # Bomb
    -2: (168, 85, 247),    # Joker
    -3: (234, 179, 8),     # Virus
    
	# الخلايا الخاصة والجديدة (تأتي من ملف helwan_tiles)
    -4: (15, 23, 42),      # Black Hole (ثقب أسود)
    -5: (14, 165, 233),    # Mirror (مرآة)
	}

# ============================================================
# تهيئة Pygame
# ============================================================

pygame.init()

screen = pygame.display.set_mode(
    (SCREEN_WIDTH, SCREEN_HEIGHT)
)

pygame.display.set_caption(
    "Helwan 2048 - Special Edition"
)

# تحميل الأيقونة من مسار ثابت بالنسبة للبرنامج
try:
    icon = pygame.image.load(ICON_PATH)
    pygame.display.set_icon(icon)
except (pygame.error, OSError):
    pass

font = pygame.font.Font(None, FONT_SIZE)
large_font = pygame.font.Font(None, 46)


class Game2048:
    """منطق لعبة Helwan 2048 Special Edition."""

    def __init__(self):
        self.grid = [
            [0] * GRID_SIZE
            for _ in range(GRID_SIZE)
        ]

        self.score = 0
        self.high_score = self.load_high_score()

        self.show_about = False

        # حالة الحركة السابقة للـ Undo
        self.prev_grid = None
        self.prev_score = 0

        # Animation للخلايا المدمجة
        self.animating_tiles = {}

        # أزرار الواجهة (تم إزاحتها لليمين لتتوافق مع اللوحة الجانبية الجديدة)
        self.restart_btn = pygame.Rect(
            590, 170, 155, 42
        )

        self.undo_btn = pygame.Rect(
            590, 224, 155, 42
        )

        self.about_btn = pygame.Rect(
            590, 278, 155, 42
        )

        self.add_new_tile()
        self.add_new_tile()

    # ========================================================
    # High Score
    # ========================================================

    def load_high_score(self):
        """تحميل أعلى نتيجة محفوظة."""

        try:
            if os.path.isfile(SCORE_PATH):
                with open(
                    SCORE_PATH,
                    "r",
                    encoding="utf-8"
                ) as file:
                    value = file.read().strip()

                return int(value)

        except (OSError, ValueError):
            pass

        return 0

    def save_high_score(self):
        """حفظ أعلى نتيجة."""

        try:
            os.makedirs(
                DATA_DIR,
                exist_ok=True
            )

            with open(
                SCORE_PATH,
                "w",
                encoding="utf-8"
            ) as file:
                file.write(str(self.high_score))

        except OSError:
            pass

    def update_high_score(self):
        """تحديث أعلى نتيجة إذا كانت النتيجة الحالية أكبر."""

        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()

    # ========================================================
    # Undo
    # ========================================================

    def save_state(self):
        """حفظ الحالة الحالية قبل تنفيذ حركة فعلية."""

        self.prev_grid = [
            row[:]
            for row in self.grid
        ]

        self.prev_score = self.score

    def undo(self):
        """التراجع عن آخر حركة."""

        if self.prev_grid is None:
            return False

        self.grid = [
            row[:]
            for row in self.prev_grid
        ]

        self.score = self.prev_score

        self.prev_grid = None
        self.prev_score = 0

        self.animating_tiles.clear()

        return True

    # ========================================================
    # إنشاء خلايا جديدة
    # ========================================================

    def add_new_tile(self):
        """إضافة خلية جديدة إلى مكان فارغ."""

        empty_cells = [
            (r, c)
            for r in range(GRID_SIZE)
            for c in range(GRID_SIZE)
            if self.grid[r][c] == 0
        ]

        if not empty_cells:
            return False

        r, c = random.choice(empty_cells)

        rand_val = random.random()

        # 4% Bomb
        if rand_val < 0.04:
            self.grid[r][c] = -1

        # 4% Joker
        elif rand_val < 0.08:
            self.grid[r][c] = -2

        # 4% Virus
        elif rand_val < 0.12:
            self.grid[r][c] = -3

        # 3% Black Hole
        elif rand_val < 0.15:
            self.grid[r][c] = -4

        # 3% Mirror
        elif rand_val < 0.18:
            self.grid[r][c] = -5

        # الأرقام العادية
        else:
            self.grid[r][c] = (
                4 if random.random() > 0.9 else 2
            )

        return True

    # ========================================================
    # Virus
    # ========================================================

    def process_virus_tick(self):
        """
        الفيروس يدمر خلية عادية مجاورة
        عند تنفيذ حركة ناجحة.
        """

        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):

                if self.grid[r][c] != -3:
                    continue

                neighbors = [
                    (r - 1, c),
                    (r + 1, c),
                    (r, c - 1),
                    (r, c + 1),
                ]

                for nr, nc in neighbors:

                    if not (
                        0 <= nr < GRID_SIZE
                        and 0 <= nc < GRID_SIZE
                    ):
                        continue

                    if self.grid[nr][nc] > 0:
                        self.grid[nr][nc] = 0
                        break

    # ========================================================
    # الحركات
    # ========================================================

    def move_left(self):
        return self._move_rows(direction="left")

    def move_right(self):
        return self._move_rows(direction="right")

    def move_up(self):
        return self._move_columns(direction="up")

    def move_down(self):
        return self._move_columns(direction="down")

    def _move_rows(self, direction):
        """تنفيذ حركة أفقية."""

        original_grid = [
            row[:]
            for row in self.grid
        ]

        original_score = self.score

        moved = False

        for r, row in enumerate(self.grid):

            source = row[:]

            if direction == "right":
                source.reverse()

            compressed, score_increase, merged_indices = (
                self.compress(source)
            )

            if direction == "right":
                compressed.reverse()

            if row != compressed:
                moved = True

            row[:] = compressed
            self.score += score_increase

            for index in merged_indices:

                if direction == "right":
                    c = GRID_SIZE - 1 - index
                else:
                    c = index

                self.animating_tiles[(r, c)] = 1.25

        if moved:
            self.process_virus_tick()
            ht.process_black_hole_effect(
                self.grid,
                GRID_SIZE
            )
            self.update_high_score()
        else:
            # لا توجد حركة:
            # لا نحتفظ بحالة Undo وهمية.
            self.grid = original_grid
            self.score = original_score

        if not moved:
            self.animating_tiles.clear()

        return moved

    def _move_columns(self, direction):
        """تنفيذ حركة رأسية."""

        original_grid = [
            row[:]
            for row in self.grid
        ]

        original_score = self.score

        moved = False

        for c in range(GRID_SIZE):

            column = [
                self.grid[r][c]
                for r in range(GRID_SIZE)
            ]

            if direction == "down":
                column.reverse()

            compressed, score_increase, merged_indices = (
                self.compress(column)
            )

            if direction == "down":
                compressed.reverse()

            current_column = [
                self.grid[r][c]
                for r in range(GRID_SIZE)
            ]

            if current_column != compressed:
                moved = True

            for r in range(GRID_SIZE):
                self.grid[r][c] = compressed[r]

            self.score += score_increase

            for index in merged_indices:

                if direction == "down":
                    r = GRID_SIZE - 1 - index
                else:
                    r = index

                self.animating_tiles[(r, c)] = 1.25

        if moved:
            self.process_virus_tick()
            ht.process_black_hole_effect(
                self.grid,
                GRID_SIZE
            )
            self.update_high_score()
        else:
            self.grid = original_grid
            self.score = original_score
            self.animating_tiles.clear()

        return moved

    # ========================================================
    # ضغط ودمج الخلايا
    # ========================================================

    def compress(self, row):
        """
        إزالة الفراغات وتنفيذ عمليات الدمج
        مع الحفاظ على الخلايا الخاصة.
        """

        new_row = [
            value
            for value in row
            if value != 0
        ]

        score_increase = 0
        merged_indices = []

        i = 0

        while i < len(new_row) - 1:

            val1 = new_row[i]
            val2 = new_row[i + 1]

            # ------------------------------------------------
            # Bomb
            # ------------------------------------------------

            if val1 == -1 or val2 == -1:

                score_increase += 100
                merged_indices.append(i)

                # القنبلة تمسح محتويات الصف/العمود
                new_row = [0] * len(new_row)

                break

            # ------------------------------------------------
            # Black Hole (-4)
            # ------------------------------------------------

            elif val1 == -4 and val2 != 0:
                score_increase += 150
                merged_indices.append(i)
                new_row.pop(i + 1)

            elif val2 == -4 and val1 != 0:
                score_increase += 150
                merged_indices.append(i)
                new_row.pop(i)

            # ------------------------------------------------
            # Mirror (-5)
            # ------------------------------------------------

            elif val1 == -5 and val2 > 0:
                new_row[i] = val2
                score_increase += val2
                merged_indices.append(i)

            elif val2 == -5 and val1 > 0:
                new_row[i + 1] = val1
                score_increase += val1
                merged_indices.append(i + 1)

            # ------------------------------------------------
            # Joker + رقم
            # ------------------------------------------------

            elif val1 == -2 and val2 > 0:

                new_row[i] = val2 * 2

                score_increase += val2 * 2
                merged_indices.append(i)

                new_row.pop(i + 1)

            elif val2 == -2 and val1 > 0:

                new_row[i] = val1 * 2

                score_increase += val1 * 2
                merged_indices.append(i)

                new_row.pop(i + 1)

            # ------------------------------------------------
            # الدمج العادي
            # ------------------------------------------------

            elif (
                val1 == val2
                and val1 > 0
            ):

                new_row[i] *= 2

                score_increase += new_row[i]
                merged_indices.append(i)

                new_row.pop(i + 1)

            i += 1

        final_row = [
            value
            for value in new_row
            if value != 0
        ]

        final_row += [
            0
        ] * (
            GRID_SIZE - len(final_row)
        )

        return (
            final_row,
            score_increase,
            merged_indices
        )

    # ========================================================
    # Game Over
    # ========================================================

    def check_game_over(self):
        """فحص انتهاء اللعبة."""

        # يوجد مكان فارغ
        if any(
            0 in row
            for row in self.grid
        ):
            return None

        # إمكانية الحركة أفقيًا
        for r in range(GRID_SIZE):

            for c in range(GRID_SIZE - 1):

                current = self.grid[r][c]
                next_value = self.grid[r][c + 1]

                if (
                    current == next_value
                    or current < 0
                    or next_value < 0
                ):
                    return None

        # إمكانية الحركة رأسيًا
        for c in range(GRID_SIZE):

            for r in range(GRID_SIZE - 1):

                current = self.grid[r][c]
                next_value = self.grid[r + 1][c]

                if (
                    current == next_value
                    or current < 0
                    or next_value < 0
                ):
                    return None

        return "LOSE"

    # ========================================================
    # الرسم
    # ========================================================

    def draw(self):
        screen.fill(BACKGROUND_COLOR)

        # ----------------------------------------------------
        # تحديث Animation
        # ----------------------------------------------------

        for key in list(self.animating_tiles):

            self.animating_tiles[key] -= 0.03

            if self.animating_tiles[key] <= 1.0:
                del self.animating_tiles[key]

        # ----------------------------------------------------
        # رسم اللوحة (شبكة المربعات)
        # ----------------------------------------------------

        for r in range(GRID_SIZE):

            for c in range(GRID_SIZE):

                value = self.grid[r][c]

                color = TILE_COLORS.get(
                    value,
                    (116, 144, 178)
                )

                base_x = (
                    c * (TILE_SIZE + TILE_MARGIN)
                    + TILE_MARGIN
                )

                base_y = (
                    r * (TILE_SIZE + TILE_MARGIN)
                    + TILE_MARGIN
                )

                scale = self.animating_tiles.get(
                    (r, c),
                    1.0
                )

                current_size = int(
                    TILE_SIZE * scale
                )

                offset = (
                    current_size - TILE_SIZE
                ) // 2

                rect = pygame.Rect(
                    base_x - offset,
                    base_y - offset,
                    current_size,
                    current_size
                )

                pygame.draw.rect(
                    screen,
                    color,
                    rect,
                    border_radius=8
                )

                if value != 0:

                    if value == -1:
                        txt_str = "BOMB"

                    elif value == -2:
                        txt_str = "JOKER"

                    elif value == -3:
                        txt_str = "VIRUS"

                    elif value == -4:
                        txt_str = "HOLE"

                    elif value == -5:
                        txt_str = "MIRROR"

                    else:
                        txt_str = str(value)

                    text = font.render(
                        txt_str,
                        True,
                        TEXT_COLOR
                    )

                    text_rect = text.get_rect(
                        center=rect.center
                    )

                    screen.blit(
                        text,
                        text_rect
                    )

        # ----------------------------------------------------
        # اللوحة الجانبية (شريط الاسكور والأزرار)
        # ----------------------------------------------------

        sidebar_rect = pygame.Rect(
            560,
            0,
            220,
            SCREEN_HEIGHT
        )

        pygame.draw.rect(
            screen,
            PANEL_COLOR,
            sidebar_rect
        )

        score_label = font.render(
            "SCORE",
            True,
            (160, 174, 192)
        )

        score_val = large_font.render(
            str(self.score),
            True,
            TEXT_COLOR
        )

        hi_label = font.render(
            "BEST",
            True,
            (160, 174, 192)
        )

        hi_val = large_font.render(
            str(self.high_score),
            True,
            (250, 204, 21)
        )

        screen.blit(
            score_label,
            (580, 20)
        )

        screen.blit(
            score_val,
            (580, 48)
        )

        screen.blit(
            hi_label,
            (580, 95)
        )

        screen.blit(
            hi_val,
            (580, 123)
        )

        # ----------------------------------------------------
        # الأزرار
        # ----------------------------------------------------

        btn_y = 170
        btn_w = 155
        btn_h = 42

        self.restart_btn = pygame.Rect(
            590,
            btn_y,
            btn_w,
            btn_h
        )

        self.undo_btn = pygame.Rect(
            590,
            btn_y + 54,
            btn_w,
            btn_h
        )

        self.about_btn = pygame.Rect(
            590,
            btn_y + 108,
            btn_w,
            btn_h
        )

        pygame.draw.rect(
            screen,
            BUTTON_COLOR,
            self.restart_btn,
            border_radius=6
        )

        pygame.draw.rect(
            screen,
            BUTTON_COLOR,
            self.undo_btn,
            border_radius=6
        )

        pygame.draw.rect(
            screen,
            BUTTON_COLOR,
            self.about_btn,
            border_radius=6
        )

        screen.blit(
            font.render(
                "Restart",
                True,
                TEXT_COLOR
            ),
            (
                self.restart_btn.x + 32,
                self.restart_btn.y + 8
            )
        )

        screen.blit(
            font.render(
                "Undo",
                True,
                TEXT_COLOR
            ),
            (
                self.undo_btn.x + 50,
                self.undo_btn.y + 8
            )
        )

        screen.blit(
            font.render(
                "About",
                True,
                TEXT_COLOR
            ),
            (
                self.about_btn.x + 46,
                self.about_btn.y + 8
            )
        )

        # ----------------------------------------------------
        # About Dialog
        # ----------------------------------------------------

        if self.show_about:

            modal_rect = pygame.Rect(
                135,
                100,
                510,
                320
            )

            pygame.draw.rect(
                screen,
                PANEL_COLOR,
                modal_rect,
                border_radius=12
            )

            pygame.draw.rect(
                screen,
                (99, 102, 241),
                modal_rect,
                3,
                border_radius=12
            )

            title = large_font.render(
                "Helwan 2048 Special",
                True,
                TEXT_COLOR
            )

            dev_by = font.render(
                "Developed by: Saeed Badreldin",
                True,
                (56, 178, 172)
            )

            desc = font.render(
                "Features: Bomb, Joker, Virus, Hole & Mirror",
                True,
                (160, 174, 192)
            )

            close_hint = font.render(
                "Click anywhere to close",
                True,
                (250, 204, 21)
            )

            screen.blit(
                title,
                (155, 140)
            )

            screen.blit(
                dev_by,
                (155, 200)
            )

            screen.blit(
                desc,
                (155, 250)
            )

            screen.blit(
                close_hint,
                (185, 330)
            )

    # ========================================================
    # إعادة تشغيل اللعبة
    # ========================================================

    def reset(self):
        """إعادة اللعبة إلى الحالة الابتدائية."""

        self.grid = [
            [0] * GRID_SIZE
            for _ in range(GRID_SIZE)
        ]

        self.score = 0

        self.prev_grid = None
        self.prev_score = 0

        self.show_about = False

        self.animating_tiles.clear()

        self.add_new_tile()
        self.add_new_tile()


# ============================================================
# Main
# ============================================================

def main():

    game = Game2048()

    clock = pygame.time.Clock()

    while True:

        for event in pygame.event.get():

            # ------------------------------------------------
            # إغلاق اللعبة
            # ------------------------------------------------

            if event.type == pygame.QUIT:

                pygame.quit()
                sys.exit()

            # ------------------------------------------------
            # Mouse
            # ------------------------------------------------

            elif event.type == pygame.MOUSEBUTTONDOWN:

                x, y = event.pos

                if game.show_about:

                    game.show_about = False

                elif game.restart_btn.collidepoint(x, y):

                    game.reset()

                elif game.undo_btn.collidepoint(x, y):

                    game.undo()

                elif game.about_btn.collidepoint(x, y):

                    game.show_about = True

            # ------------------------------------------------
            # Keyboard
            # ------------------------------------------------

            elif (
                event.type == pygame.KEYDOWN
                and not game.show_about
            ):

                moved = False

                # قبل الحركة نحفظ الحالة فقط
                # لأن Undo يجب أن يرجع إلى ما قبل الحركة.
                old_grid = [
                    row[:]
                    for row in game.grid
                ]

                old_score = game.score

                if event.key == pygame.K_LEFT:
                    moved = game.move_left()

                elif event.key == pygame.K_RIGHT:
                    moved = game.move_right()

                elif event.key == pygame.K_UP:
                    moved = game.move_up()

                elif event.key == pygame.K_DOWN:
                    moved = game.move_down()

                if moved:

                    # حفظ الحالة السابقة للحركة الناجحة
                    game.prev_grid = old_grid
                    game.prev_score = old_score

                    (
                        # إضافة خلية جديدة
                        game.add_new_tile()
                    )

                    # فحص نهاية اللعبة
                    if game.check_game_over() == "LOSE":

                        pygame.time.wait(1000)

                        game.reset()

        # ----------------------------------------------------
        # الرسم
        # ----------------------------------------------------

        game.draw()

        pygame.display.flip()

        clock.tick(30)


if __name__ == "__main__":
    main()
