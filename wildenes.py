
import pygame
import random
import math
import os
import sys
import json

pygame.init()

# ============================================================
# WILDERNESS
# ============================================================

WIDTH = 1280
HEIGHT = 720
FPS = 60

SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("WILDERNESS")
CLOCK = pygame.time.Clock()

SAVE_FILE = "save.json"
SETTINGS_FILE = "settings.json"

TILE = 16
WORLD_WIDTH = 500
WORLD_HEIGHT = 110

# ============================================================
# ЦВЕТА
# ============================================================

WHITE = (225, 230, 215)
GRAY = (135, 145, 130)
GOLD = (190, 170, 115)
DARK = (10, 17, 14)


def get_font(size, bold=False):
    return pygame.font.SysFont("arial", size, bold=bold)


def draw_text(surface, text, font, color, center):
    image = font.render(str(text), True, color)
    surface.blit(image, image.get_rect(center=center))


def lerp(a, b, speed):
    return a + (b - a) * speed


# ============================================================
# ЛОКАЛИЗАЦИЯ
# ============================================================

TEXTS = {
    "ru": {
        "new": "НОВАЯ ИГРА",
        "continue": "ПРОДОЛЖИТЬ",
        "settings": "НАСТРОЙКИ",
        "exit": "ВЫХОД",
        "subtitle": "ВЫЖИВАНИЕ НАЧИНАЕТСЯ ЗДЕСЬ",
        "version": "АЛЬФА ВЕРСИЯ 0.1",
        "settings_title": "НАСТРОЙКИ",
        "sound": "ЗВУК",
        "graphics": "ГРАФИКА",
        "language": "ЯЗЫК",
        "music": "ГРОМКОСТЬ МУЗЫКИ",
        "effects": "ГРОМКОСТЬ ЗВУКОВ",
        "resolution": "РАЗРЕШЕНИЕ",
        "screen_mode": "РЕЖИМ ЭКРАНА",
        "window": "ОКОННЫЙ",
        "fullscreen": "ПОЛНОЭКРАННЫЙ",
        "quality": "КАЧЕСТВО ГРАФИКИ",
        "low": "НИЗКОЕ",
        "medium": "СРЕДНЕЕ",
        "high": "ВЫСОКОЕ",
        "apply": "ПРИМЕНИТЬ",
        "back": "НАЗАД",
        "saved": "НАСТРОЙКИ СОХРАНЕНЫ",
        "no_save": "СОХРАНЕНИЕ НЕ НАЙДЕНО",
        "new_game": "НОВАЯ ИГРА: ПОДГОТОВКА МИРА...",
        "esc": "ESC — ВЫХОД",
        "wood": "ДРЕВЕСИНА",
        "health": "ЗДОРОВЬЕ",
        "continue_game": "ПРОДОЛЖИТЬ",
        "save": "СОХРАНИТЬ",
        "main_menu": "В ГЛАВНОЕ МЕНЮ",
        "pause": "ПАУЗА",
        "axe": "ТОПОР",
        "inventory": "ИНВЕНТАРЬ"
    },
    "uk": {
        "new": "НОВА ГРА",
        "continue": "ПРОДОВЖИТИ",
        "settings": "НАЛАШТУВАННЯ",
        "exit": "ВИХІД",
        "subtitle": "ВИЖИВАННЯ ПОЧИНАЄТЬСЯ ТУТ",
        "version": "АЛЬФА ВЕРСІЯ 0.1",
        "settings_title": "НАЛАШТУВАННЯ",
        "sound": "ЗВУК",
        "graphics": "ГРАФІКА",
        "language": "МОВА",
        "music": "ГУЧНІСТЬ МУЗИКИ",
        "effects": "ГУЧНІСТЬ ЗВУКІВ",
        "resolution": "РОЗДІЛЬНА ЗДАТНІСТЬ",
        "screen_mode": "РЕЖИМ ЕКРАНУ",
        "window": "ВІКОННИЙ",
        "fullscreen": "ПОВНОЕКРАННИЙ",
        "quality": "ЯКІСТЬ ГРАФІКИ",
        "low": "НИЗЬКА",
        "medium": "СЕРЕДНЯ",
        "high": "ВИСОКА",
        "apply": "ЗАСТОСУВАТИ",
        "back": "НАЗАД",
        "saved": "НАЛАШТУВАННЯ ЗБЕРЕЖЕНО",
        "no_save": "ЗБЕРЕЖЕННЯ НЕ ЗНАЙДЕНО",
        "new_game": "НОВА ГРА: ГЕНЕРАЦІЯ СВІТУ...",
        "esc": "ESC — ВИХІД",
        "wood": "ДЕРЕВИНА",
        "health": "ЗДОРОВ'Я",
        "continue_game": "ПРОДОВЖИТИ",
        "save": "ЗБЕРЕГТИ",
        "main_menu": "У ГОЛОВНЕ МЕНЮ",
        "pause": "ПАУЗА",
        "axe": "СОКИРА",
        "inventory": "ІНВЕНТАР"
    },
    "en": {
        "new": "NEW GAME",
        "continue": "CONTINUE",
        "settings": "SETTINGS",
        "exit": "EXIT",
        "subtitle": "SURVIVAL BEGINS HERE",
        "version": "ALPHA VERSION 0.1",
        "settings_title": "SETTINGS",
        "sound": "SOUND",
        "graphics": "GRAPHICS",
        "language": "LANGUAGE",
        "music": "MUSIC VOLUME",
        "effects": "SOUND EFFECTS",
        "resolution": "RESOLUTION",
        "screen_mode": "SCREEN MODE",
        "window": "WINDOWED",
        "fullscreen": "FULLSCREEN",
        "quality": "GRAPHICS QUALITY",
        "low": "LOW",
        "medium": "MEDIUM",
        "high": "HIGH",
        "apply": "APPLY",
        "back": "BACK",
        "saved": "SETTINGS SAVED",
        "no_save": "NO SAVE FOUND",
        "new_game": "NEW GAME: GENERATING WORLD...",
        "esc": "ESC — EXIT",
        "wood": "WOOD",
        "health": "HEALTH",
        "continue_game": "CONTINUE",
        "save": "SAVE",
        "main_menu": "MAIN MENU",
        "pause": "PAUSED",
        "axe": "AXE",
        "inventory": "INVENTORY"
    }
}


# ============================================================
# НАСТРОЙКИ
# ============================================================

DEFAULT_SETTINGS = {
    "music": 70,
    "effects": 80,
    "resolution": "1280x720",
    "fullscreen": False,
    "quality": "high",
    "language": "ru"
}


