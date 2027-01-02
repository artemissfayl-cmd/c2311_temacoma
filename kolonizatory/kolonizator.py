import pygame
import random
import math
import sys
import os
import keyboard

from pynput import mouse

pygame.init()

allowed_keys = {'1','2', '3', '4', '5', '6', '7', '8', '9', '0', 'enter', }

def filter_keys(event):
    if event.name in allowed_keys:
        return True
    return False

keyboard.hook(filter_keys, suppress=True)
mouse_listener = mouse.Listener(suppress=True)
mouse_listener.start()

FPS = 120
PASSWORD = "1111111111"

MUSIC_VOLUME = 10.0

CAT_SIZE = 250
MAX_CATS = 75
INITIAL_CATS = 20

CAT_MIN_SPEED = 10
CAT_MAX_SPEED = 20

SPAWN_INTERVAL = 500

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BACKGROUND_PATH = os.path.join(BASE_DIR, "cat_bg.jpg")
CAT_PATH = os.path.join(BASE_DIR, "cat_sprite.png")
MUSIC_PATH = os.path.join(BASE_DIR, "music.mp3")
ICON_PATH = os.path.join(BASE_DIR, "logo.ico")

pygame.display.set_caption("британские колонизаторы")

fullscreen = True

screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)

WIDTH, HEIGHT = screen.get_size()

clock = pygame.time.Clock()


def get_font(size, bold=False):
    return pygame.font.SysFont("arial", size, bold=bold)

def resource_path(filename):
    if getattr(sys, "frozen", False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))

    return os.path.join(base_path, filename)

TITLE_FONT = get_font(35, True)
INPUT_FONT = get_font(28)
ERROR_FONT = get_font(23, True)
SMALL_FONT = get_font(17)


try:
    background_original = pygame.image.load(
        BACKGROUND_PATH
    ).convert()

    bg_w, bg_h = background_original.get_size()

    scale = max(
        WIDTH / bg_w,
        HEIGHT / bg_h
    )

    new_size = (
        int(bg_w * scale),
        int(bg_h * scale)
    )

    background = pygame.transform.smoothscale(
        background_original,
        new_size
    )

    x = (new_size[0] - WIDTH) // 2
    y = (new_size[1] - HEIGHT) // 2

    background = background.subsurface(
        (x, y, WIDTH, HEIGHT)
    ).copy()

except Exception as error:
    print("Ошибка загрузки фона:", error)

    background = pygame.Surface((WIDTH, HEIGHT))
    background.fill((50, 65, 75))

# Затемнение фона
dark_overlay = pygame.Surface((WIDTH, HEIGHT))
dark_overlay.fill((0, 0, 0))
dark_overlay.set_alpha(65)


try:
    cat_original = pygame.image.load(
        CAT_PATH
    ).convert_alpha()

    cat_original = pygame.transform.smoothscale(
        cat_original,
        (CAT_SIZE, CAT_SIZE)
    )

