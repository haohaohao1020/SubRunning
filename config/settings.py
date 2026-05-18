import pygame

pygame.init()

SCREEN_WIDTH = 480
SCREEN_HEIGHT = 800
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)

TRACK_COUNT = 3
TRACK_WIDTH = SCREEN_WIDTH // TRACK_COUNT
TRACK_POSITIONS = [TRACK_WIDTH * i + TRACK_WIDTH // 2 for i in range(TRACK_COUNT)]

FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (80, 80, 80)
LIGHT_GRAY = (200, 200, 200)
BLUE = (0, 150, 255)
GREEN = (0, 255, 100)
RED = (255, 50, 50)
YELLOW = (255, 215, 0)
ORANGE = (255, 140, 0)
PURPLE = (148, 0, 211)
CYAN = (0, 255, 255)
PINK = (255, 105, 180)
BROWN = (139, 69, 19)
SKY_BLUE = (135, 206, 235)
DARK_BLUE = (25, 25, 112)

INITIAL_SPEED = 5
MAX_SPEED = 15
SPEED_INCREMENT = 0.5
SPEED_INCREMENT_DISTANCE = 500

PLAYER_WIDTH = 50
PLAYER_HEIGHT = 80
PLAYER_JUMP_FORCE = -18
PLAYER_DOUBLE_JUMP_FORCE = -15
GRAVITY = 0.8
GROUND_Y = SCREEN_HEIGHT - 150
CROUCH_HEIGHT = 40

COIN_SIZE = 30
COIN_VALUE = 10
COMBO_BONUS = 5
COMBO_TIMEOUT = 1000

OBSTACLE_SPAWN_RATE = 0.02
TRAIN_SPAWN_RATE = 0.008

MAGNET_DURATION = 8000
MAGNET_RANGE = 200

SHIELD_DURATION = 10000

SHOES_DURATION = 6000
SHOES_JUMP_MULTIPLIER = 1.5

JETPACK_DURATION = 7000
JETPACK_HEIGHT = 300

DOUBLE_SCORE_DURATION = 10000

HOVERBOARD_DURATION = 5000

ITEM_SPAWN_RATE = 0.005

PURSUIT_INITIAL_DISTANCE = 800
PURSUIT_MIN_DISTANCE = 100
PURSUIT_SPEED_FACTOR = 0.001

SAVE_FILE = "game_save.txt"

FONT_SMALL = 24
FONT_MEDIUM = 36
FONT_LARGE = 48
FONT_TITLE = 72

pygame.font.init()
font_cache = {}

def get_font(size):
    if size not in font_cache:
        font_names = ['simhei', 'microsoftyahei', 'simsun', 'arial']
        for font_name in font_names:
            try:
                font_cache[size] = pygame.font.SysFont(font_name, size)
                break
            except:
                continue
        if size not in font_cache:
            font_cache[size] = pygame.font.Font(None, size)
    return font_cache[size]

pygame.mixer.init()
sound_enabled = True

def toggle_sound():
    global sound_enabled
    sound_enabled = not sound_enabled
    if not sound_enabled:
        pygame.mixer.pause()
    else:
        pygame.mixer.unpause()