class SettingsManager:

    def __init__(self):
        self.data = DEFAULT_SETTINGS.copy()
        self.load()

    def load(self):
        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                    loaded = json.load(f)

                for key in DEFAULT_SETTINGS:
                    if key in loaded:
                        self.data[key] = loaded[key]

            except (json.JSONDecodeError, OSError):
                self.data = DEFAULT_SETTINGS.copy()

        self.validate()

    def validate(self):
        if self.data["language"] not in TEXTS:
            self.data["language"] = "ru"

        if self.data["resolution"] not in [
            "1280x720", "1600x900", "1920x1080"
        ]:
            self.data["resolution"] = "1280x720"

        if self.data["quality"] not in ["low", "medium", "high"]:
            self.data["quality"] = "high"

        self.data["music"] = max(0, min(100, int(self.data["music"])))
        self.data["effects"] = max(0, min(100, int(self.data["effects"])))
        self.data["fullscreen"] = bool(self.data["fullscreen"])

    def save(self):
        try:
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=4)
            return True
        except OSError:
            return False

    def get(self, key):
        return self.data[key]

    def set(self, key, value):
        self.data[key] = value


# ============================================================
# ПРОЦЕДУРНЫЕ ТЕКСТУРЫ
# ============================================================

class Textures:

    def __init__(self):
        self.grass = self.create_texture("grass")
        self.dirt = self.create_texture("dirt")
        self.stone = self.create_texture("stone")
        self.wood = self.create_texture("wood")
        self.leaves = self.create_texture("leaves")

    def create_texture(self, kind):
        surface = pygame.Surface((TILE, TILE), pygame.SRCALPHA)

        palettes = {
            "grass": [
                (65, 112, 49),
                (77, 128, 54),
                (48, 95, 42),
                (91, 137, 58)
            ],
            "dirt": [
                (103, 69, 43),
                (119, 79, 48),
                (91, 59, 38),
                (130, 87, 51)
            ],
            "stone": [
                (88, 89, 82),
                (105, 105, 96),
                (75, 77, 72),
                (120, 116, 104)
            ],
            "wood": [
                (112, 72, 39),
                (139, 91, 45),
                (91, 58, 33),
                (158, 105, 53)
            ],
            "leaves": [
                (31, 83, 38),
                (42, 103, 43),
                (24, 69, 34),
                (57, 117, 48)
            ]
        }

        rng = random.Random(kind)

        if kind == "grass":
            pygame.draw.rect(surface, (85, 135, 55), (0, 0, 16, 4))

        for y in range(16):
            for x in range(16):
                color = rng.choice(palettes[kind])

                if kind == "grass" and y < 4:
                    color = rng.choice([
                        (90, 145, 57),
                        (72, 124, 48),
                        (105, 150, 65)
                    ])

                surface.set_at((x, y), color)

        if kind == "dirt":
            for _ in range(9):
                x = rng.randint(1, 14)
                y = rng.randint(2, 14)
                pygame.draw.rect(surface, (72, 48, 33), (x, y, 2, 2))

        elif kind == "grass":
            for _ in range(5):
                x = rng.randint(1, 14)
                pygame.draw.line(
                    surface,
                    (120, 158, 68),
                    (x, 2),
                    (x - 1, 0),
                    1
                )

        elif kind == "wood":
            for x in (4, 10):
                pygame.draw.line(
                    surface,
                    (82, 50, 29),
                    (x, 0),
                    (x, 15),
                    1
                )

        elif kind == "stone":
            pygame.draw.line(
                surface,
                (60, 62, 59),
                (2, 8),
                (8, 5),
                1
            )

        elif kind == "leaves":
            pygame.draw.rect(surface, (23, 65, 29), (0, 0, 16, 2))

        pygame.draw.rect(surface, (0, 0, 0, 35), (0, 0, 16, 16), 1)

        return surface


# ============================================================
# ДЕРЕВО
# ============================================================

class Tree:

    def __init__(self, x, ground_y, height, rng=None):
        self.x = x
        self.ground_y = ground_y
        self.height = height
        self.hp = 5
        self.max_hp = 5
        self.alive = True
        self.hit_flash = 0
        self.shake = 0
        self.phase = random.random() * 6.28

        self.width = 30
        self.trunk_width = 16

    def get_rect(self):
        return pygame.Rect(
            self.x - 8,
            self.ground_y - self.height * TILE,
            16,
            self.height * TILE
        )

    def hit(self):
        if not self.alive:
            return False

        self.hp -= 1
        self.hit_flash = 0.15
        self.shake = 0.25

        if self.hp <= 0:
            self.alive = False
            return True

        return False

    def update(self, dt):
        self.hit_flash = max(0, self.hit_flash - dt)
        self.shake = max(0, self.shake - dt)

    def draw(self, surface, camera, textures, time):
        if not self.alive:
            return

        screen_x = int(self.x - camera.x)
        ground_screen_y = int(self.ground_y - camera.y)

        sway = math.sin(time * 1.1 + self.phase) * 2

        if self.shake > 0:
            sway += math.sin(self.shake * 70) * 4

        trunk_x = screen_x - 8 + int(sway)

        for i in range(self.height):
            y = ground_screen_y - (i + 1) * TILE

            if -40 < y < HEIGHT + 40:
                surface.blit(textures.wood, (trunk_x, y))

        crown_y = ground_screen_y - (self.height + 2) * TILE

        # Многослойная крона
        leaf_positions = [
            (-2, -1), (-1, -2), (0, -2), (1, -2), (2, -1),
            (-3, 0), (-2, 0), (-1, -1), (0, -1), (1, -1),
            (2, 0), (3, 0),
            (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1),
            (-1, 2), (0, 2), (1, 2)
        ]

        for dx, dy in leaf_positions:
            px = screen_x - 8 + dx * TILE + int(sway * 0.5)
            py = crown_y + dy * TILE

            if -30 < py < HEIGHT + 30:
                surface.blit(textures.leaves, (px, py))

        # Светлые пиксели на кроне
        pygame.draw.rect(
            surface,
            (72, 132, 59),
            (screen_x - 17, crown_y + 10, 5, 5)
        )

        if self.hit_flash > 0:
            pygame.draw.rect(
                surface,
                (220, 180, 100),
                (trunk_x, ground_screen_y - 24, 16, 8)
            )

        # Полоска здоровья при повреждении
        if self.hp < self.max_hp:
            bar = pygame.Rect(
                screen_x - 15,
                crown_y - 13,
                40,
                5
            )

            pygame.draw.rect(surface, (25, 25, 25), bar)

            fill = int(40 * self.hp / self.max_hp)

            pygame.draw.rect(
                surface,
                (190, 130, 65),
                (bar.x, bar.y, fill, 5)
            )