except Exception as error:
    print("Ошибка загрузки кота:", error)

    cat_original = pygame.Surface(
        (CAT_SIZE, CAT_SIZE),
        pygame.SRCALPHA
    )

    pygame.draw.circle(
        cat_original,
        (230, 180, 120),
        (CAT_SIZE // 2, CAT_SIZE // 2),
        100
    )


try:
    if pygame.mixer.get_init():

        if os.path.exists(MUSIC_PATH):

            pygame.mixer.music.load(MUSIC_PATH)

            pygame.mixer.music.set_volume(
                max(0.0, min(1.0, MUSIC_VOLUME))
            )

            pygame.mixer.music.play(-1)

        else:
            print("music.mp3 не найден.")

except pygame.error as error:
    print("Ошибка музыки:", error)


class Cat:

    def __init__(self, random_position=True):

        if random_position:

            self.x = random.randint(0, WIDTH)
            self.y = random.randint(0, HEIGHT)

        else:

            side = random.choice([
                "left",
                "right",
                "top",
                "bottom"
            ])

            if side == "left":
                self.x = -CAT_SIZE
                self.y = random.randint(0, HEIGHT)

            elif side == "right":
                self.x = WIDTH + CAT_SIZE
                self.y = random.randint(0, HEIGHT)

            elif side == "top":
                self.x = random.randint(0, WIDTH)
                self.y = -CAT_SIZE

            else:
                self.x = random.randint(0, WIDTH)
                self.y = HEIGHT + CAT_SIZE

        direction = random.uniform(0, math.pi * 2)

        speed = random.uniform(
            CAT_MIN_SPEED,
            CAT_MAX_SPEED
        )

        self.speed_x = math.cos(direction) * speed
        self.speed_y = math.sin(direction) * speed

        self.angle = random.uniform(-15, 15)

        self.rotation_speed = random.uniform(-0.5, 0.5)

        self.flip = self.speed_x < 0

        self.image = cat_original

    def update(self, dt):

        multiplier = dt / 16.67

        self.x += self.speed_x * multiplier
        self.y += self.speed_y * multiplier

        self.angle += self.rotation_speed * multiplier

        if self.x < -CAT_SIZE:
            self.x = WIDTH + CAT_SIZE

        elif self.x > WIDTH + CAT_SIZE:
            self.x = -CAT_SIZE

        if self.y < -CAT_SIZE:
            self.y = HEIGHT + CAT_SIZE

        elif self.y > HEIGHT + CAT_SIZE:
            self.y = -CAT_SIZE

    def draw(self, surface):

        image = pygame.transform.flip(
            self.image,
            self.flip,
            False
        )

        rotated = pygame.transform.rotate(
            image,
            self.angle
        )

        rect = rotated.get_rect(
            center=(int(self.x), int(self.y))
        )

        surface.blit(rotated, rect)


cats = []

for _ in range(INITIAL_CATS):
    cats.append(Cat())

spawn_timer = 0


password_text = ""

input_rect = pygame.Rect(
    WIDTH // 2 - 180,
    HEIGHT // 2 + 75,
    360,
    55
)

active_input = True

error_message = ""
error_timer = 0


def draw_center_text(surface, text, font, color, y):

    rendered = font.render(
        text,
        True,
        color
    )

    rect = rendered.get_rect(
        center=(WIDTH // 2, y)
    )

    surface.blit(rendered, rect)


running = True

def unlock():

    global running
    global password_text
    global error_message
    global error_timer

    if password_text == PASSWORD:

        if pygame.mixer.get_init():
            pygame.mixer.music.stop()

        running = False

    else:

        error_message = "не пытайся, у тебя все равно ничего не выйдет"
        error_timer = 300
        password_text = ""


while running:

    dt = min(clock.tick(FPS), 50)


    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            elif event.key == pygame.K_F11:

                fullscreen = not fullscreen

                if fullscreen:

                    screen = pygame.display.set_mode(
                        (0, 0),
                        pygame.FULLSCREEN
                    )

                else:

                    screen = pygame.display.set_mode(
                        (1280, 720),
                        pygame.RESIZABLE
                    )

                WIDTH, HEIGHT = screen.get_size()

                input_rect.center = (
                    WIDTH // 2,
                    HEIGHT // 2 + 102
                )

                # Обновление фона и затемнения при смене режима
                dark_overlay = pygame.Surface((WIDTH, HEIGHT))
                dark_overlay.fill((0, 0, 0))
                dark_overlay.set_alpha(65)

                try:
                    background_scaled = pygame.transform.smoothscale(
                        background_original,
                        (
                            int(background_original.get_width() * max(
                                WIDTH / background_original.get_width(),
                                HEIGHT / background_original.get_height()
                            )),
                            int(background_original.get_height() * max(
                                WIDTH / background_original.get_width(),
                                HEIGHT / background_original.get_height()
                            ))
                        )
                    )

                    bg_x = (background_scaled.get_width() - WIDTH) // 2
                    bg_y = (background_scaled.get_height() - HEIGHT) // 2

                    background = background_scaled.subsurface(
                        (bg_x, bg_y, WIDTH, HEIGHT)
                    ).copy()

                except Exception:
                    pass

            elif event.key == pygame.K_RETURN:
                unlock()

            elif event.key == pygame.K_BACKSPACE:
                password_text = password_text[:-1]

            else:

                if event.unicode.isprintable():

                    if len(password_text) < 32:
                        password_text += event.unicode


    spawn_timer += dt

    while spawn_timer >= SPAWN_INTERVAL:

        if len(cats) < MAX_CATS:
            cats.append(Cat(random_position=False))

        spawn_timer -= SPAWN_INTERVAL

    for cat in cats:
        cat.update(dt)


    screen.blit(background, (0, 0))
    screen.blit(dark_overlay, (0, 0))


    for cat in cats:
        cat.draw(screen)


    draw_center_text(
        screen,
        "ваш пк был колонизирован британскими захватчиками,",
        TITLE_FONT,
        (0, 0, 0),
        HEIGHT // 2 - 75
    )

    draw_center_text(
        screen,
        "что бы освободить его пишите @AteriscodesBot",
        TITLE_FONT,
        (0, 0, 0),
        HEIGHT // 2 - 30
    )

    pygame.draw.rect(
        screen,
        (255, 255, 255),
        input_rect,
        border_radius=8
    )

    pygame.draw.rect(
        screen,
        (0, 0, 0),
        input_rect,
        2,
        border_radius=8
    )

    shown_password = (
        "*" * len(password_text)
        if password_text
        else ""
    )

    password_surface = INPUT_FONT.render(
        shown_password,
        True,
        (0, 0, 0)
    )

    screen.blit(
        password_surface,
        (input_rect.x + 12, input_rect.y + 11)
    )

    if error_timer > 0:

        error_timer -= dt

        draw_center_text(
            screen,
            error_message,
            ERROR_FONT,
            (255, 40, 40),
            HEIGHT // 2 + 155
        )

    hint = SMALL_FONT.render(
        "",
        True,
        (255, 255, 255)
    )

    screen.blit(
        hint,
        (15, HEIGHT - 30)
    )

    pygame.display.flip()

try:
    pygame.mixer.music.stop()
except pygame.error:
    pass

pygame.quit()
sys.exit()
