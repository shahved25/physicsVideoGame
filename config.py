"""Configuration constants for the projectile physics game."""

# Screen and timing
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60
TIME_STEP = 1.0 / FPS

# Launcher setup
LAUNCH_ORIGIN = (110.0, SCREEN_HEIGHT - 110.0)
MIN_LAUNCH_SPEED = 180.0
MAX_LAUNCH_SPEED = 800.0
DEFAULT_LAUNCH_SPEED = 420.0
DEFAULT_LAUNCH_ANGLE_DEG = 42.0

# Physics constants
# Using pixel units keeps this simple for class demos.
GRAVITY = 540.0  # pixels per second squared
DRAG_COEFFICIENT = 0.0009  # proportional to speed squared
RESTITUTION = 0.65  # bounciness (0 to 1)
SURFACE_FRICTION = 0.86  # tangential damping on bounce
STOP_SPEED_THRESHOLD = 40.0
MAX_BOUNCES = 8

# Projectile properties
PROJECTILE_RADIUS = 14
PROJECTILE_MASS = 1.0

# UI and gameplay
BACKGROUND_COLOR = (18, 22, 33)
GROUND_COLOR = (66, 93, 120)
PROJECTILE_COLOR = (255, 196, 94)
PROJECTILE_TRAIL_COLOR = (245, 137, 84)
TARGET_COLOR = (95, 222, 147)
TARGET_HIT_COLOR = (67, 115, 88)
TEXT_COLOR = (236, 240, 245)
AIM_LINE_COLOR = (120, 178, 255)

TARGET_RADIUS = 24
TARGET_POSITIONS = [
    (760.0, SCREEN_HEIGHT - 120.0),
    (860.0, SCREEN_HEIGHT - 220.0),
    (650.0, SCREEN_HEIGHT - 310.0),
]

GROUND_Y = SCREEN_HEIGHT - 85.0

# Display of potential energy uses this zero level
POTENTIAL_REFERENCE_Y = GROUND_Y
