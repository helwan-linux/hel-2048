import pygame
import sys
import random
import os

# إعدادات الشاشة
SCREEN_WIDTH = 550
SCREEN_HEIGHT = 400
GRID_SIZE = 4
TILE_SIZE = 80
TILE_MARGIN = 10
FONT_SIZE = 28

# الألوان
BACKGROUND_COLOR = (45, 55, 72)
PANEL_COLOR = (26, 32, 44)
TEXT_COLOR = (255, 255, 255)
BUTTON_COLOR = (74, 85, 104)
BUTTON_HOVER_COLOR = (90, 103, 126)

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
}

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Helwan 2048 - Pro Edition")

try:
    icon = pygame.image.load("icon.png")
    pygame.display.set_icon(icon)
except:
    pass

font = pygame.font.Font(None, FONT_SIZE)
large_font = pygame.font.Font(None, 36)

class Game2048:
    def __init__(self):
        self.grid = [[0] * GRID_SIZE for _ in range(GRID_SIZE)]
        self.score = 0
        self.high_score = self.load_high_score()
        self.show_about = False
        
        # متغيرات التراجع (Undo)
        self.prev_grid = None
        self.prev_score = 0
        
        # متغيرات التأثير البصري (Animation)
        self.animating_tiles = {} # {(r, c): scale_factor}
        
        self.add_new_tile()
        self.add_new_tile()

    def load_high_score(self):
        try:
            if os.path.exists("score.txt"):
                with open("score.txt", "r") as f:
                    return int(f.read().strip())
        except:
            pass
        return 0

    def save_high_score(self):
        try:
            with open("score.txt", "w") as f:
                f.write(str(self.high_score))
        except:
            pass

    def save_state(self):
        self.prev_grid = [row[:] for row in self.grid]
        self.prev_score = self.score

    def undo(self):
        if self.prev_grid is not None:
            self.grid = [row[:] for row in self.prev_grid]
            self.score = self.prev_score
            self.prev_grid = None  # مسموح تراجع مرة واحدة لكل حركة

    def add_new_tile(self):
        empty_cells = [(r, c) for r in range(GRID_SIZE) for c in range(GRID_SIZE) if self.grid[r][c] == 0]
        if empty_cells:
            r, c = random.choice(empty_cells)
            self.grid[r][c] = 4 if random.random() > 0.9 else 2

    def move_left(self):
        self.save_state()
        moved = False
        for r, row in enumerate(self.grid):
            compressed, score_increase, merged_indices = self.compress(row)
            if row != compressed:
                moved = True
            row[:] = compressed
            self.score += score_increase
            for c in merged_indices:
                self.animating_tiles[(r, c)] = 1.25 # تأثير تكبير عند الدمج
        if moved:
            self.update_high_score()
        return moved

    def move_right(self):
        self.save_state()
        moved = False
        for r, row in enumerate(self.grid):
            reversed_row = row[::-1]
            compressed, score_increase, merged_indices = self.compress(reversed_row)
            new_row = compressed[::-1]
            if row != new_row:
                moved = True
            row[:] = new_row
            self.score += score_increase
            for idx in merged_indices:
                c = GRID_SIZE - 1 - idx
                self.animating_tiles[(r, c)] = 1.25
        if moved:
            self.update_high_score()
        return moved

    def move_up(self):
        self.save_state()
        moved = False
        for c in range(GRID_SIZE):
            column = [self.grid[row][c] for row in range(GRID_SIZE)]
            compressed, score_increase, merged_indices = self.compress(column)
            current_col = [self.grid[row][c] for row in range(GRID_SIZE)]
            if current_col != compressed:
                moved = True
            for r in range(GRID_SIZE):
                self.grid[r][c] = compressed[r]
            self.score += score_increase
            for r in merged_indices:
                self.animating_tiles[(r, c)] = 1.25
        if moved:
            self.update_high_score()
        return moved

    def move_down(self):
        self.save_state()
        moved = False
        for c in range(GRID_SIZE):
            column = [self.grid[row][c] for row in range(GRID_SIZE)][::-1]
            compressed, score_increase, merged_indices = self.compress(column)
            new_col = compressed[::-1]
            current_col = [self.grid[row][c] for row in range(GRID_SIZE)]
            if current_col != new_col:
                moved = True
            for r in range(GRID_SIZE):
                self.grid[r][c] = new_col[r]
            self.score += score_increase
            for idx in merged_indices:
                r = GRID_SIZE - 1 - idx
                self.animating_tiles[(r, c)] = 1.25
        if moved:
            self.update_high_score()
        return moved

    def update_high_score(self):
        if self.score > self.high_score:
            self.high_score = self.score
            self.save_high_score()

    def compress(self, row):
        new_row = [value for value in row if value != 0]
        score_increase = 0
        merged_indices = []
        i = 0
        while i < len(new_row) - 1:
            if new_row[i] == new_row[i + 1]:
                new_row[i] *= 2
                score_increase += new_row[i]
                merged_indices.append(i)
                new_row.pop(i + 1)
            i += 1
        
        # تتبع مواقع الإندونج الجديدة في الصف بعد التنقية
        final_row = new_row + [0] * (GRID_SIZE - len(new_row))
        return final_row, score_increase, merged_indices

    def check_game_over(self):
        if any(0 in row for row in self.grid):
            return None
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE - 1):
                if self.grid[r][c] == self.grid[r][c + 1]:
                    return None
        for c in range(GRID_SIZE):
            for r in range(GRID_SIZE - 1):
                if self.grid[r][c] == self.grid[r + 1][c]:
                    return None
        return "LOSE"

    def draw(self):
        screen.fill(BACKGROUND_COLOR)
        
        # تحديث وتخفيف التأثير البصري للأنيميشن تدريجياً
        anim_keys = list(self.animating_tiles.keys())
        for key in anim_keys:
            self.animating_tiles[key] -= 0.03
            if self.animating_tiles[key] <= 1.0:
                del self.animating_tiles[key]

        # رسم شبكة اللعبة
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                value = self.grid[r][c]
                color = TILE_COLORS.get(value, (116, 144, 178))
                
                base_x = c * (TILE_SIZE + TILE_MARGIN) + TILE_MARGIN
                base_y = r * (TILE_SIZE + TILE_MARGIN) + TILE_MARGIN
                
                # تطبيق تأثير الـ Scale Animation لو المربع بيحصل له دمج
                scale = self.animating_tiles.get((r, c), 1.0)
                current_size = int(TILE_SIZE * scale)
                offset = (current_size - TILE_SIZE) // 2
                
                rect = pygame.Rect(base_x - offset, base_y - offset, current_size, current_size)
                pygame.draw.rect(screen, color, rect, border_radius=6)
                
                if value != 0:
                    text = font.render(str(value), True, TEXT_COLOR)
                    text_rect = text.get_rect(center=rect.center)
                    screen.blit(text, text_rect)

        # رسم اللوحة الجانبية (Sidebar)
        sidebar_rect = pygame.Rect(410, 0, 140, SCREEN_HEIGHT)
        pygame.draw.rect(screen, PANEL_COLOR, sidebar_rect)

        # عرض النتائج (Score & High Score)
        score_label = font.render("SCORE", True, (160, 174, 192))
        score_val = large_font.render(str(self.score), True, TEXT_COLOR)
        hi_label = font.render("BEST", True, (160, 174, 192))
        hi_val = font.render(str(self.high_score), True, (250, 204, 21))
        
        screen.blit(score_label, (425, 15))
        screen.blit(score_val, (425, 38))
        screen.blit(hi_label, (425, 75))
        screen.blit(hi_val, (425, 95))

        # الأزرار الجانبية (Restart, Undo, About)
        btn_y = 135
        btn_w, btn_h = 115, 32
        
        self.restart_btn = pygame.Rect(422, btn_y, btn_w, btn_h)
        self.undo_btn = pygame.Rect(422, btn_y + 42, btn_w, btn_h)
        self.about_btn = pygame.Rect(422, btn_y + 84, btn_w, btn_h)

        pygame.draw.rect(screen, BUTTON_COLOR, self.restart_btn, border_radius=5)
        pygame.draw.rect(screen, BUTTON_COLOR, self.undo_btn, border_radius=5)
        pygame.draw.rect(screen, BUTTON_COLOR, self.about_btn, border_radius=5)

        screen.blit(font.render("Restart", True, TEXT_COLOR), (self.restart_btn.x + 20, self.restart_btn.y + 5))
        screen.blit(font.render("Undo", True, TEXT_COLOR), (self.undo_btn.x + 32, self.undo_btn.y + 5))
        screen.blit(font.render("About", True, TEXT_COLOR), (self.about_btn.x + 30, self.about_btn.y + 5))

        # نافذة الـ About
        if self.show_about:
            modal_rect = pygame.Rect(75, 80, 400, 240)
            pygame.draw.rect(screen, PANEL_COLOR, modal_rect, border_radius=10)
            pygame.draw.rect(screen, (99, 102, 241), modal_rect, 2, border_radius=10)
            
            title = large_font.render("Helwan 2048 Pro", True, TEXT_COLOR)
            dev_by = font.render("Developed by: Saeed Badreldin", True, (56, 178, 172))
            desc = font.render("Custom Arch Edition - All Rights Reserved", True, (160, 174, 192))
            close_hint = font.render("Click anywhere to close", True, (250, 204, 21))
            
            screen.blit(title, (95, 110))
            screen.blit(dev_by, (90, 160))
            screen.blit(desc, (78, 200))
            screen.blit(close_hint, (120, 255))

    def reset(self):
        self.grid = [[0] * GRID_SIZE for _ in range(GRID_SIZE)]
        self.score = 0
        self.prev_grid = None
        self.prev_score = 0
        self.show_about = False
        self.animating_tiles.clear()
        self.add_new_tile()
        self.add_new_tile()

def main():
    game = Game2048()
    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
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

            elif event.type == pygame.KEYDOWN and not game.show_about:
                moved = False
                if event.key == pygame.K_LEFT:
                    moved = game.move_left()
                elif event.key == pygame.K_RIGHT:
                    moved = game.move_right()
                elif event.key == pygame.K_UP:
                    moved = game.move_up()
                elif event.key == pygame.K_DOWN:
                    moved = game.move_down()

                if moved:
                    game.add_new_tile()
                    if game.check_game_over() == "LOSE":
                        pygame.time.wait(1000)
                        game.reset()

        game.draw()
        pygame.display.flip()
        clock.tick(30)

if __name__ == "__main__":
    main()
