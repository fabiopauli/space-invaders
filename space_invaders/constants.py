"""Constants for Space Invaders Epic Edition"""

import pygame

# Screen
WIDTH, HEIGHT = 800, 600
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
PURPLE = (255, 0, 255)
ORANGE = (255, 165, 0)

# Initialize fonts (will be set in main)
FONT = None
BIG_FONT = None
TITLE_FONT = None

# Game settings
PLAYER_SPEED = 6
BULLET_COOLDOWN = 15
ENEMY_ROWS = 5
ENEMY_COLS = 11
ENEMY_SPEED_BASE = 30