# ============================================================
# МИР
# ============================================================

class World:

    def __init__(self, seed=None):
        self.seed = seed if seed is not None else random.randint(1, 999999999)
        self.rng = random.Random(self.seed)

        self.width = WORLD_WIDTH
        self.height = WORLD_HEIGHT

        self.tiles = {}
        self.surface_heights = []
        self.trees = []

        self.textures = Textures()

        self.generate()

    def generate(self):
        rng = self.rng

        # Генерация поверхности
        current_height = 34

        for x in range(self.width):
            current_height += rng.choice([-1, 0, 0, 0, 1])

            wave = (
                math.sin(x * 0.035) * 2.2
                + math.sin(x * 0.012) * 3.0
            )

            height = int(current_height + wave)
            height = max(25, min(46, height))

            self.surface_heights.append(height)

        # Генерация блоков
        for x in range(self.width):
            ground = self.surface_heights[x]

            for y in range(ground, self.height):
                if y == ground:
                    self.tiles[(x, y)] = "grass"

                elif y < ground + 5:
                    self.tiles[(x, y)] = "dirt"

                elif y < ground + 17:
                    self.tiles[(x, y)] = (
                        "stone" if rng.random() < 0.12 else "dirt"
                    )

                else:
                    self.tiles[(x, y)] = (
                        "stone" if rng.random() < 0.55 else "dirt"
                    )

        # Генерация деревьев
        occupied = []

        for x in range(5, self.width - 5):
            if rng.random() > 0.075:
                continue

            if any(abs(x - other) < 5 for other in occupied):
                continue

            ground = self.surface_heights[x]

            height = rng.randint(5, 9)

            tree = Tree(
                x * TILE,
                ground * TILE,
                height
            )

            self.trees.append(tree)
            occupied.append(x)

    def get_solid_tiles(self, rect):
        left = max(0, rect.left // TILE)
        right = min(self.width - 1, rect.right // TILE + 1)

        top = max(0, rect.top // TILE)
        bottom = min(self.height - 1, rect.bottom // TILE + 1)

        result = []

        for x in range(left, right + 1):
            for y in range(top, bottom + 1):
                if (x, y) in self.tiles:
                    result.append(
                        pygame.Rect(
                            x * TILE,
                            y * TILE,
                            TILE,
                            TILE
                        )
                    )

        return result

    def get_tree_collision(self, rect):
        result = []

        for tree in self.trees:
            if tree.alive:
                trunk = pygame.Rect(
                    tree.x - 7,
                    tree.ground_y - tree.height * TILE,
                    14,
                    tree.height * TILE
                )

                if rect.colliderect(trunk):
                    result.append(trunk)

        return result

    def get_ground_y(self, x):
        column = max(0, min(self.width - 1, int(x // TILE)))
        return self.surface_heights[column] * TILE

    def draw(self, surface, camera, quality, time):
        left = max(0, int(camera.x // TILE) - 2)
        right = min(
            self.width,
            int((camera.x + WIDTH) // TILE) + 3
        )

        top = max(0, int(camera.y // TILE) - 2)
        bottom = min(
            self.height,
            int((camera.y + HEIGHT) // TILE) + 3
        )

        # Небо
        surface.fill((107, 143, 160))

        # Далёкие горы
        for layer in range(3):
            points = []

            for px in range(-40, WIDTH + 80, 40):
                world_x = px + camera.x * (0.10 + layer * 0.06)

                mountain_y = (
                    390
                    + math.sin(world_x * 0.004 + layer) * 65
                    + math.sin(world_x * 0.009) * 25
                    + layer * 38
                )

                points.append((px, mountain_y - camera.y * 0.12))

            points += [(WIDTH + 80, HEIGHT), (-40, HEIGHT)]

            colors = [
                (83, 113, 113),
                (70, 103, 91),
                (58, 91, 69)
            ]

            pygame.draw.polygon(
                surface,
                colors[layer],
                points
            )

        # Солнце
        pygame.draw.circle(
            surface,
            (222, 211, 161),
            (WIDTH - 190, 125),
            38
        )

        # Облака
        for i in range(5):
            cloud_x = int(
                (i * 300 - camera.x * 0.12 + time * 7)
                % (WIDTH + 250)
            )

            cloud_y = 85 + (i % 3) * 65

            pygame.draw.ellipse(
                surface,
                (181, 199, 198),
                (cloud_x, cloud_y, 100, 25)
            )

        # Земля
        for x in range(left, right):
            for y in range(top, bottom):
                kind = self.tiles.get((x, y))

                if kind is None:
                    continue

                texture = getattr(self.textures, kind)

                screen_x = x * TILE - camera.x
                screen_y = y * TILE - camera.y

                surface.blit(
                    texture,
                    (int(screen_x), int(screen_y))
                )

        # Деревья
        for tree in self.trees:
            if tree.alive:
                if (
                    tree.x > camera.x - 100
                    and tree.x < camera.x + WIDTH + 100
                ):
                    tree.draw(surface, camera, self.textures, time)

        # Декоративная трава
        if quality != "low":
            rng = random.Random(self.seed)

            start = max(0, left)
            end = min(self.width, right)

            for x in range(start, end):
                if rng.random() > 0.17:
                    continue

                ground = self.surface_heights[x]

                px = int(x * TILE - camera.x)
                py = int(ground * TILE - camera.y)

                pygame.draw.line(
                    surface,
                    (124, 156, 75),
                    (px + 7, py),
                    (px + 5, py - 5),
                    1
                )

                pygame.draw.line(
                    surface,
                    (93, 137, 67),
                    (px + 8, py),
                    (px + 11, py - 4),
                    1
                )

    def save_data(self):
        return {
            "seed": self.seed,
            "tree_hp": [
                {
                    "x": tree.x,
                    "hp": tree.hp,
                    "alive": tree.alive
                }
                for tree in self.trees
            ]
        }

    def load_tree_data(self, data):
        saved = {
            item["x"]: item
            for item in data
        }

        for tree in self.trees:
            if tree.x in saved:
                item = saved[tree.x]
                tree.hp = item["hp"]
                tree.alive = item["alive"]


# ============================================================
# КАМЕРА
# ============================================================

class Camera:

    def __init__(self):
        self.x = 0.0
        self.y = 0.0

    def update(self, player, world, dt):
        target_x = player.rect.centerx - WIDTH * 0.45
        target_y = player.rect.centery - HEIGHT * 0.55

        target_x = max(
            0,
            min(world.width * TILE - WIDTH, target_x)
        )

        target_y = max(
            0,
            min(world.height * TILE - HEIGHT, target_y)
        )

        smooth = min(1, dt * 5)

        self.x = lerp(self.x, target_x, smooth)
        self.y = lerp(self.y, target_y, smooth)


# ============================================================
# ИНВЕНТАРЬ
# ============================================================

class Inventory:

    def __init__(self):
        self.wood = 0
        self.selected = 0
        self.slots = ["axe", "wood"]

    def add_wood(self, amount):
        self.wood += amount

    def change_slot(self, direction):
        self.selected = (
            self.selected + direction
        ) % len(self.slots)

    def draw(self, surface, language):
        slot_size = 58
        gap = 6

        total_width = slot_size * 2 + gap

        start_x = WIDTH // 2 - total_width // 2
        y = HEIGHT - 83

        for i, slot in enumerate(self.slots):
            rect = pygame.Rect(
                start_x + i * (slot_size + gap),
                y,
                slot_size,
                slot_size
            )

            pygame.draw.rect(
                surface,
                (24, 31, 27),
                rect
            )

            pygame.draw.rect(
                surface,
                GOLD if self.selected == i else (92, 105, 89),
                rect,
                3 if self.selected == i else 2
            )

            if slot == "axe":
                self.draw_axe_icon(surface, rect.center)

            elif slot == "wood":
                pygame.draw.rect(
                    surface,
                    (130, 84, 46),
                    (rect.centerx - 12, rect.centery - 10, 24, 20)
                )

                pygame.draw.line(
                    surface,
                    (82, 49, 29),
                    (rect.centerx - 5, rect.centery - 10),
                    (rect.centerx - 5, rect.centery + 10),
                    3
                )

                draw_text(
                    surface,
                    str(self.wood),
                    get_font(15, True),
                    WHITE,
                    (rect.right - 11, rect.bottom - 9)
                )

            draw_text(
                surface,
                str(i + 1),
                get_font(12),
                GRAY,
                (rect.left + 9, rect.top + 9)
            )

    def draw_axe_icon(self, surface, center):
        x, y = center

        pygame.draw.line(
            surface,
            (124, 81, 44),
            (x - 7, y + 12),
            (x + 8, y - 10),
            5
        )

        pygame.draw.polygon(
            surface,
            (164, 171, 166),
            [
                (x + 4, y - 14),
                (x + 18, y - 11),
                (x + 11, y + 1),
                (x + 3, y - 3)
            ]
        )


# ============================================================
# ТОПОР
# ============================================================

class Axe:

    def __init__(self):
        self.animation = 0
        self.cooldown = 0
        self.active = False

    def swing(self):
        if self.cooldown > 0:
            return False

        self.animation = 0.32
        self.cooldown = 0.40
        self.active = True

        return True

    def update(self, dt):
        self.cooldown = max(0, self.cooldown - dt)

        if self.animation > 0:
            self.animation -= dt
        else:
            self.active = False

    def draw(self, surface, player, camera):
        px = player.rect.centerx - camera.x
        py = player.rect.centery - camera.y

        direction = player.direction

        angle = 0

        if self.animation > 0:
            progress = 1 - self.animation / 0.32
            angle = math.sin(progress * math.pi) * 1.8

        base_x = px + direction * 11
        base_y = py + 5

        end_x = base_x + direction * 18
        end_y = base_y - 20

        # Рукоять
        pygame.draw.line(
            surface,
            (120, 77, 43),
            (base_x, base_y),
            (end_x, end_y),
            5
        )

        # Лезвие
        pygame.draw.polygon(
            surface,
            (172, 180, 174),
            [
                (end_x, end_y - 8),
                (end_x + direction * 13, end_y - 4),
                (end_x + direction * 10, end_y + 8),
                (end_x - direction * 3, end_y + 4)
            ]
        )


# ============================================================
# ИГРОК
# ============================================================

class Player:

    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)

        self.width = 22
        self.height = 40

        self.rect = pygame.Rect(
            int(x),
            int(y),
            self.width,
            self.height
        )

        self.velocity_x = 0
        self.velocity_y = 0

        self.speed = 190
        self.jump_power = 430
        self.gravity = 1100

        self.on_ground = False
        self.direction = 1

        self.health = 100
        self.max_health = 100

        self.walk_time = 0
        self.time = 0

        self.axe = Axe()
        self.inventory = Inventory()

    def update(self, world, dt):
        self.time += dt

        keys = pygame.key.get_pressed()

        movement = 0

        if keys[pygame.K_a]:
            movement -= 1

        if keys[pygame.K_d]:
            movement += 1

        self.velocity_x = movement * self.speed

        if movement != 0:
            self.direction = movement
            self.walk_time += dt * 11

        # Гравитация
        self.velocity_y += self.gravity * dt
        self.velocity_y = min(self.velocity_y, 750)

        # Горизонтальное движение
        self.x += self.velocity_x * dt
        self.rect.x = int(self.x)

        collisions = (
            world.get_solid_tiles(self.rect)
            + world.get_tree_collision(self.rect)
        )

        for tile in collisions:
            if self.rect.colliderect(tile):
                if self.velocity_x > 0:
                    self.rect.right = tile.left
                elif self.velocity_x < 0:
                    self.rect.left = tile.right

                self.x = float(self.rect.x)

        # Вертикальное движение
        self.y += self.velocity_y * dt
        self.rect.y = int(self.y)

        self.on_ground = False

        collisions = (
            world.get_solid_tiles(self.rect)
            + world.get_tree_collision(self.rect)
        )

        for tile in collisions:
            if self.rect.colliderect(tile):
                if self.velocity_y > 0:
                    self.rect.bottom = tile.top
                    self.on_ground = True

                elif self.velocity_y < 0:
                    self.rect.top = tile.bottom

                self.velocity_y = 0
                self.y = float(self.rect.y)

        # Ограничение мира
        self.x = max(0, min(
            world.width * TILE - self.width,
            self.x
        ))

        self.rect.x = int(self.x)

        self.axe.update(dt)

    def jump(self):
        if self.on_ground:
            self.velocity_y = -self.jump_power
            self.on_ground = False

    def draw(self, surface, camera):
        x = int(self.rect.x - camera.x)
        y = int(self.rect.y - camera.y)

        moving = abs(self.velocity_x) > 0

        if moving and self.on_ground:
            leg_offset = int(math.sin(self.walk_time) * 4)
        else:
            leg_offset = 0

        # Тень
        pygame.draw.ellipse(
            surface,
            (30, 36, 30),
            (x - 5, y + 35, 32, 7)
        )

        # Ноги
        pygame.draw.rect(
            surface,
            (54, 55, 45),
            (x + 4, y + 26, 6, 12 + leg_offset)
        )

        pygame.draw.rect(
            surface,
            (54, 55, 45),
            (x + 13, y + 26, 6, 12 - leg_offset)
        )

        # Обувь
        pygame.draw.rect(
            surface,
            (70, 54, 40),
            (x + 2, y + 35 + leg_offset, 9, 5)
        )

        pygame.draw.rect(
            surface,
            (70, 54, 40),
            (x + 12, y + 35 - leg_offset, 9, 5)
        )

        # Тело
        pygame.draw.rect(
            surface,
            (69, 91, 66),
            (x + 2, y + 12, 19, 17)
        )

        pygame.draw.rect(
            surface,
            (91, 112, 75),
            (x + 5, y + 14, 11, 11)
        )

        # Голова
        pygame.draw.rect(
            surface,
            (191, 151, 111),
            (x + 4, y + 1, 15, 13)
        )

        # Волосы
        pygame.draw.rect(
            surface,
            (57, 46, 34),
            (x + 3, y, 17, 5)
        )

        # Глаза
        eye_x = x + (15 if self.direction > 0 else 6)

        pygame.draw.rect(
            surface,
            (35, 35, 30),
            (eye_x, y + 6, 2, 2)
        )

        # Рюкзак
        pygame.draw.rect(
            surface,
            (91, 65, 42),
            (x - 2, y + 15, 5, 12)
        )

        self.axe.draw(surface, self, camera)


# ============================================================
# КНОПКИ
# ============================================================

class Button:

    def __init__(self, text, x, y, width, height):
        self.text = text
        self.rect = pygame.Rect(x, y, width, height)
        self.hover = 0
        self.enabled = True

    def update(self, mouse, dt):
        target = int(
            self.rect.collidepoint(mouse) and self.enabled
        )

        self.hover = lerp(
            self.hover,
            target,
            min(1, dt * 10)
        )

    def draw(self, surface):
        h = self.hover

        bg = (
            int(10 + h * 18),
            int(20 + h * 25),
            int(16 + h * 15)
        )

        border = (
            int(65 + h * 110),
            int(85 + h * 100),
            int(65 + h * 65)
        )

        pygame.draw.rect(surface, bg, self.rect)
        pygame.draw.rect(surface, border, self.rect, 2)

        pygame.draw.rect(
            surface,
            (45, 65, 49),
            self.rect.inflate(-8, -8),
            1
        )

        color = (
            int(175 + h * 65),
            int(185 + h * 50),
            int(165 + h * 70)
        )

        draw_text(
            surface,
            self.text,
            get_font(23, True),
            color,
            self.rect.center
        )

    def clicked(self, position):
        return self.enabled and self.rect.collidepoint(position)


# ============================================================
# ФОН ГЛАВНОГО МЕНЮ
# ============================================================

class Forest:

    def __init__(self):
        self.time = 0
        self.trees = []
        self.fog = []

        rng = random.Random(15)

        for _ in range(75):
            self.trees.append({
                "x": rng.randint(-100, WIDTH + 100),
                "y": rng.randint(20, HEIGHT + 100),
                "size": rng.randint(40, 120),
                "layer": rng.randint(1, 3),
                "sway": rng.random() * 6.28
            })

        for _ in range(15):
            self.fog.append({
                "x": rng.randint(-300, WIDTH),
                "y": rng.randint(100, HEIGHT),
                "size": rng.randint(120, 300),
                "speed": rng.uniform(8, 22),
                "alpha": rng.randint(8, 22)
            })

    def update(self, dt):
        self.time += dt

        for fog in self.fog:
            fog["x"] += fog["speed"] * dt

            if fog["x"] > WIDTH + 300:
                fog["x"] = -300

    def draw_tree(self, surface, tree):
        x = tree["x"]
        y = tree["y"]
        size = tree["size"]

        sway = math.sin(self.time * 0.5 + tree["sway"]) * 3
        x += sway

        colors = {
            1: (12, 25, 21),
            2: (18, 38, 28),
            3: (25, 49, 35)
        }

        color = colors[tree["layer"]]

        pygame.draw.rect(
            surface,
            (17, 24, 19),
            (x - size * 0.06, y, size * 0.12, size)
        )

        pygame.draw.polygon(
            surface,
            color,
            [
                (x, y - size),
                (x - size * 0.65, y + size * 0.15),
                (x + size * 0.65, y + size * 0.15)
            ]
        )

        pygame.draw.polygon(
            surface,
            color,
            [
                (x, y - size * 0.55),
                (x - size * 0.8, y + size * 0.55),
                (x + size * 0.8, y + size * 0.55)
            ]
        )

    def draw(self, surface, quality="high"):
        surface.fill((17, 31, 26))

        pygame.draw.rect(
            surface,
            (19, 32, 28),
            (0, 0, WIDTH, HEIGHT)
        )

        pygame.draw.circle(
            surface,
            (100, 115, 95),
            (1010, 145),
            47
        )

        pygame.draw.circle(
            surface,
            (19, 32, 28),
            (1030, 130),
            43
        )

        for tree in sorted(self.trees, key=lambda t: t["layer"]):
            self.draw_tree(surface, tree)

        darkness = pygame.Surface((WIDTH, HEIGHT))
        darkness.set_alpha(145)
        darkness.fill((0, 0, 0))
        surface.blit(darkness, (0, 0))

        if quality != "low":
            fog_surface = pygame.Surface(
                (WIDTH, HEIGHT),
                pygame.SRCALPHA
            )

            for fog in self.fog:
                pygame.draw.ellipse(
                    fog_surface,
                    (165, 180, 165, fog["alpha"]),
                    (
                        int(fog["x"]),
                        int(fog["y"]),
                        fog["size"],
                        fog["size"] * 0.32
                    )
                )

            surface.blit(fog_surface, (0, 0))

        if quality == "high":
            gradient = pygame.Surface(
                (WIDTH, HEIGHT),
                pygame.SRCALPHA
            )

            for i in range(HEIGHT):
                alpha = int(75 * (i / HEIGHT) ** 2)

                pygame.draw.line(
                    gradient,
                    (0, 0, 0, alpha),
                    (0, i),
                    (WIDTH, i)
                )

            surface.blit(gradient, (0, 0))


# ============================================================
# ОСНОВНАЯ ИГРА
# ============================================================

class WildernessGame:

    def __init__(self):
        self.running = True

        self.settings = SettingsManager()
        self.forest = Forest()

        self.screen = "menu"
        self.tab = "sound"

        self.message = ""
        self.message_timer = 0

        self.world = None
        self.player = None
        self.camera = Camera()

        self.game_time = 0

        self.pause_buttons = {}

        self.create_buttons()
        self.apply_display()

    def t(self, key):
        return TEXTS[self.settings.get("language")][key]

    # ========================================================
    # ЭКРАН
    # ========================================================

    def apply_display(self):
        global SCREEN, WIDTH, HEIGHT

        resolution = self.settings.get("resolution")
        WIDTH, HEIGHT = map(int, resolution.split("x"))

        flags = (
            pygame.FULLSCREEN
            if self.settings.get("fullscreen")
            else 0
        )

        SCREEN = pygame.display.set_mode((WIDTH, HEIGHT), flags)

        self.create_buttons()

    # ========================================================
    # КНОПКИ
    # ========================================================

    def create_buttons(self):
        cx = WIDTH // 2

        self.menu_buttons = {
            "new": Button(self.t("new"), cx - 160, 330, 320, 58),
            "continue": Button(self.t("continue"), cx - 160, 402, 320, 58),
            "settings": Button(self.t("settings"), cx - 160, 474, 320, 58),
            "exit": Button(self.t("exit"), cx - 160, 546, 320, 58)
        }

        self.tabs = {
            "sound": Button(self.t("sound"), 100, 245, 240, 55),
            "graphics": Button(self.t("graphics"), 100, 315, 240, 55),
            "language": Button(self.t("language"), 100, 385, 240, 55)
        }

        self.back_button = Button(
            self.t("back"),
            WIDTH // 2 - 330,
            HEIGHT - 100,
            300,
            55
        )

        self.apply_button = Button(
            self.t("apply"),
            WIDTH // 2 + 30,
            HEIGHT - 100,
            300,
            55
        )

        self.pause_buttons = {
            "continue": Button(
                self.t("continue_game"),
                WIDTH // 2 - 160, 285, 320, 55
            ),
            "save": Button(
                self.t("save"),
                WIDTH // 2 - 160, 355, 320, 55
            ),
            "menu": Button(
                self.t("main_menu"),
                WIDTH // 2 - 160, 425, 320, 55
            )
        }

    # ========================================================
    # СООБЩЕНИЯ
    # ========================================================

    def show_message(self, text):
        self.message = text
        self.message_timer = 3

    def draw_message(self):
        if self.message_timer <= 0:
            return

        rect = pygame.Rect(
            WIDTH // 2 - 260,
            HEIGHT - 170,
            520,
            55
        )

        pygame.draw.rect(SCREEN, DARK, rect)
        pygame.draw.rect(SCREEN, GOLD, rect, 1)

        draw_text(
            SCREEN,
            self.message,
            get_font(19),
            WHITE,
            rect.center
        )

    # ========================================================
    # ГЛАВНОЕ МЕНЮ
    # ========================================================

    def draw_menu(self):
        draw_text(
            SCREEN,
            "WILDERNESS",
            get_font(86, True),
            (210, 215, 190),
            (WIDTH // 2, 195)
        )

        pygame.draw.line(
            SCREEN,
            GOLD,
            (WIDTH // 2 - 180, 250),
            (WIDTH // 2 + 180, 250)
        )

        draw_text(
            SCREEN,
            self.t("subtitle"),
            get_font(17),
            GRAY,
            (WIDTH // 2, 278)
        )

        for button in self.menu_buttons.values():
            button.draw(SCREEN)

        draw_text(
            SCREEN,
            self.t("version"),
            get_font(15),
            GRAY,
            (WIDTH // 2, HEIGHT - 55)
        )

        draw_text(
            SCREEN,
            self.t("esc"),
            get_font(14),
            GRAY,
            (WIDTH // 2, HEIGHT - 25)
        )

    # ========================================================
    # НАСТРОЙКИ
    # ========================================================

    def draw_settings(self):
        panel = pygame.Rect(65, 65, WIDTH - 130, HEIGHT - 130)

        pygame.draw.rect(SCREEN, (9, 17, 13), panel)
        pygame.draw.rect(SCREEN, (85, 105, 78), panel, 2)

        draw_text(
            SCREEN,
            self.t("settings_title"),
            get_font(45, True),
            WHITE,
            (WIDTH // 2, 125)
        )

        for key, button in self.tabs.items():
            button.draw(SCREEN)

            if self.tab == key:
                pygame.draw.rect(SCREEN, GOLD, button.rect, 3)

        pygame.draw.line(
            SCREEN,
            (70, 85, 65),
            (370, 205),
            (370, HEIGHT - 165),
            2
        )

        if self.tab == "sound":
            self.draw_sound_settings()

        elif self.tab == "graphics":
            self.draw_graphics_settings()

        elif self.tab == "language":
            self.draw_language_settings()

        self.back_button.draw(SCREEN)
        self.apply_button.draw(SCREEN)

    def draw_slider(self, label, value, y):
        draw_text(
            SCREEN,
            label,
            get_font(21, True),
            WHITE,
            (WIDTH // 2 + 90, y - 35)
        )

        rect = pygame.Rect(WIDTH // 2 - 110, y, 400, 9)

        pygame.draw.rect(SCREEN, (45, 60, 49), rect)

        fill = int(rect.width * value / 100)

        pygame.draw.rect(
            SCREEN,
            GOLD,
            (rect.x, rect.y, fill, rect.height)
        )

        pygame.draw.circle(
            SCREEN,
            WHITE,
            (rect.x + fill, rect.centery),
            9
        )

        draw_text(
            SCREEN,
            f"{value}%",
            get_font(17),
            GOLD,
            (rect.right + 50, y + 4)
        )

    def draw_sound_settings(self):
        self.draw_slider(self.t("music"), self.settings.get("music"), 320)
        self.draw_slider(self.t("effects"), self.settings.get("effects"), 460)

    def draw_option(self, label, value, y):
        draw_text(
            SCREEN,
            label,
            get_font(20, True),
            WHITE,
            (WIDTH // 2 + 30, y)
        )

        draw_text(
            SCREEN,
            value,
            get_font(20),
            GOLD,
            (WIDTH // 2 + 280, y)
        )

        draw_text(
            SCREEN,
            "<",
            get_font(25, True),
            WHITE,
            (WIDTH // 2 + 170, y)
        )

        draw_text(
            SCREEN,
            ">",
            get_font(25, True),
            WHITE,
            (WIDTH // 2 + 390, y)
        )

    def draw_graphics_settings(self):
        resolution = self.settings.get("resolution")

        mode = (
            self.t("fullscreen")
            if self.settings.get("fullscreen")
            else self.t("window")
        )

        quality = self.t(self.settings.get("quality"))

        self.draw_option(self.t("resolution"), resolution, 275)
        self.draw_option(self.t("screen_mode"), mode, 375)
        self.draw_option(self.t("quality"), quality, 475)

    def draw_language_settings(self):
        languages = [
            ("ru", "РУССКИЙ"),
            ("uk", "УКРАЇНСЬКА"),
            ("en", "ENGLISH")
        ]

        for index, (code, name) in enumerate(languages):
            y = 280 + index * 85

            rect = pygame.Rect(
                WIDTH // 2 - 100,
                y - 25,
                350,
                55
            )

            selected = self.settings.get("language") == code

            pygame.draw.rect(
                SCREEN,
                (25, 43, 30) if selected else (12, 22, 17),
                rect
            )

            pygame.draw.rect(
                SCREEN,
                GOLD if selected else (65, 80, 65),
                rect,
                2
            )

            draw_text(
                SCREEN,
                name,
                get_font(22, True),
                WHITE,
                rect.center
            )

    # ========================================================
    # СОЗДАНИЕ И ЗАГРУЗКА МИРА
    # ========================================================

    def new_game(self):
        self.show_message(self.t("new_game"))

        seed = random.randint(1, 999999999)

        self.world = World(seed)

        # Позиция игрока
        spawn_column = WORLD_WIDTH // 2

        ground_y = self.world.get_ground_y(
            spawn_column * TILE
        )

        self.player = Player(
            spawn_column * TILE,
            ground_y - 40
        )

        self.camera = Camera()
        self.game_time = 0

        self.screen = "game"

        self.save_game()

    def continue_game(self):
        if not os.path.exists(SAVE_FILE):
            self.show_message(self.t("no_save"))
            return

        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            seed = data["world"]["seed"]

            self.world = World(seed)

            self.world.load_tree_data(
                data["world"]["tree_hp"]
            )

            self.player = Player(
                data["player"]["x"],
                data["player"]["y"]
            )

            self.player.inventory.wood = data["player"]["wood"]
            self.player.health = data["player"]["health"]

            self.camera = Camera()
            self.screen = "game"

            self.show_message("МИР ЗАГРУЖЕН")

        except (KeyError, ValueError, TypeError, OSError, json.JSONDecodeError):
            self.show_message("ОШИБКА ЗАГРУЗКИ СОХРАНЕНИЯ")

    def save_game(self):
        if self.world is None or self.player is None:
            return False

        data = {
            "world": self.world.save_data(),
            "player": {
                "x": self.player.x,
                "y": self.player.y,
                "wood": self.player.inventory.wood,
                "health": self.player.health
            }
        }

        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)

            self.show_message("МИР СОХРАНЕН")
            return True

        except OSError:
            self.show_message("ОШИБКА СОХРАНЕНИЯ")
            return False

    # ========================================================
    # РУБКА ДЕРЕВЬЕВ
    # ========================================================

    def chop_tree(self):
        if self.player is None or self.world is None:
            return

        if not self.player.axe.swing():
            return

        mouse_x, mouse_y = pygame.mouse.get_pos()

        world_mouse_x = mouse_x + self.camera.x
        world_mouse_y = mouse_y + self.camera.y

        # Проверяем деревья рядом с игроком
        for tree in self.world.trees:
            if not tree.alive:
                continue

            distance = math.hypot(
                tree.x - self.player.rect.centerx,
                tree.ground_y - self.player.rect.centery
            )

            if distance > 85:
                continue

            tree_rect = tree.get_rect()

            # Проверяем направление и расстояние до дерева
            if self.player.direction > 0:
                if tree.x < self.player.rect.centerx - 5:
                    continue
            else:
                if tree.x > self.player.rect.centerx + 5:
                    continue

            if (
                tree_rect.left - 20 <= world_mouse_x <= tree_rect.right + 20
                and tree_rect.top - 20 <= world_mouse_y <= tree_rect.bottom + 20
            ):
                destroyed = tree.hit()

                if destroyed:
                    wood_amount = tree.height * 2
                    self.player.inventory.add_wood(wood_amount)

                    self.show_message(
                        f"+{wood_amount} {self.t('wood')}"
                    )

                break

    # ========================================================
    # HUD
    # ========================================================

    def draw_hud(self):
        if self.player is None:
            return

        # Здоровье
        x = 25
        y = 25

        draw_text(
            SCREEN,
            self.t("health"),
            get_font(17, True),
            WHITE,
            (x + 65, y)
        )

        bar = pygame.Rect(x, y + 15, 180, 15)

        pygame.draw.rect(SCREEN, (35, 38, 32), bar)

        fill = int(
            bar.width * self.player.health / self.player.max_health
        )

        pygame.draw.rect(
            SCREEN,
            (147, 67, 54),
            (bar.x, bar.y, fill, bar.height)
        )

        pygame.draw.rect(SCREEN, WHITE, bar, 1)

        # Количество древесины
        draw_text(
            SCREEN,
            f"{self.t('wood')}: {self.player.inventory.wood}",
            get_font(19, True),
            WHITE,
            (WIDTH - 130, 40)
        )

        # Инвентарь
        self.player.inventory.draw(
            SCREEN,
            self.settings.get("language")
        )

        # Прицел
        mouse = pygame.mouse.get_pos()

        pygame.draw.circle(
            SCREEN,
            (225, 225, 190),
            mouse,
            7,
            1
        )

        pygame.draw.line(
            SCREEN,
            WHITE,
            (mouse[0] - 11, mouse[1]),
            (mouse[0] + 11, mouse[1]),
            1
        )

        pygame.draw.line(
            SCREEN,
            WHITE,
            (mouse[0], mouse[1] - 11),
            (mouse[0], mouse[1] + 11),
            1
        )

    # ========================================================
    # ПАУЗА
    # ========================================================

    def draw_pause(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 175))

        SCREEN.blit(overlay, (0, 0))

        draw_text(
            SCREEN,
            self.t("pause"),
            get_font(55, True),
            WHITE,
            (WIDTH // 2, 205)
        )

        for button in self.pause_buttons.values():
            button.draw(SCREEN)

    def pause_click(self, pos):
        if self.pause_buttons["continue"].clicked(pos):
            self.screen = "game"

        elif self.pause_buttons["save"].clicked(pos):
            self.save_game()

        elif self.pause_buttons["menu"].clicked(pos):
            self.save_game()
            self.screen = "menu"

    # ========================================================
    # ОБРАБОТКА МЕНЮ
    # ========================================================

    def menu_click(self, pos):
        if self.menu_buttons["new"].clicked(pos):
            self.new_game()

        elif self.menu_buttons["continue"].clicked(pos):
            self.continue_game()

        elif self.menu_buttons["settings"].clicked(pos):
            self.screen = "settings"

        elif self.menu_buttons["exit"].clicked(pos):
            self.running = False

    def graphics_click(self, pos):
        x, y = pos

        if WIDTH // 2 + 140 <= x <= WIDTH // 2 + 210:
            direction = -1

        elif WIDTH // 2 + 350 <= x <= WIDTH // 2 + 430:
            direction = 1

        else:
            return

        if 235 <= y <= 310:
            options = ["1280x720", "1600x900", "1920x1080"]

            current = options.index(
                self.settings.get("resolution")
            )

            self.settings.set(
                "resolution",
                options[(current + direction) % len(options)]
            )

        elif 335 <= y <= 410:
            self.settings.set(
                "fullscreen",
                not self.settings.get("fullscreen")
            )

        elif 435 <= y <= 510:
            options = ["low", "medium", "high"]

            current = options.index(
                self.settings.get("quality")
            )

            self.settings.set(
                "quality",
                options[(current + direction) % len(options)]
            )

    # ========================================================
    # СОБЫТИЯ
    # ========================================================

    def handle_events(self):
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:

                    if self.screen == "settings":
                        self.screen = "menu"

                    elif self.screen == "game":
                        self.screen = "pause"

                    elif self.screen == "pause":
                        self.screen = "game"

                    else:
                        self.running = False

                if self.screen == "game" and self.player:

                    if event.key == pygame.K_SPACE:
                        self.player.jump()

                    if event.key == pygame.K_1:
                        self.player.inventory.selected = 0

                    if event.key == pygame.K_2:
                        self.player.inventory.selected = 1

                if self.screen == "game":
                    if event.key == pygame.K_LEFT:
                        self.player.inventory.change_slot(-1)

                    elif event.key == pygame.K_RIGHT:
                        self.player.inventory.change_slot(1)

            if event.type == pygame.MOUSEWHEEL:

                if self.screen == "game" and self.player:
                    self.player.inventory.change_slot(event.y * -1)

            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    pos = event.pos

                    if self.screen == "menu":
                        self.menu_click(pos)

                    elif self.screen == "settings":

                        if self.back_button.clicked(pos):
                            self.screen = "menu"

                        elif self.apply_button.clicked(pos):

                            if self.settings.save():
                                self.apply_display()
                                self.show_message(self.t("saved"))

                            else:
                                self.show_message("ОШИБКА СОХРАНЕНИЯ")

                        else:
                            for key, button in self.tabs.items():
                                if button.clicked(pos):
                                    self.tab = key

                            if self.tab == "language":

                                languages = [
                                    ("ru", 280),
                                    ("uk", 365),
                                    ("en", 450)
                                ]

                                for code, y in languages:
                                    rect = pygame.Rect(
                                        WIDTH // 2 - 100,
                                        y - 25,
                                        350,
                                        55
                                    )

                                    if rect.collidepoint(pos):
                                        self.settings.set("language", code)
                                        self.create_buttons()

                            elif self.tab == "graphics":
                                self.graphics_click(pos)

                            elif self.tab == "sound":

                                for key, y in [
                                    ("music", 320),
                                    ("effects", 460)
                                ]:

                                    rect = pygame.Rect(
                                        WIDTH // 2 - 110,
                                        y - 15,
                                        400,
                                        35
                                    )

                                    if rect.collidepoint(pos):
                                        value = int(
                                            (pos[0] - rect.x)
                                            / rect.width * 100
                                        )

                                        self.settings.set(
                                            key,
                                            max(0, min(100, value))
                                        )

                    elif self.screen == "pause":
                        self.pause_click(pos)

                    elif self.screen == "game":

                        if self.player.inventory.selected == 0:
                            self.chop_tree()

            if event.type == pygame.MOUSEBUTTONDOWN:

                if (
                    event.button == 1
                    and self.screen == "game"
                    and self.player
                ):
                    pass

    # ========================================================
    # ОБНОВЛЕНИЕ
    # ========================================================

    def update(self, dt):
        self.forest.update(dt)

        if self.message_timer > 0:
            self.message_timer -= dt

        mouse = pygame.mouse.get_pos()

        buttons = (
            list(self.menu_buttons.values())
            if self.screen == "menu"
            else list(self.tabs.values()) + [
                self.back_button,
                self.apply_button
            ]
        )

        for button in buttons:
            button.update(mouse, dt)

        if self.screen == "pause":
            for button in self.pause_buttons.values():
                button.update(mouse, dt)

        if self.screen == "game" and self.world and self.player:
            self.game_time += dt

            self.player.update(self.world, dt)

            self.camera.update(
                self.player,
                self.world,
                dt
            )

            for tree in self.world.trees:
                tree.update(dt)

    # ========================================================
    # ОТРИСОВКА ИГРЫ
    # ========================================================

    def draw_game(self):
        if self.world is None or self.player is None:
            return

        self.world.draw(
            SCREEN,
            self.camera,
            self.settings.get("quality"),
            self.game_time
        )

        self.player.draw(
            SCREEN,
            self.camera
        )

        self.draw_hud()

    # ========================================================
    # ГЛАВНАЯ ОТРИСОВКА
    # ========================================================

    def draw(self):
        if self.screen in ("menu", "settings"):
            self.forest.draw(
                SCREEN,
                self.settings.get("quality")
            )

            if self.screen == "menu":
                self.draw_menu()

            elif self.screen == "settings":
                self.draw_settings()

        elif self.screen == "game":
            self.draw_game()

        elif self.screen == "pause":
            self.draw_game()
            self.draw_pause()

        self.draw_message()

        pygame.display.flip()

    # ========================================================
    # ЗАПУСК
    # ========================================================

    def run(self):
        while self.running:
            dt = min(CLOCK.tick(FPS) / 1000, 0.05)

            self.handle_events()
            self.update(dt)
            self.draw()

        pygame.quit()
        sys.exit()


# ============================================================
# START
# ============================================================

if __name__ == "__main__":
    game = WildernessGame()
    game.run()
