#!/usr/bin/env python3
import random

# ============================================================
# Helwan 2048 - Special Tiles Extension
# Developed by Saeed Badreldin (c) 2026
# ============================================================

# تعريف قيم الخلايا الخاصة والجديدة
TILE_TYPES = {
    "EMPTY": 0,
    "BOMB": -1,        # يمسح الصف/العمود
    "JOKER": -2,       # يضاعف أي رقم مجاور
    "VIRUS": -3,       # يدمر الخلايا المجاورة تدريجياً
    "BLACK_HOLE": -4,  # يبتلع الأرقام الصغيرة ويزداد خطورة
    "MIRROR": -5       # يعكس اتجاه الحركة أو الدمج
}

# ألوان الخلايا الخاصة لتظهر بشكل مميز في الواجهة
SPECIAL_TILE_COLORS = {
    -1: (239, 68, 68),     # Bomb (أحمر)
    -2: (168, 85, 247),    # Joker (بنفسجي)
    -3: (234, 179, 8),     # Virus (أصفر داكن)
    -4: (15, 23, 42),      # Black Hole (أسود فضائي)
    -5: (14, 165, 233),    # Mirror (سماوي لامع)
}

def get_special_tile_name(value):
    """إرجاع الاسم النصي للخلية الخاصة لعرضه داخل المربع."""
    if value == -1:
        return "BOMB"
    elif value == -2:
        return "JOKER"
    elif value == -3:
        return "VIRUS"
    elif value == -4:
        return "VOID"
    elif value == -5:
        return "MIRROR"
    return str(value)

def spawn_special_tile():
    """
    تحديد احتمالات ظهور الخلايا العادية والخلايا الخاصة بنسب موزونة ودقيقة
    بحيث تظل اللعبة ممتعة ومتوازنة وغير مستحيلة.
    نسبة ظهور الخلايا الخاصة مجتمعة لا تتجاوز 15% لتجنب إزعاج اللاعب.
    """
    rand_val = random.random()

    # 3% الثقب الأسود (عنصر استراتيجي نادر وحذر)
    if rand_val < 0.03:
        return TILE_TYPES["BLACK_HOLE"]
    
    # 3% المرآة (عنصر تفاعلي عكسي)
    elif rand_val < 0.06:
        return TILE_TYPES["MIRROR"]

    # 3% القنبلة
    elif rand_val < 0.09:
        return TILE_TYPES["BOMB"]

    # 3% الجوكر
    elif rand_val < 0.12:
        return TILE_TYPES["JOKER"]

    # 3% الفيروس
    elif rand_val < 0.15:
        return TILE_TYPES["VIRUS"]

    # 85% الأرقام العادية (4 بنسبة 10% والباقي 2)
    return 4 if random.random() > 0.9 else 2


def process_black_hole_effect(grid, grid_size):
    """
    منطق خلية الثقب الأسود:
    تبتلع أي رقم صغير (أقل من 64) في الخلايا المجاورة المباشرة وتزيد من نقاط اللاعب.
    """
    for r in range(grid_size):
        for c in range(grid_size):
            if grid[r][c] != TILE_TYPES["BLACK_HOLE"]:
                continue

            neighbors = [(r-1, c), (r+1, c), (r, c-1), (r, c+1)]
            for nr, nc in neighbors:
                if 0 <= nr < grid_size and 0 <= nc < grid_size:
                    val = grid[nr][nc]
                    # إذا كانت الخلية المجاورة رقماً صغيراً، يبلعها الثقب الأسود
                    if 0 < val <= 32:
                        grid[nr][nc] = 0
                        # يمكن إضافة نقاط إضافية هنا لاحقاً إذا رغبت
                        break
