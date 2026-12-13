#!/usr/bin/env python3

import array
import math
import os
import queue
import random
import threading

import pygame
import rospy
from std_msgs.msg import Int64, String

from robotinfo_msgs.msg import GameUserMsg
from robotinfo_msgs.srv import (GetUserScore, GetUserScoreResponse,
                                SetGameDifficulty, SetGameDifficultyResponse)


SCREEN_WIDTH, SCREEN_HEIGHT = 1280, 720
FPS = 60
MAX_DT = 0.05
TITLE = "Robo Rescue: Battery Run"

BEST_SCORE_FILE = os.path.join(os.environ.get("ROS_HOME", os.path.expanduser("~/.ros")), "robo_rescue_best_score.txt")

STATE_WELCOME = "welcome"
STATE_PLAYING = "playing"
STATE_GAME_OVER = "game over"
STATE_PAUSED = "paused"

USER_TOPIC = "/user_information"
CONTROL_TOPIC = "/keyboard_control"
RESULT_TOPIC = "/result_information"
SCORE_SERVICE = "/user_score"
DIFFICULTY_SERVICE = "/difficulty"
PARAM_USER_NAME = "~user_name"
PARAM_PLAYER_COLOR = "~change_player_color"
PARAM_SCREEN = "~screen_param"
PARAM_CHECK_PERIOD = 0.5
PHASE_OF_STATE = {STATE_WELCOME: "phase1", STATE_PLAYING: "phase2",
                  STATE_PAUSED: "phase2", STATE_GAME_OVER: "phase3"}
UNKNOWN_USER_SCORE = -1
DIRECTION_COMMANDS = {"UP": (0, -1), "DOWN": (0, 1), "LEFT": (-1, 0), "RIGHT": (1, 0)}
RELEASE_PREFIX = "RELEASE_"

TITLE_FONT_SIZE = 140
HEADING_FONT_SIZE = 72
TEXT_FONT_SIZE = 36
OVERLAY_ALPHA = 170
PROMPT_BLINK_PERIOD = 500

WORLD_WIDTH, WORLD_HEIGHT = 4000, 3000
WALL_THICKNESS = 40
TILE_SIZE = 80
STRIPE_WIDTH = 20
MARKING_WIDTH = 6

PURPLE = (128, 0, 200)
PURPLE_LIGHT = (190, 120, 245)
PLAYER_COLOURS = {1: ((205, 30, 50), (255, 130, 140)),
                  2: (PURPLE, PURPLE_LIGHT),
                  3: ((30, 80, 220), (120, 170, 255))}
PLAYER_COLOUR_NAMES = {1: "red", 2: "purple", 3: "blue"}
DEFAULT_PLAYER_COLOUR = 2
FLOOR = (30, 32, 40)
GRID = (42, 45, 56)
WALL = (70, 74, 88)
MARKING = (78, 70, 30)
HAZARD_YELLOW = (240, 200, 20)
MACHINE_GREY = (120, 125, 135)
MACHINE_DARK = (62, 66, 78)
CRATE_BROWN = (150, 105, 60)
CRATE_DARK = (96, 64, 34)
CONVEYOR_DARK = (50, 52, 60)
CONVEYOR_STRIPE = (82, 86, 98)
PILLAR_GREY = (160, 160, 150)
LIGHT_GREEN = (70, 220, 110)
LIGHT_RED = (235, 70, 70)
LIGHT_OFF = (40, 44, 52)
DRONE_RED = (220, 40, 40)
DRONE_DARK = (120, 20, 25)
ROTOR_GREY = (150, 155, 165)
BATTERY_YELLOW = (255, 220, 0)
BATTERY_DARK = (125, 95, 0)
SHIELD_CYAN = (70, 220, 255)
SHIELD_DARK = (20, 90, 125)
WHITE = (255, 255, 255)
TEXT_GREY = (190, 195, 210)
BLACK = (0, 0, 0)

PLAYER_SIZE = 40
PLAYER_SPEED = 260
PLAYER_TURN_SPEED = 14
PLAYER_LIVES = 3
INVINCIBLE_TIME = 1.5
INVINCIBLE_BLINK = 100
DASH_SPEED = 2.6 * PLAYER_SPEED
DASH_TIME = 0.18
DASH_COOLDOWN = 2.5
DASH_TRAIL_TIME = 0.25

CAMERA_SMOOTHING = 8

CRATE_SIZE = 80
BLINK_PERIOD = 600

DRONE_RADIUS = 16
DRONE_SPEED = 150
DRONE_CHASE_SPEED = 185
DRONE_START_COUNT = 10
CHASE_RANGE = 350
LOSE_RANGE = 500
SEARCH_TIME = 3.0
NOTICE_COOLDOWN = 2.0
SCAN_TURN_SPEED = 3.0
ROTOR_SPIN_SPEED = 25

DRONE_PATROL = "patrol"
DRONE_CHASE = "chase"
DRONE_SEARCH = "search"
DRONE_FLEE = "flee"

DEPOT_AREA = pygame.Rect(3160, 2260, 800, 700)
CHARGING_PADS = [(3480, 2560), (3640, 2730), (3460, 2800)]
CHARGING_PAD_RADIUS = 36
BIG_BATTERY_POINTS = 30
BIG_BATTERY_SIZE = 44
BIG_BATTERY_INTERVAL = 8.0
DEPOT_GREEN = (60, 230, 120)
BAY_FLOOR = (44, 47, 58)

BOSS_RADIUS = 30
BOSS_HEALTH = 3
BOSS_HOVER_SPEED = 90
BOSS_HOVER_RADIUS = 160
BOSS_SIGHT = 600
BOSS_LEASH = DEPOT_AREA.inflate(500, 500)
BOSS_AIM_TIME = 1.0
BOSS_LOCK_TIME = 0.35
BOSS_CHARGE_SPEED = 720
BOSS_CHARGE_DISTANCE = 1100
BOSS_STUN_TIME = 2.2
BOSS_RECOVER_TIME = 1.0
BOSS_POINTS = 200
BOSS_RESPAWN_TIME = 45.0
BOSS_HOVER, BOSS_AIM, BOSS_CHARGE, BOSS_STUNNED, BOSS_RECOVER = "hover", "aim", "charge", "stunned", "recover"
BOSS_ORANGE = (255, 120, 30)
BOSS_DARK = (120, 40, 10)

BELT_SPEED = 150
BELT_WIDTH = 100
CHEVRON_GAP = 40

PRESS_LENGTH = 80
HOUSING_DEPTH = 50
PRESS_OPEN_TIME = 2.2
PRESS_WARN_TIME = 0.8
PRESS_CLOSE_TIME = 0.1
PRESS_SHUT_TIME = 0.4
PRESS_OPENING_TIME = 0.6
PRESS_CYCLE = PRESS_OPEN_TIME + PRESS_WARN_TIME + PRESS_CLOSE_TIME + PRESS_SHUT_TIME + PRESS_OPENING_TIME
LIGHT_AMBER = (255, 170, 30)

VENT_SIZE = 90
STEAM_RADIUS = 125
VENT_IDLE_TIME = 4.0
VENT_STEAM_TIME = 5.0
VENT_CYCLE = VENT_IDLE_TIME + VENT_STEAM_TIME
STEAM_WHITE = (225, 230, 240)

SPAWN_SAFE_DISTANCE = 400
SPAWN_MARGIN = 20

BATTERY_COUNT = 8
BATTERY_SIZE = 32
BATTERY_SPACING = 300
BATTERY_PULSE_SPEED = 4
BATTERY_POINTS = 10
SURVIVAL_POINTS_PER_SECOND = 1
POPUP_TIME = 1.0
POPUP_RISE = 40

SHIELD_SIZE = 32
SHIELD_TIME = 6.0
SHIELD_WARNING_TIME = 1.5
SHIELD_SPAWN_DELAY = 12.0
SHIELD_RADIUS = 30
DRONE_POINTS = 25
SHIELD_KILL_BONUS = 3.0
SHIELD_MAX_TIME = 12.0
DRONE_RESPAWN_TIME = 12.0

SAMPLE_RATE = 22050
SOUND_VOLUME = 0.3
ALERT_SOUND_GAP = 0.6

PARTICLE_TIME = 0.6
PARTICLE_DRAG = 4.0
SHAKE_TIME = 0.3
SHAKE_STRENGTH = 7

HUD_HEIGHT = 44
HUD_ALPHA = 150
ARROW_MARGIN = 34
ARROW_SIZE = 14
DASH_METER_X = 190
DASH_METER_WIDTH = 60
SHIELD_HUD_X = SCREEN_WIDTH // 2 + 110

POINTS_PER_LEVEL = 50
DIFFICULTIES = {"easy": {"drones": 6, "speed": 0.85},
                "medium": {"drones": DRONE_START_COUNT, "speed": 1.0},
                "hard": {"drones": 14, "speed": 1.15}}
DEFAULT_DIFFICULTY = "medium"
LEVEL_SPEED_FACTOR = 1.10
DRONE_MAX_SPEED = 0.95 * PLAYER_SPEED
DRONE_MAX_COUNT = 24
LEVEL_BANNER_TIME = 1.5

MINIMAP_SCALE = 1 / 20
MINIMAP_MARGIN = 10
MINIMAP_ALPHA = 230
RADAR_RANGE = 300
HIT_FLASH_TIME = 0.3
HIT_FLASH_ALPHA = 110


def clamp(value, low, high):
    return max(low, min(high, value))


def random_direction():
    angle = random.uniform(0, math.tau)
    return pygame.Vector2(math.cos(angle), math.sin(angle))


def move_and_collide(pos, rect, step, bounds, obstacles):
    pos.x += step.x
    rect.centerx = round(pos.x)
    hit_x = False
    if rect.left < bounds.left:
        rect.left, hit_x = bounds.left, True
    elif rect.right > bounds.right:
        rect.right, hit_x = bounds.right, True
    for obstacle in obstacles:
        if rect.colliderect(obstacle.rect):
            if step.x > 0:
                rect.right = obstacle.rect.left
            elif step.x < 0:
                rect.left = obstacle.rect.right
            hit_x = True
    if hit_x:
        pos.x = rect.centerx

    pos.y += step.y
    rect.centery = round(pos.y)
    hit_y = False
    if rect.top < bounds.top:
        rect.top, hit_y = bounds.top, True
    elif rect.bottom > bounds.bottom:
        rect.bottom, hit_y = bounds.bottom, True
    for obstacle in obstacles:
        if rect.colliderect(obstacle.rect):
            if step.y > 0:
                rect.bottom = obstacle.rect.top
            elif step.y < 0:
                rect.top = obstacle.rect.bottom
            hit_y = True
    if hit_y:
        pos.y = rect.centery

    return hit_x, hit_y


def line_crosses_circle(start, end, centre, radius):
    segment = end - start
    length_squared = segment.length_squared()
    t = 0.0 if length_squared == 0 else clamp((centre - start).dot(segment) / length_squared, 0, 1)
    return (start + segment * t).distance_to(centre) < radius


def random_free_position(size, obstacles, bounds, away_from, min_distance):
    best, best_distance = None, -1
    for _ in range(200):
        area = pygame.Rect(0, 0, size + 2 * SPAWN_MARGIN, size + 2 * SPAWN_MARGIN)
        area.center = (random.randint(bounds.left + area.width // 2, bounds.right - area.width // 2),
                       random.randint(bounds.top + area.height // 2, bounds.bottom - area.height // 2))
        if area.collidelist(NO_SPAWN_ZONES) != -1 or any(area.colliderect(obstacle.rect) for obstacle in obstacles):
            continue
        spot = pygame.Vector2(area.center)
        distance = spot.distance_to(away_from)
        if distance >= min_distance:
            return spot
        if distance > best_distance:
            best, best_distance = spot, distance
    return best


def load_best_score():
    try:
        with open(BEST_SCORE_FILE) as file:
            return max(0, int(file.read().strip()))
    except (OSError, ValueError):
        return 0


def save_best_score(score):
    try:
        os.makedirs(os.path.dirname(BEST_SCORE_FILE), exist_ok=True)
        with open(BEST_SCORE_FILE, "w") as file:
            file.write(str(score))
    except OSError:
        pass


SOUND_EFFECTS = {
    "battery":   ([[(660, 660, 0.07, "sine"), (990, 990, 0.14, "sine")]], 0.7),
    "big battery": ([[(523, 523, 0.07, "sine"), (659, 659, 0.07, "sine"), (784, 784, 0.07, "sine"),
                      (1046, 1046, 0.2, "sine")]], 0.7),
    "dash":      ([[(2400, 500, 0.2, "noise")]], 0.5),
    "alert":     ([[(880, 880, 0.06, "sine"), (0, 0, 0.03, "sine"), (1175, 1175, 0.09, "sine")]], 0.45),
    "hit":       ([[(220, 70, 0.3, "triangle")], [(900, 150, 0.22, "noise")]], 0.8),
    "shield":    ([[(523, 1046, 0.4, "sine")], [(784, 1568, 0.4, "sine")]], 0.45),
    "smash":     ([[(1600, 120, 0.35, "noise")], [(130, 45, 0.3, "sine")]], 0.85),
    "press":     ([[(95, 40, 0.3, "sine")], [(500, 90, 0.25, "noise")]], 0.9),
    "steam":     ([[(900, 500, 1.0, "noise", 0.35)]], 0.4),
    "boss warn": ([[(196, 392, 0.55, "triangle", 0.15)]], 0.4),
    "boss crash": ([[(75, 35, 0.45, "sine")], [(700, 70, 0.4, "noise")]], 1.0),
    "boss":      ([[(1200, 70, 0.9, "noise")], [(392, 392, 0.12, "sine"), (523, 523, 0.12, "sine"),
                                                (784, 784, 0.35, "sine")]], 0.9),
    "level":     ([[(523, 523, 0.09, "sine"), (659, 659, 0.09, "sine"), (784, 784, 0.09, "sine"),
                    (1046, 1046, 0.25, "sine")]], 0.6),
    "game over": ([[(392, 392, 0.18, "triangle"), (330, 330, 0.18, "triangle"), (262, 262, 0.18, "triangle"),
                    (196, 140, 0.5, "triangle")]], 0.6),
}


def synthesize_layer(notes, sample_rate):
    samples = []
    phase, smooth = 0.0, 0.0
    for note in notes:
        start, end, duration, wave = note[:4]
        fade_in = note[4] if len(note) > 4 else 0.01
        count = int(duration * sample_rate)
        for i in range(count):
            progress = i / count
            frequency = start + (end - start) * progress
            if wave == "noise":
                blend = 1 - math.exp(-math.tau * frequency / sample_rate)
                smooth += blend * (random.uniform(-1, 1) - smooth)
                value = smooth * 2.5
            else:
                phase += frequency / sample_rate
                if wave == "sine":
                    value = math.sin(math.tau * phase)
                else:
                    value = 4 * abs(phase % 1 - 0.5) - 1
            envelope = min(1.0, i / (fade_in * sample_rate)) * (1 - progress) ** 2
            samples.append(value * envelope)
    return samples


def synthesize(layers, loudness, sample_rate):
    mixed = []
    for layer in layers:
        for i, value in enumerate(synthesize_layer(layer, sample_rate)):
            if i < len(mixed):
                mixed[i] += value
            else:
                mixed.append(value)
    volume = 32767 * SOUND_VOLUME * loudness
    return array.array("h", (int(volume * math.tanh(value)) for value in mixed))


class Sounds:
    def __init__(self):
        self.effects = {}
        self.muted = False
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init(SAMPLE_RATE, -16, 1)
            frequency, size, channels = pygame.mixer.get_init()
        except (pygame.error, TypeError):
            return
        if size != -16:
            return
        for name, (layers, loudness) in SOUND_EFFECTS.items():
            samples = synthesize(layers, loudness, frequency)
            if channels > 1:
                samples = array.array("h", (value for value in samples for _ in range(channels)))
            self.effects[name] = pygame.mixer.Sound(buffer=samples.tobytes())

    def play(self, name):
        if not self.muted and name in self.effects:
            self.effects[name].play()


def draw_hazard_stripes(surface, rect):
    surface.fill(WALL, rect)
    surface.set_clip(rect)
    for left in range(rect.left - rect.height, rect.right, 2 * STRIPE_WIDTH):
        pygame.draw.polygon(surface, HAZARD_YELLOW, [
            (left, rect.bottom),
            (left + STRIPE_WIDTH, rect.bottom),
            (left + STRIPE_WIDTH + rect.height, rect.top),
            (left + rect.height, rect.top),
        ])
    surface.set_clip(None)


def draw_dashed_line(surface, colour, start, end, dash=60, gap=40):
    start, end = pygame.Vector2(start), pygame.Vector2(end)
    direction = (end - start).normalize()
    length = start.distance_to(end)
    travelled = 0
    while travelled < length:
        dash_end = min(travelled + dash, length)
        pygame.draw.line(surface, colour, start + direction * travelled,
                         start + direction * dash_end, MARKING_WIDTH)
        travelled += dash + gap


def build_floor():
    floor = pygame.Surface((WORLD_WIDTH, WORLD_HEIGHT))
    floor.fill(FLOOR)

    for x in range(0, WORLD_WIDTH, TILE_SIZE):
        pygame.draw.line(floor, GRID, (x, 0), (x, WORLD_HEIGHT))
    for y in range(0, WORLD_HEIGHT, TILE_SIZE):
        pygame.draw.line(floor, GRID, (0, y), (WORLD_WIDTH, y))

    centre = (WORLD_WIDTH // 2, WORLD_HEIGHT // 2)
    pygame.draw.circle(floor, MARKING, centre, 150, MARKING_WIDTH)
    pygame.draw.circle(floor, MARKING, centre, 60, MARKING_WIDTH)
    for y in (WORLD_HEIGHT // 3, 2 * WORLD_HEIGHT // 3):
        draw_dashed_line(floor, MARKING, (WALL_THICKNESS, y), (WORLD_WIDTH - WALL_THICKNESS, y))
    for x in (WORLD_WIDTH // 3, 2 * WORLD_WIDTH // 3):
        draw_dashed_line(floor, MARKING, (x, WALL_THICKNESS), (x, WORLD_HEIGHT - WALL_THICKNESS))

    bay = DEPOT_AREA.clip(pygame.Rect(0, 0, WORLD_WIDTH - WALL_THICKNESS, WORLD_HEIGHT - WALL_THICKNESS))
    floor.fill(BAY_FLOOR, bay)
    for x in range(bay.left, bay.right, TILE_SIZE):
        pygame.draw.line(floor, GRID, (x, bay.top), (x, bay.bottom))
    for y in range(bay.top, bay.bottom, TILE_SIZE):
        pygame.draw.line(floor, GRID, (bay.left, y), (bay.right, y))
    for start, end in ((bay.topleft, bay.topright), (bay.topleft, bay.bottomleft)):
        draw_dashed_line(floor, HAZARD_YELLOW, start, end, dash=40, gap=20)
    for x in range(bay.left + 160, bay.right - 40, 100):
        pygame.draw.line(floor, MARKING, (x, bay.bottom - 90), (x, bay.bottom), MARKING_WIDTH)
    sign = pygame.font.Font(None, 72).render("LOADING BAY", True, HAZARD_YELLOW)
    sign.set_alpha(70)
    floor.blit(sign, sign.get_rect(center=(bay.centerx + 40, bay.top + 230)))

    for wall in (
        pygame.Rect(0, 0, WORLD_WIDTH, WALL_THICKNESS),
        pygame.Rect(0, WORLD_HEIGHT - WALL_THICKNESS, WORLD_WIDTH, WALL_THICKNESS),
        pygame.Rect(0, 0, WALL_THICKNESS, WORLD_HEIGHT),
        pygame.Rect(WORLD_WIDTH - WALL_THICKNESS, 0, WALL_THICKNESS, WORLD_HEIGHT),
    ):
        draw_hazard_stripes(floor, wall)

    return floor


OBSTACLES = [
    (300, 200, 160, 200, "machine"), (880, 320, 60, 60, "pillar"), (1220, 400, 240, 200, "machine"),
    (940, 660, 60, 60, "pillar"), (480, 800, 160, 240, "machine"),
    (1000, 960, 160, 80, "crate"),
    (2080, 180, 60, 60, "pillar"), (1660, 460, 240, 240, "machine"),
    (2200, 480, 160, 80, "crate"), (2440, 840, 240, 160, "machine"),
    (2100, 900, 80, 80, "crate"),
    (2920, 180, 160, 240, "machine"), (3340, 340, 80, 80, "crate"),
    (2860, 720, 240, 160, "machine"), (3620, 720, 200, 160, "machine"),
    (660, 1200, 160, 80, "crate"), (260, 1220, 200, 200, "machine"), (1260, 1240, 200, 240, "machine"),
    (720, 1440, 60, 60, "pillar"), (1020, 1440, 80, 160, "crate"), (540, 1740, 160, 80, "crate"),
    (1020, 1840, 80, 160, "crate"),
    (1820, 1100, 60, 60, "pillar"), (2460, 1360, 160, 200, "machine"), (1380, 1760, 60, 60, "pillar"),
    (2400, 1840, 200, 160, "machine"),
    (3100, 1060, 80, 160, "crate"), (3340, 1100, 160, 80, "crate"), (3660, 1300, 60, 60, "pillar"),
    (3180, 1640, 240, 240, "machine"),
    (2780, 1660, 60, 60, "pillar"),
    (460, 2040, 80, 240, "crate"), (700, 2160, 80, 160, "crate"), (200, 2180, 60, 60, "pillar"),
    (1180, 2560, 80, 160, "crate"), (440, 2620, 240, 80, "crate"), (960, 2760, 60, 60, "pillar"),
    (1400, 2060, 160, 200, "machine"), (1980, 2280, 240, 80, "crate"), (2660, 2300, 60, 60, "pillar"),
    (1480, 2640, 60, 60, "pillar"), (2380, 2720, 60, 60, "pillar"),
    (2760, 2040, 60, 60, "pillar"), (2720, 2540, 240, 200, "machine"),
    (3240, 2340, 160, 80, "crate"), (3640, 2320, 200, 160, "machine"), (3240, 2660, 80, 160, "crate"),
    (3720, 2720, 60, 60, "pillar"),
]


CONVEYORS = [
    (160, 660, BELT_WIDTH, 360, "down"), (2580, 200, BELT_WIDTH, 360, "up"),
    (1440, 860, 360, BELT_WIDTH, "right"), (3560, 200, BELT_WIDTH, 360, "down"),
    (2800, 1360, 360, BELT_WIDTH, "left"), (3720, 1620, BELT_WIDTH, 360, "down"),
    (1700, 1940, BELT_WIDTH, 360, "up"), (1860, 2700, 360, BELT_WIDTH, "right"),
    (3180, 2020, 360, BELT_WIDTH, "right"),
]
BELT_DIRECTIONS = {"right": (1, 0), "left": (-1, 0), "down": (0, 1), "up": (0, -1)}
PRESS_BELTS = [1, 2, 4, 6, 7, 8]

STEAM_VENTS = [(220, 2640), (3740, 1200), (1420, 300), (1940, 840), (440, 1580), (1540, 1680), (2480, 540), (2540, 1180)]

NO_SPAWN_ZONES = ([DEPOT_AREA] + [pygame.Rect(x, y, w, h) for x, y, w, h, _ in CONVEYORS]
                  + [pygame.Rect(x - VENT_SIZE // 2, y - VENT_SIZE // 2, VENT_SIZE, VENT_SIZE) for x, y in STEAM_VENTS])


class Camera:
    def __init__(self):
        self.offset = pygame.Vector2(0, 0)

    def target_offset(self, target):
        return pygame.Vector2(
            clamp(target[0] - SCREEN_WIDTH / 2, 0, WORLD_WIDTH - SCREEN_WIDTH),
            clamp(target[1] - SCREEN_HEIGHT / 2, 0, WORLD_HEIGHT - SCREEN_HEIGHT),
        )

    def snap(self, target):
        self.offset = self.target_offset(target)

    def update(self, target, dt):
        blend = 1 - math.exp(-CAMERA_SMOOTHING * dt)
        self.offset += (self.target_offset(target) - self.offset) * blend

    @property
    def view(self):
        return pygame.Rect(round(self.offset.x), round(self.offset.y), SCREEN_WIDTH, SCREEN_HEIGHT)

    def to_screen(self, thing):
        view = self.view
        if isinstance(thing, pygame.Rect):
            return thing.move(-view.x, -view.y)
        return pygame.Vector2(thing) - view.topleft

    def can_see(self, rect):
        return self.view.colliderect(rect)


class Obstacle:
    def __init__(self, x, y, width, height, kind):
        self.rect = pygame.Rect(x, y, width, height)
        self.kind = kind

    def draw(self, surface, camera):
        rect = camera.to_screen(self.rect)
        if self.kind == "machine":
            self.draw_machine(surface, rect)
        elif self.kind == "crate":
            self.draw_crates(surface, rect)
        elif self.kind == "housing":
            self.draw_housing(surface, rect)
        else:
            self.draw_pillar(surface, rect)

    def draw_machine(self, surface, rect):
        pygame.draw.rect(surface, MACHINE_GREY, rect, border_radius=6)
        pygame.draw.rect(surface, MACHINE_DARK, rect, width=3, border_radius=6)
        panel = pygame.Rect(rect.x + 12, rect.y + 12, rect.width - 24, 28)
        pygame.draw.rect(surface, MACHINE_DARK, panel, border_radius=4)
        step = pygame.time.get_ticks() // BLINK_PERIOD + self.rect.x // CRATE_SIZE
        for i, colour in enumerate((LIGHT_GREEN, LIGHT_RED, LIGHT_GREEN)):
            lit = (step + i) % 2 == 0
            centre = (panel.x + 18 + i * 22, panel.centery)
            pygame.draw.circle(surface, colour if lit else LIGHT_OFF, centre, 6)
        for y in range(rect.y + 56, rect.bottom - 12, 14):
            pygame.draw.line(surface, MACHINE_DARK, (rect.x + 16, y), (rect.right - 16, y), 2)

    def draw_crates(self, surface, rect):
        for x in range(rect.left, rect.right, CRATE_SIZE):
            for y in range(rect.top, rect.bottom, CRATE_SIZE):
                crate = pygame.Rect(x, y, CRATE_SIZE, CRATE_SIZE).inflate(-4, -4)
                pygame.draw.rect(surface, CRATE_BROWN, crate)
                pygame.draw.rect(surface, CRATE_DARK, crate, width=3)
                pygame.draw.line(surface, CRATE_DARK, crate.topleft, crate.bottomright, 3)
                pygame.draw.line(surface, CRATE_DARK, crate.topright, crate.bottomleft, 3)

    def draw_housing(self, surface, rect):
        pygame.draw.rect(surface, MACHINE_DARK, rect, border_radius=4)
        pygame.draw.rect(surface, MACHINE_GREY, rect, width=3, border_radius=4)
        for corner in (rect.topleft, rect.topright, rect.bottomleft, rect.bottomright):
            bolt = pygame.Vector2(corner) + ((7 if corner[0] == rect.left else -7), (7 if corner[1] == rect.top else -7))
            pygame.draw.circle(surface, MACHINE_GREY, bolt, 3)

    def draw_pillar(self, surface, rect):
        draw_hazard_stripes(surface, rect)
        pygame.draw.rect(surface, PILLAR_GREY, rect.inflate(-16, -16))


class Conveyor:
    def __init__(self, x, y, width, height, direction):
        self.rect = pygame.Rect(x, y, width, height)
        self.direction = pygame.Vector2(BELT_DIRECTIONS[direction])

    def carries(self, point):
        return self.rect.collidepoint(point)

    def draw(self, surface, camera, time):
        belt = camera.to_screen(self.rect)
        pygame.draw.rect(surface, CONVEYOR_DARK, belt)
        along = self.direction
        across = pygame.Vector2(-along.y, along.x)
        length = belt.width if along.x else belt.height
        half_width = (belt.height if along.x else belt.width) / 2 - 14
        start = pygame.Vector2(belt.center) - along * (length / 2)
        shift = time * BELT_SPEED % CHEVRON_GAP
        surface.set_clip(belt)
        for distance in range(-CHEVRON_GAP, int(length) + CHEVRON_GAP, CHEVRON_GAP):
            tip = start + along * (distance + shift)
            points = [tip - along * 14 + across * half_width, tip, tip - along * 14 - across * half_width]
            pygame.draw.lines(surface, CONVEYOR_STRIPE, False, points, 6)
        surface.set_clip(None)
        for side in (-1, 1):
            offset = across * (half_width + 10) * side
            pygame.draw.line(surface, MACHINE_GREY, start + offset, start + along * length + offset, 4)


class Press:
    def __init__(self, belt, index):
        self.horizontal = belt.direction.x != 0
        self.belt = belt.rect
        middle = belt.rect.center
        if self.horizontal:
            self.zone = pygame.Rect(0, 0, PRESS_LENGTH, belt.rect.height)
            self.zone.center = middle
            self.housings = [pygame.Rect(self.zone.x, belt.rect.top - HOUSING_DEPTH, PRESS_LENGTH, HOUSING_DEPTH),
                             pygame.Rect(self.zone.x, belt.rect.bottom, PRESS_LENGTH, HOUSING_DEPTH)]
        else:
            self.zone = pygame.Rect(0, 0, belt.rect.width, PRESS_LENGTH)
            self.zone.center = middle
            self.housings = [pygame.Rect(belt.rect.left - HOUSING_DEPTH, self.zone.y, HOUSING_DEPTH, PRESS_LENGTH),
                             pygame.Rect(belt.rect.right, self.zone.y, HOUSING_DEPTH, PRESS_LENGTH)]
        self.offset = index * 1.1
        self.was_shut = False

    def phase(self, time):
        t = (time + self.offset) % PRESS_CYCLE
        for name, length in (("open", PRESS_OPEN_TIME), ("warn", PRESS_WARN_TIME), ("closing", PRESS_CLOSE_TIME),
                             ("shut", PRESS_SHUT_TIME), ("opening", PRESS_OPENING_TIME)):
            if t < length:
                return name, t / length
            t -= length
        return "open", 0.0

    def closed_amount(self, time):
        name, progress = self.phase(time)
        if name == "warn":
            return 0.06 * (pygame.time.get_ticks() // 90 % 2)
        return {"open": 0.0, "closing": progress, "shut": 1.0, "opening": 1 - progress}[name]

    def is_shut(self, time):
        return self.phase(time)[0] == "shut"

    def light_colour(self, time):
        name, _ = self.phase(time)
        if name == "warn":
            return LIGHT_AMBER if pygame.time.get_ticks() // 120 % 2 == 0 else LIGHT_OFF
        return LIGHT_GREEN if name == "open" else LIGHT_RED

    def draw(self, surface, camera, time):
        closed = self.closed_amount(time)
        zone = camera.to_screen(self.zone)
        reach = (zone.height if self.horizontal else zone.width) / 2 * closed
        for side, housing in zip((-1, 1), self.housings):
            if self.horizontal:
                edge = zone.top if side < 0 else zone.bottom
                face = edge - side * reach
                jaw = pygame.Rect(zone.x + 4, min(edge, face) - (16 if side < 0 else 0), zone.width - 8, abs(face - edge) + 16)
                rods = [((zone.x + 22, edge), (zone.x + 22, face)), ((zone.right - 22, edge), (zone.right - 22, face))]
            else:
                edge = zone.left if side < 0 else zone.right
                face = edge - side * reach
                jaw = pygame.Rect(min(edge, face) - (16 if side < 0 else 0), zone.y + 4, abs(face - edge) + 16, zone.height - 8)
                rods = [((edge, zone.y + 22), (face, zone.y + 22)), ((edge, zone.bottom - 22), (face, zone.bottom - 22))]
            for start, end in rods:
                pygame.draw.line(surface, ROTOR_GREY, start, end, 6)
            plate = jaw.clip(zone.inflate(32, 32) if self.horizontal else zone.inflate(32, 32))
            draw_hazard_stripes(surface, plate)
            pygame.draw.rect(surface, MACHINE_DARK, plate, width=3)
            light = camera.to_screen(housing).center
            pygame.draw.circle(surface, self.light_colour(time), light, 8)
            pygame.draw.circle(surface, BLACK, light, 8, width=2)


class SteamVent:
    def __init__(self, x, y, index):
        self.pos = pygame.Vector2(x, y)
        self.rect = pygame.Rect(0, 0, VENT_SIZE, VENT_SIZE)
        self.rect.center = (x, y)
        self.offset = index * 1.7
        self.was_steaming = False
        self.puffs = [(i * math.tau / 7, 55 + 15 * (i % 2), 55 + 10 * (i % 3)) for i in range(7)]

    def cloud_radius(self, time):
        t = (time + self.offset) % VENT_CYCLE - VENT_IDLE_TIME
        if t < 0:
            return 0.0
        return STEAM_RADIUS * min(1.0, t / 0.5, (VENT_STEAM_TIME - t) / 0.5)

    def hides(self, point, time):
        return self.pos.distance_to(point) < self.cloud_radius(time)

    def draw_grate(self, surface, camera):
        grate = camera.to_screen(self.rect)
        pygame.draw.rect(surface, CONVEYOR_DARK, grate, border_radius=8)
        for y in range(grate.top + 14, grate.bottom - 10, 12):
            pygame.draw.line(surface, BLACK, (grate.left + 12, y), (grate.right - 12, y), 4)
        pygame.draw.rect(surface, MACHINE_GREY, grate, width=3, border_radius=8)

    def draw_cloud(self, surface, camera, time):
        radius = self.cloud_radius(time)
        if radius <= 0:
            return
        scale = radius / STEAM_RADIUS
        size = round(2 * (STEAM_RADIUS + 70))
        cloud = pygame.Surface((size, size), pygame.SRCALPHA)
        middle = pygame.Vector2(size / 2, size / 2)
        for i, (angle, distance, puff) in enumerate(self.puffs):
            wobble = math.sin(time * 1.5 + i) * 8
            centre = middle + pygame.Vector2(math.cos(angle + time * 0.3), math.sin(angle + time * 0.3)) * (distance + wobble) * scale
            pygame.draw.circle(cloud, STEAM_WHITE + (95,), centre, puff * scale)
        pygame.draw.circle(cloud, STEAM_WHITE + (120,), middle, 70 * scale)
        surface.blit(cloud, cloud.get_rect(center=camera.to_screen(self.pos)))


def build_minimap(obstacles):
    minimap = pygame.Surface((round(WORLD_WIDTH * MINIMAP_SCALE), round(WORLD_HEIGHT * MINIMAP_SCALE)))
    minimap.fill(FLOOR)
    pygame.draw.rect(minimap, HAZARD_YELLOW, minimap.get_rect(), max(1, round(WALL_THICKNESS * MINIMAP_SCALE)))
    for obstacle in obstacles:
        r = obstacle.rect
        pygame.draw.rect(minimap, MACHINE_GREY, (round(r.x * MINIMAP_SCALE), round(r.y * MINIMAP_SCALE),
                                                 max(1, round(r.width * MINIMAP_SCALE)),
                                                 max(1, round(r.height * MINIMAP_SCALE))))
    for x, y in STEAM_VENTS:
        pygame.draw.circle(minimap, STEAM_WHITE, (round(x * MINIMAP_SCALE), round(y * MINIMAP_SCALE)), 3, 1)
    bay = DEPOT_AREA
    pygame.draw.rect(minimap, HAZARD_YELLOW, (round(bay.x * MINIMAP_SCALE), round(bay.y * MINIMAP_SCALE),
                                              round(bay.width * MINIMAP_SCALE), round(bay.height * MINIMAP_SCALE)), 1)
    for x, y, w, h, _ in CONVEYORS:
        pygame.draw.rect(minimap, CONVEYOR_STRIPE, (round(x * MINIMAP_SCALE), round(y * MINIMAP_SCALE),
                                                    round(w * MINIMAP_SCALE), round(h * MINIMAP_SCALE)))
    return minimap


class Player:
    def __init__(self, x, y):
        self.pos = pygame.Vector2(x, y)
        self.rect = pygame.Rect(0, 0, PLAYER_SIZE, PLAYER_SIZE)
        self.rect.center = (round(x), round(y))
        self.facing = 0.0
        self.lives = PLAYER_LIVES
        self.invincible_timer = 0.0
        self.move_direction = pygame.Vector2(1, 0)
        self.dash_timer = 0.0
        self.dash_cooldown = 0.0
        self.trail = []
        self.shield_timer = 0.0
        self.hidden = False
        self.colour, self.trim = PURPLE, PURPLE_LIGHT

    def set_colour(self, value):
        self.colour, self.trim = PLAYER_COLOURS[value]

    def update(self, dt, direction, bounds, obstacles):
        self.invincible_timer = max(0.0, self.invincible_timer - dt)
        self.shield_timer = max(0.0, self.shield_timer - dt)
        self.dash_cooldown = max(0.0, self.dash_cooldown - dt)
        for afterimage in self.trail:
            afterimage[1] -= dt
        self.trail = [afterimage for afterimage in self.trail if afterimage[1] > 0]

        if self.dash_timer > 0:
            self.dash_timer -= dt
            self.trail.append([self.pos.copy(), DASH_TRAIL_TIME])
            move_and_collide(self.pos, self.rect, self.move_direction * DASH_SPEED * dt, bounds, obstacles)
            return

        step = pygame.Vector2(0, 0)
        if direction.length_squared() > 0:
            self.move_direction = direction
            step = direction * PLAYER_SPEED * dt
            self.turn_towards(math.atan2(direction.y, direction.x), dt)
        move_and_collide(self.pos, self.rect, step, bounds, obstacles)

    def dash(self, direction):
        if self.dash_cooldown > 0 or self.dash_timer > 0:
            return False
        if direction.length_squared() > 0:
            self.move_direction = direction
        self.facing = math.atan2(self.move_direction.y, self.move_direction.x)
        self.dash_timer = DASH_TIME
        self.dash_cooldown = DASH_COOLDOWN
        return True

    def hit(self):
        if self.invincible_timer > 0 or self.shield_timer > 0:
            return False
        self.lives -= 1
        self.invincible_timer = INVINCIBLE_TIME
        return True

    def turn_towards(self, target_angle, dt):
        difference = (target_angle - self.facing + math.pi) % math.tau - math.pi
        max_step = PLAYER_TURN_SPEED * dt
        self.facing = (self.facing + clamp(difference, -max_step, max_step)) % math.tau

    def draw(self, surface, camera):
        for position, time_left in self.trail:
            ghost = pygame.Surface((PLAYER_SIZE, PLAYER_SIZE), pygame.SRCALPHA)
            pygame.draw.rect(ghost, self.colour + (round(120 * time_left / DASH_TRAIL_TIME),),
                             ghost.get_rect(), border_radius=8)
            surface.blit(ghost, ghost.get_rect(center=camera.to_screen(position)))
        if self.invincible_timer > 0 and pygame.time.get_ticks() // INVINCIBLE_BLINK % 2:
            return
        body = camera.to_screen(self.rect)
        centre = pygame.Vector2(body.center)
        forward = pygame.Vector2(math.cos(self.facing), math.sin(self.facing))
        side = pygame.Vector2(-forward.y, forward.x)

        tip = centre + forward * (PLAYER_SIZE / 2 + 10)
        pygame.draw.line(surface, self.trim, centre, tip, 3)
        pygame.draw.circle(surface, self.trim, tip, 4)

        pygame.draw.rect(surface, self.colour, body, border_radius=8)
        pygame.draw.rect(surface, self.trim, body, width=2, border_radius=8)

        for eye_side in (-1, 1):
            eye = centre + forward * 4 + side * (9 * eye_side)
            pygame.draw.circle(surface, WHITE, eye, 6)
            pygame.draw.circle(surface, BLACK, eye + forward * 2.5, 3)

        if self.shield_timer > SHIELD_WARNING_TIME or (
                self.shield_timer > 0 and pygame.time.get_ticks() // 120 % 2 == 0):
            bubble = pygame.Surface((2 * SHIELD_RADIUS + 4, 2 * SHIELD_RADIUS + 4), pygame.SRCALPHA)
            middle = bubble.get_rect().center
            pygame.draw.circle(bubble, SHIELD_CYAN + (50,), middle, SHIELD_RADIUS)
            pygame.draw.circle(bubble, SHIELD_CYAN + (230,), middle, SHIELD_RADIUS, width=3)
            surface.blit(bubble, bubble.get_rect(center=centre))


class Drone:
    def __init__(self, x, y, level=1, speed_factor=1.0):
        self.speed_factor = speed_factor
        self.pos = pygame.Vector2(x, y)
        self.rect = pygame.Rect(0, 0, 2 * DRONE_RADIUS, 2 * DRONE_RADIUS)
        self.rect.center = (round(x), round(y))
        self.last_seen = None
        self.search_timer = 0.0
        self.cooldown = 0.0
        self.radius = DRONE_RADIUS
        self.set_level(level)
        self.start_patrol()

    def set_level(self, level):
        factor = LEVEL_SPEED_FACTOR ** (level - 1) * self.speed_factor
        self.patrol_speed = min(DRONE_SPEED * factor, DRONE_MAX_SPEED)
        self.chase_speed = min(DRONE_CHASE_SPEED * factor, DRONE_MAX_SPEED)

    def start_patrol(self, direction=None):
        if direction is None or direction.length_squared() == 0:
            direction = random_direction()
        self.state = DRONE_PATROL
        self.direction = direction.normalize()
        self.facing = math.atan2(self.direction.y, self.direction.x)

    def can_see(self, target, obstacles):
        if self.cooldown > 0:
            return False
        view_range = LOSE_RANGE if self.state == DRONE_CHASE else CHASE_RANGE
        if self.pos.distance_to(target) > view_range:
            return False
        return not any(obstacle.rect.clipline(self.pos, target) for obstacle in obstacles)

    def sees(self, player, obstacles, clouds):
        if not self.can_see(player.pos, obstacles):
            return False
        return not any(line_crosses_circle(self.pos, player.pos, centre, radius) for centre, radius in clouds)

    def update(self, dt, bounds, obstacles, player, clouds=()):
        self.cooldown = max(0.0, self.cooldown - dt)

        if self.sees(player, obstacles, clouds):
            if player.shield_timer > 0:
                self.state = DRONE_FLEE
            else:
                self.state = DRONE_CHASE
                self.last_seen = player.pos.copy()
        elif self.state == DRONE_CHASE:
            self.state = DRONE_SEARCH
            self.search_timer = SEARCH_TIME
        elif self.state == DRONE_FLEE:
            self.start_patrol(self.pos - player.pos)

        if self.state == DRONE_FLEE:
            self.fly_towards(self.pos + (self.pos - player.pos), self.patrol_speed, dt, bounds, obstacles)
        elif self.state == DRONE_CHASE:
            self.fly_towards(player.pos, self.chase_speed, dt, bounds, obstacles)
        elif self.state == DRONE_SEARCH:
            if self.pos.distance_to(self.last_seen) > 2:
                self.fly_towards(self.last_seen, self.patrol_speed, dt, bounds, obstacles)
            else:
                self.facing += SCAN_TURN_SPEED * dt
            self.search_timer -= dt
            if self.search_timer <= 0:
                self.start_patrol()
        else:
            step = self.direction * self.patrol_speed * dt
            hit_x, hit_y = move_and_collide(self.pos, self.rect, step, bounds, obstacles)
            if hit_x:
                self.direction.x = -self.direction.x
            if hit_y:
                self.direction.y = -self.direction.y
            self.facing = math.atan2(self.direction.y, self.direction.x)

    def fly_towards(self, target, speed, dt, bounds, obstacles):
        offset = pygame.Vector2(target) - self.pos
        if offset.length_squared() == 0:
            return
        self.facing = math.atan2(offset.y, offset.x)
        if offset.length() > speed * dt:
            offset.scale_to_length(speed * dt)
        move_and_collide(self.pos, self.rect, offset, bounds, obstacles)

    def back_off(self, away_from):
        self.start_patrol(self.pos - away_from)
        self.cooldown = NOTICE_COOLDOWN

    def touches(self, rect):
        closest = (clamp(self.pos.x, rect.left, rect.right), clamp(self.pos.y, rect.top, rect.bottom))
        return self.pos.distance_squared_to(closest) < self.radius ** 2

    def draw(self, surface, camera, font):
        centre = pygame.Vector2(camera.to_screen(self.rect).center)
        spin = pygame.time.get_ticks() / 1000 * ROTOR_SPIN_SPEED
        for corner in range(4):
            angle = math.pi / 4 + corner * math.pi / 2
            rotor = centre + pygame.Vector2(math.cos(angle), math.sin(angle)) * 13
            pygame.draw.line(surface, MACHINE_DARK, centre, rotor, 4)
            pygame.draw.circle(surface, ROTOR_GREY, rotor, 6, width=2)
            blade = pygame.Vector2(math.cos(spin + corner), math.sin(spin + corner)) * 6
            pygame.draw.line(surface, ROTOR_GREY, rotor - blade, rotor + blade, 2)

        pygame.draw.circle(surface, DRONE_RED, centre, 10)
        pygame.draw.circle(surface, DRONE_DARK, centre, 10, width=2)
        chasing = self.state == DRONE_CHASE
        eye = centre + pygame.Vector2(math.cos(self.facing), math.sin(self.facing)) * 5
        pygame.draw.circle(surface, HAZARD_YELLOW if chasing else WHITE, eye, 4)

        if self.state in (DRONE_CHASE, DRONE_SEARCH):
            icon = font.render("!" if chasing else "?", True, HAZARD_YELLOW if chasing else WHITE)
            surface.blit(icon, icon.get_rect(center=(centre.x, centre.y - 30)))


class Boss(Drone):
    def __init__(self):
        home = pygame.Vector2(DEPOT_AREA.center)
        super().__init__(home.x + BOSS_HOVER_RADIUS, home.y)
        self.home = home
        self.radius = BOSS_RADIUS
        self.rect = pygame.Rect(0, 0, 2 * BOSS_RADIUS, 2 * BOSS_RADIUS)
        self.rect.center = (round(self.pos.x), round(self.pos.y))
        self.health = BOSS_HEALTH
        self.state = BOSS_HOVER
        self.timer = 0.0
        self.hover_angle = 0.0
        self.aim = pygame.Vector2(1, 0)
        self.lane = 0.0
        self.travelled = 0.0
        self.trail = []

    def sees(self, player, obstacles, clouds):
        if not BOSS_LEASH.collidepoint(player.pos) or self.pos.distance_to(player.pos) > BOSS_SIGHT:
            return False
        if any(obstacle.rect.clipline(self.pos, player.pos) for obstacle in obstacles):
            return False
        return not any(line_crosses_circle(self.pos, player.pos, centre, radius) for centre, radius in clouds)

    def measure_lane(self, bounds, obstacles):
        box = self.rect.copy()
        for distance in range(0, BOSS_CHARGE_DISTANCE, 20):
            box.center = self.pos + self.aim * distance
            if not bounds.contains(box) or box.collidelist([obstacle.rect for obstacle in obstacles]) != -1:
                return distance
        return BOSS_CHARGE_DISTANCE

    def update(self, dt, bounds, obstacles, player, clouds=()):
        for afterimage in self.trail:
            afterimage[1] -= dt
        self.trail = [afterimage for afterimage in self.trail if afterimage[1] > 0]
        self.timer -= dt

        if self.state == BOSS_HOVER:
            if self.sees(player, obstacles, clouds):
                self.state, self.timer = BOSS_AIM, BOSS_AIM_TIME
                return "aim"
            self.hover_angle += BOSS_HOVER_SPEED / BOSS_HOVER_RADIUS * dt
            target = self.home + pygame.Vector2(math.cos(self.hover_angle), math.sin(self.hover_angle)) * BOSS_HOVER_RADIUS
            self.fly_towards(target, BOSS_HOVER_SPEED, dt, bounds, obstacles)
        elif self.state == BOSS_AIM:
            if self.timer > BOSS_LOCK_TIME:
                offset = player.pos - self.pos
                if offset.length_squared() > 0:
                    self.aim = offset.normalize()
                    self.facing = math.atan2(self.aim.y, self.aim.x)
            self.lane = self.measure_lane(bounds, obstacles)
            if self.timer <= 0:
                self.state, self.travelled = BOSS_CHARGE, 0.0
        elif self.state == BOSS_CHARGE:
            step = self.aim * BOSS_CHARGE_SPEED * dt
            hit_x, hit_y = move_and_collide(self.pos, self.rect, step, bounds, obstacles)
            self.travelled += step.length()
            self.trail.append([self.pos.copy(), 0.25])
            if hit_x or hit_y:
                self.state, self.timer = BOSS_STUNNED, BOSS_STUN_TIME
                return "crash"
            if self.travelled >= BOSS_CHARGE_DISTANCE:
                self.recover()
        elif self.timer <= 0:
            if self.state == BOSS_STUNNED:
                self.recover()
            else:
                self.state = BOSS_HOVER
        return None

    def recover(self):
        self.state, self.timer = BOSS_RECOVER, BOSS_RECOVER_TIME

    def damage(self):
        self.health -= 1
        self.recover()
        return self.health <= 0

    def draw_lane(self, surface, camera):
        if self.state != BOSS_AIM:
            return
        locked = self.timer <= BOSS_LOCK_TIME
        start = camera.to_screen(self.pos)
        end = start + self.aim * self.lane
        side = pygame.Vector2(-self.aim.y, self.aim.x) * self.radius
        corners = [start + side, end + side, end - side, start - side]
        area = pygame.Rect(min(p.x for p in corners), min(p.y for p in corners), 0, 0)
        area.width, area.height = max(p.x for p in corners) - area.x + 1, max(p.y for p in corners) - area.y + 1
        lane = pygame.Surface(area.size, pygame.SRCALPHA)
        pygame.draw.polygon(lane, LIGHT_RED + ((110 if locked else 55),), [p - area.topleft for p in corners])
        surface.blit(lane, area)

    def draw(self, surface, camera, font):
        for position, time_left in self.trail:
            ghost = pygame.Surface((2 * BOSS_RADIUS, 2 * BOSS_RADIUS), pygame.SRCALPHA)
            pygame.draw.circle(ghost, BOSS_ORANGE + (round(300 * time_left),), (BOSS_RADIUS, BOSS_RADIUS), 24)
            surface.blit(ghost, ghost.get_rect(center=camera.to_screen(position)))
        centre = pygame.Vector2(camera.to_screen(self.rect).center)
        if self.state == BOSS_AIM:
            centre += (random.randint(-2, 2), random.randint(-2, 2))
        spin = pygame.time.get_ticks() / 1000 * ROTOR_SPIN_SPEED * (0.3 if self.state == BOSS_STUNNED else 1)
        for corner in range(4):
            angle = math.pi / 4 + corner * math.pi / 2
            rotor = centre + pygame.Vector2(math.cos(angle), math.sin(angle)) * 30
            pygame.draw.line(surface, MACHINE_DARK, centre, rotor, 8)
            pygame.draw.circle(surface, ROTOR_GREY, rotor, 14, width=3)
            blade = pygame.Vector2(math.cos(spin + corner), math.sin(spin + corner)) * 14
            pygame.draw.line(surface, ROTOR_GREY, rotor - blade, rotor + blade, 3)
        body = BOSS_ORANGE
        if self.state == BOSS_AIM:
            body = DRONE_RED if pygame.time.get_ticks() // 100 % 2 else BOSS_ORANGE
        elif self.state == BOSS_STUNNED:
            body = WHITE if pygame.time.get_ticks() // 150 % 2 else ROTOR_GREY
        pygame.draw.circle(surface, body, centre, 24)
        pygame.draw.circle(surface, BOSS_DARK, centre, 24, width=3)
        eye = centre + pygame.Vector2(math.cos(self.facing), math.sin(self.facing)) * 9
        pygame.draw.circle(surface, DRONE_RED if self.state in (BOSS_AIM, BOSS_CHARGE) else HAZARD_YELLOW, eye, 7)
        if self.state == BOSS_STUNNED:
            turn = pygame.time.get_ticks() / 300
            for i in range(3):
                angle = turn + i * math.tau / 3
                star = centre + pygame.Vector2(math.cos(angle) * 34, math.sin(angle) * 12 - 42)
                pygame.draw.circle(surface, HAZARD_YELLOW, star, 5)
        for i in range(BOSS_HEALTH):
            pip = pygame.Rect(0, 0, 14, 6)
            pip.center = (centre.x + (i - (BOSS_HEALTH - 1) / 2) * 18, centre.y - 58)
            pygame.draw.rect(surface, BOSS_ORANGE if i < self.health else LIGHT_OFF, pip, border_radius=2)


class Battery:
    def __init__(self, x, y, big=False):
        self.pos = pygame.Vector2(x, y)
        self.big = big
        self.points = BIG_BATTERY_POINTS if big else BATTERY_POINTS
        size = BIG_BATTERY_SIZE if big else BATTERY_SIZE
        self.rect = pygame.Rect(0, 0, size, size)
        self.rect.center = (round(x), round(y))

    def draw(self, surface, camera):
        scale = 1.5 if self.big else 1
        colour = DEPOT_GREEN if self.big else BATTERY_YELLOW
        centre = pygame.Vector2(camera.to_screen(self.rect).center)
        pulse = (math.sin(pygame.time.get_ticks() / 1000 * BATTERY_PULSE_SPEED) + 1) / 2
        pygame.draw.circle(surface, colour, centre, (20 + 6 * pulse) * scale, width=2)

        body = pygame.Rect(0, 0, round(18 * scale), round(28 * scale))
        body.center = (round(centre.x), round(centre.y + 2 * scale))
        cap = pygame.Rect(0, 0, round(8 * scale), round(4 * scale))
        cap.midbottom = body.midtop
        pygame.draw.rect(surface, BATTERY_DARK, cap)
        pygame.draw.rect(surface, colour, body, border_radius=4)
        pygame.draw.rect(surface, BATTERY_DARK, body, width=2, border_radius=4)
        bolt = [(2, -9), (-5, 1), (0, 1), (-2, 9), (5, -1), (0, -1)]
        pygame.draw.polygon(surface, BATTERY_DARK, [(body.centerx + x * scale, body.centery + y * scale) for x, y in bolt])


class ShieldPickup:
    def __init__(self, x, y):
        self.pos = pygame.Vector2(x, y)
        self.rect = pygame.Rect(0, 0, SHIELD_SIZE, SHIELD_SIZE)
        self.rect.center = (round(x), round(y))

    def draw(self, surface, camera):
        centre = pygame.Vector2(camera.to_screen(self.rect).center)
        time = pygame.time.get_ticks() / 1000
        pulse = (math.sin(time * BATTERY_PULSE_SPEED) + 1) / 2
        pygame.draw.circle(surface, SHIELD_CYAN, centre, 20 + 6 * pulse, width=2)
        centre.y += 3 * math.sin(time * 3)
        badge = [(-11, -11), (11, -11), (11, 1), (0, 13), (-11, 1)]
        points = [centre + point for point in badge]
        pygame.draw.polygon(surface, SHIELD_CYAN, points)
        pygame.draw.polygon(surface, SHIELD_DARK, points, width=2)
        pygame.draw.line(surface, SHIELD_DARK, centre + (0, -8), centre + (0, 8), 2)


class GameNode:
    def __init__(self):
        rospy.init_node("game_node")
        self.user = None
        self.commands = queue.Queue()
        self.held = set()
        self.score_published = False
        self.final_scores = {}
        self.lock = threading.Lock()
        self.difficulty = DEFAULT_DIFFICULTY
        self.state = STATE_WELCOME

        rospy.set_param(PARAM_USER_NAME, rospy.get_param(PARAM_USER_NAME, ""))
        self.player_colour = DEFAULT_PLAYER_COLOUR
        self.read_player_colour()
        rospy.set_param(PARAM_PLAYER_COLOR, self.player_colour)
        rospy.set_param(PARAM_SCREEN, PHASE_OF_STATE[STATE_WELCOME])
        self.param_timer = rospy.Timer(rospy.Duration(PARAM_CHECK_PERIOD), lambda event: self.read_player_colour())

        self.score_service = rospy.Service(SCORE_SERVICE, GetUserScore, self.handle_user_score)
        self.difficulty_service = rospy.Service(DIFFICULTY_SERVICE, SetGameDifficulty, self.handle_difficulty)
        self.result_publisher = rospy.Publisher(RESULT_TOPIC, Int64, queue_size=10, latch=True)
        self.user_subscriber = rospy.Subscriber(USER_TOPIC, GameUserMsg, self.user_callback, queue_size=10)
        self.control_subscriber = rospy.Subscriber(CONTROL_TOPIC, String, self.control_callback, queue_size=100)

        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SCALED)
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

        self.title_font = pygame.font.Font(None, TITLE_FONT_SIZE)
        self.heading_font = pygame.font.Font(None, HEADING_FONT_SIZE)
        self.text_font = pygame.font.Font(None, TEXT_FONT_SIZE)
        self.overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.overlay.fill(BLACK)
        self.overlay.set_alpha(OVERLAY_ALPHA)
        self.hud_bar = pygame.Surface((SCREEN_WIDTH, HUD_HEIGHT))
        self.hud_bar.fill(BLACK)
        self.hud_bar.set_alpha(HUD_ALPHA)
        self.red_flash = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.red_flash.fill(DRONE_RED)

        self.sounds = Sounds()
        self.alert_timer = 0.0
        self.floor = build_floor().convert()

        self.bounds = pygame.Rect(WALL_THICKNESS, WALL_THICKNESS,
                                  WORLD_WIDTH - 2 * WALL_THICKNESS,
                                  WORLD_HEIGHT - 2 * WALL_THICKNESS)
        self.obstacles = [Obstacle(*data) for data in OBSTACLES]
        self.conveyors = [Conveyor(*data) for data in CONVEYORS]
        self.presses = [Press(self.conveyors[belt], i) for i, belt in enumerate(PRESS_BELTS)]
        self.obstacles += [Obstacle(*housing, "housing") for press in self.presses for housing in press.housings]
        self.vents = [SteamVent(x, y, i) for i, (x, y) in enumerate(STEAM_VENTS)]
        self.clouds = []
        self.world_time = 0.0

        self.best_score = load_best_score()
        self.new_best = False
        self.minimap = build_minimap(self.obstacles).convert()
        self.minimap.set_alpha(MINIMAP_ALPHA)
        self.show_minimap = True
        self.reset()
        self.set_state(STATE_WELCOME)
        rospy.loginfo("Welcome phase started. Waiting for the player's data on %s.", USER_TOPIC)

    def reset(self):
        self.score = 0
        self.level = 1
        self.level_banner_timer = 0.0
        self.hit_flash_timer = 0.0
        self.survival_timer = 0.0
        self.time_survived = 0.0
        self.batteries_collected = 0
        self.drones_destroyed = 0
        self.popups = []
        self.particles = []
        self.shake_timer = 0.0
        self.shield = None
        self.shield_spawn_timer = SHIELD_SPAWN_DELAY
        self.drone_respawns = []
        self.streak = 0
        self.player = Player(WORLD_WIDTH / 2, WORLD_HEIGHT / 2)
        self.camera = Camera()
        self.camera.snap(self.player.pos)
        self.drones = [self.spawn_drone() for _ in range(DIFFICULTIES[self.difficulty]["drones"])]
        self.player.set_colour(self.player_colour)
        self.batteries = []
        for _ in range(BATTERY_COUNT):
            self.batteries.append(self.spawn_battery())
        self.big_batteries = []
        self.pad_timers = {pad: i * BIG_BATTERY_INTERVAL / len(CHARGING_PADS) for i, pad in enumerate(CHARGING_PADS)}
        self.big_batteries_collected = 0
        self.boss = Boss()
        self.boss_respawn_timer = 0.0
        self.bosses_destroyed = 0

    def spawn_battery(self):
        for _ in range(20):
            spot = random_free_position(BATTERY_SIZE, self.obstacles, self.bounds,
                                        self.player.pos, SPAWN_SAFE_DISTANCE)
            if all(spot.distance_to(battery.pos) >= BATTERY_SPACING for battery in self.batteries):
                break
        return Battery(spot.x, spot.y)

    def spawn_drone(self):
        spot = random_free_position(2 * DRONE_RADIUS, self.obstacles, self.bounds,
                                    self.player.pos, SPAWN_SAFE_DISTANCE)
        return Drone(spot.x, spot.y, self.level, DIFFICULTIES[self.difficulty]["speed"])


    def user_callback(self, msg):
        rospy.loginfo("Player data received: name '%s', username '%s', age %d.", msg.name, msg.username, msg.age)
        self.user = msg
        rospy.set_param(PARAM_USER_NAME, msg.username)

    def handle_user_score(self, req):
        score = self.final_scores.get(req.username)
        if score is None:
            rospy.logwarn("/user_score: no finished round for user '%s'.", req.username)
            return GetUserScoreResponse(score=UNKNOWN_USER_SCORE)
        percent = round(100 * score / self.best_score) if self.best_score > 0 else 0
        rospy.loginfo("/user_score: '%s' scored %d, %d%% of the best score %d.",
                      req.username, score, percent, self.best_score)
        return GetUserScoreResponse(score=percent)

    def handle_difficulty(self, req):
        level = req.change_difficulty.strip().lower()
        with self.lock:
            if self.state != STATE_WELCOME:
                rospy.logwarn("/difficulty '%s' refused: the game is in %s, not phase1.",
                              level, PHASE_OF_STATE[self.state])
                return SetGameDifficultyResponse(success=False)
            if level not in DIFFICULTIES:
                rospy.logwarn("/difficulty '%s' refused: use easy, medium or hard.", level)
                return SetGameDifficultyResponse(success=False)
            self.difficulty = level
        rospy.loginfo("Difficulty set to %s.", level)
        return SetGameDifficultyResponse(success=True)

    def read_player_colour(self):
        value = rospy.get_param(PARAM_PLAYER_COLOR, self.player_colour)
        if value == self.player_colour:
            return
        if value not in PLAYER_COLOURS:
            rospy.logwarn_throttle(10, "change_player_color must be 1 (red), 2 (purple) or 3 (blue), not %r." % (value,))
            return
        self.player_colour = value
        if hasattr(self, "player"):
            self.player.set_colour(value)
        rospy.loginfo("Player colour changed to %s.", PLAYER_COLOUR_NAMES[value])

    def set_state(self, state):
        self.state = state
        rospy.set_param(PARAM_SCREEN, PHASE_OF_STATE[state])

    def control_callback(self, msg):
        self.commands.put(msg.data.strip().upper())


    def run(self):
        while self.running and not rospy.is_shutdown():
            dt = min(self.clock.tick(FPS) / 1000, MAX_DT)

            for event in pygame.event.get():
                self.handle_event(event)

            if self.state == STATE_WELCOME:
                self.welcome_phase()
            elif self.state in (STATE_PLAYING, STATE_PAUSED):
                self.game_phase(dt)
            elif self.state == STATE_GAME_OVER:
                self.final_phase()
            self.draw()
        rospy.loginfo("Game window closed, game_node is shutting down.")

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
            try:
                pygame.display.toggle_fullscreen()
            except pygame.error:
                pass

    def next_commands(self):
        commands = []
        while True:
            try:
                commands.append(self.commands.get_nowait())
            except queue.Empty:
                return commands

    def update_held(self, command):
        if command in DIRECTION_COMMANDS:
            self.held.add(command)
        elif command.startswith(RELEASE_PREFIX):
            self.held.discard(command[len(RELEASE_PREFIX):])

    def held_direction(self):
        direction = pygame.Vector2(0, 0)
        for command in self.held:
            direction += DIRECTION_COMMANDS[command]
        if direction.length_squared() > 0:
            direction.normalize_ip()
        return direction

    def start_round(self):
        with self.lock:
            self.reset()
            self.score_published = False
            self.set_state(STATE_PLAYING)
        rospy.loginfo("Game phase started. Difficulty: %s.", self.difficulty)


    def welcome_phase(self):
        for command in self.next_commands():
            self.update_held(command)
            if command == "QUIT":
                self.running = False
            elif command.startswith(RELEASE_PREFIX):
                continue
            elif self.user is None:
                rospy.logwarn("Command %s ignored: no player data yet (run info_user_node).", command)
            else:
                self.start_round()
                return

    def game_phase(self, dt):
        for command in self.next_commands():
            self.update_held(command)
            if command == "PAUSE":
                self.set_state(STATE_PAUSED if self.state == STATE_PLAYING else STATE_PLAYING)
                rospy.loginfo("Game %s.", "paused" if self.state == STATE_PAUSED else "resumed")
            elif command == "DASH" and self.state == STATE_PLAYING:
                if self.player.dash(self.held_direction()):
                    self.sounds.play("dash")
            elif command == "MAP":
                self.show_minimap = not self.show_minimap
            elif command == "SOUND":
                self.sounds.muted = not self.sounds.muted
            elif command == "QUIT":
                self.running = False
        if self.state == STATE_PLAYING:
            self.update_world(dt)
        if self.state == STATE_GAME_OVER:
            self.set_state(STATE_GAME_OVER)
            rospy.loginfo("Final phase reached, calculating score.")

    def final_phase(self):
        if not self.score_published:
            if self.user is not None:
                self.final_scores[self.user.username] = self.score
            self.result_publisher.publish(Int64(data=self.score))
            self.score_published = True
            rospy.loginfo("Final score %d published on %s.", self.score, RESULT_TOPIC)
        for command in self.next_commands():
            self.update_held(command)
            if command == "START":
                self.start_round()
                return
            if command == "QUIT":
                self.running = False

    def update_world(self, dt):
        self.player.update(dt, self.held_direction(), self.bounds, self.obstacles)
        for belt in self.conveyors:
            if belt.carries(self.player.pos):
                move_and_collide(self.player.pos, self.player.rect, belt.direction * BELT_SPEED * dt,
                                 self.bounds, self.obstacles)
                break
        self.update_vents()
        self.alert_timer = max(0.0, self.alert_timer - dt)
        for drone in self.drones:
            was_chasing = drone.state == DRONE_CHASE
            drone.update(dt, self.bounds, self.obstacles, self.player, self.clouds)
            if drone.state == DRONE_CHASE and not was_chasing and self.alert_timer <= 0:
                self.sounds.play("alert")
                self.alert_timer = ALERT_SOUND_GAP
        self.camera.update(self.player.pos, dt)
        self.check_collisions()
        if self.state == STATE_PLAYING:
            self.world_time += dt
            self.update_presses()
        if self.state != STATE_PLAYING:
            return
        self.collect_batteries()
        self.update_depot(dt)
        self.update_boss(dt)
        self.update_shield(dt)
        self.update_effects(dt)

        self.time_survived += dt
        self.survival_timer += dt
        while self.survival_timer >= 1:
            self.survival_timer -= 1
            self.score += SURVIVAL_POINTS_PER_SECOND
        self.update_level()

        self.level_banner_timer = max(0.0, self.level_banner_timer - dt)
        self.hit_flash_timer = max(0.0, self.hit_flash_timer - dt)
        for popup in self.popups:
            popup[1] -= dt
        self.popups = [popup for popup in self.popups if popup[1] > 0]

    def empty_pads(self):
        return [pad for pad in CHARGING_PADS if all(battery.pos != pad for battery in self.big_batteries)]

    def update_depot(self, dt):
        for pad in self.empty_pads():
            self.pad_timers[pad] -= dt
            if self.pad_timers[pad] <= 0:
                self.pad_timers[pad] = BIG_BATTERY_INTERVAL
                self.big_batteries.append(Battery(*pad, big=True))
        for battery in self.big_batteries[:]:
            if self.player.rect.colliderect(battery.rect):
                self.big_batteries.remove(battery)
                self.score += battery.points
                self.big_batteries_collected += 1
                self.popups.append([battery.pos.copy(), POPUP_TIME, f"+{battery.points}", DEPOT_GREEN])
                self.spawn_particles(battery.pos, DEPOT_GREEN, 18, 200)
                self.sounds.play("big battery")

    def update_vents(self):
        self.clouds = [(vent.pos, radius) for vent in self.vents
                       if (radius := vent.cloud_radius(self.world_time)) > 0]
        self.player.hidden = any(vent.hides(self.player.pos, self.world_time) for vent in self.vents)
        for vent in self.vents:
            steaming = vent.cloud_radius(self.world_time) > 0
            if steaming and not vent.was_steaming and self.camera.can_see(vent.rect.inflate(200, 200)):
                self.sounds.play("steam")
            vent.was_steaming = steaming

    def update_presses(self):
        for press in self.presses:
            shut = press.is_shut(self.world_time)
            if shut and not press.was_shut and self.camera.can_see(press.zone.inflate(200, 200)):
                self.spawn_particles(press.zone.center, HAZARD_YELLOW, 12, 240)
                self.shake_timer = max(self.shake_timer, SHAKE_TIME / 2)
                self.sounds.play("press")
            press.was_shut = shut
            if not shut:
                continue
            for drone in self.drones[:]:
                if press.zone.collidepoint(drone.pos):
                    self.destroy_drone(drone, crushed=True)
            if self.boss is not None and self.boss.state != BOSS_RECOVER and press.zone.collidepoint(self.boss.pos):
                self.damage_boss()
            if self.player.rect.colliderect(press.zone.inflate(-10, -10)) and self.player.hit():
                self.robot_hurt()
                if self.state != STATE_PLAYING:
                    return

    def update_boss(self, dt):
        if self.boss is None:
            self.boss_respawn_timer -= dt
            if self.boss_respawn_timer <= 0 and self.player.pos.distance_to(DEPOT_AREA.center) > 2 * BOSS_HOVER_RADIUS:
                self.boss = Boss()
            return
        event = self.boss.update(dt, self.bounds, self.obstacles, self.player, self.clouds)
        if event == "aim":
            self.sounds.play("boss warn")
        elif event == "crash":
            self.spawn_particles(self.boss.pos, MACHINE_GREY, 18, 300)
            self.spawn_particles(self.boss.pos, HAZARD_YELLOW, 8, 200)
            self.shake_timer = SHAKE_TIME
            self.sounds.play("boss crash")

    def damage_boss(self):
        boss = self.boss
        if not boss.damage():
            self.spawn_particles(boss.pos, BOSS_ORANGE, 14, 250)
            self.popups.append([boss.pos.copy(), POPUP_TIME, "HIT!", BOSS_ORANGE])
            self.shake_timer = SHAKE_TIME
            self.sounds.play("smash")
            return
        self.boss = None
        self.boss_respawn_timer = BOSS_RESPAWN_TIME
        self.bosses_destroyed += 1
        self.score += BOSS_POINTS
        self.popups.append([boss.pos.copy(), POPUP_TIME * 2, f"+{BOSS_POINTS}  CHARGER DOWN", BOSS_ORANGE])
        self.spawn_particles(boss.pos, BOSS_ORANGE, 40, 420)
        self.spawn_particles(boss.pos, HAZARD_YELLOW, 25, 300)
        self.spawn_particles(boss.pos, WHITE, 15, 200)
        self.shake_timer = SHAKE_TIME * 2
        self.sounds.play("boss")

    def update_shield(self, dt):
        if self.player.shield_timer <= 0:
            self.streak = 0
        if self.shield is None and self.player.shield_timer <= 0:
            self.shield_spawn_timer -= dt
            if self.shield_spawn_timer <= 0:
                spot = random_free_position(SHIELD_SIZE, self.obstacles, self.bounds,
                                            self.player.pos, SPAWN_SAFE_DISTANCE)
                self.shield = ShieldPickup(spot.x, spot.y)
        elif self.shield is not None and self.player.rect.colliderect(self.shield.rect):
            self.player.shield_timer = SHIELD_TIME
            self.spawn_particles(self.shield.pos, SHIELD_CYAN, 18)
            self.sounds.play("shield")
            self.shield = None
            self.shield_spawn_timer = SHIELD_SPAWN_DELAY

    def update_effects(self, dt):
        for particle in self.particles:
            particle[0] += particle[1] * dt
            particle[1] *= max(0.0, 1 - PARTICLE_DRAG * dt)
            particle[2] -= dt
        self.particles = [particle for particle in self.particles if particle[2] > 0]
        self.shake_timer = max(0.0, self.shake_timer - dt)

        self.drone_respawns = [time_left - dt for time_left in self.drone_respawns]
        while self.drone_respawns and min(self.drone_respawns) <= 0:
            self.drone_respawns.remove(min(self.drone_respawns))
            self.drones.append(self.spawn_drone())

    def spawn_particles(self, position, colour, count, speed=220):
        for _ in range(count):
            velocity = random_direction() * random.uniform(0.3, 1) * speed
            self.particles.append([pygame.Vector2(position), velocity, PARTICLE_TIME * random.uniform(0.6, 1), colour])

    def destroy_drone(self, drone, crushed=False):
        self.drones.remove(drone)
        self.drone_respawns.append(DRONE_RESPAWN_TIME)
        self.spawn_particles(drone.pos, DRONE_RED, 22, 300)
        self.spawn_particles(drone.pos, HAZARD_YELLOW, 10, 200)
        self.sounds.play("smash")
        if crushed:
            if drone.state == DRONE_CHASE:
                self.score += DRONE_POINTS
                self.drones_destroyed += 1
                self.popups.append([drone.pos.copy(), POPUP_TIME, f"+{DRONE_POINTS}  CRUSHED", HAZARD_YELLOW])
            return
        self.streak += 1
        points = DRONE_POINTS * self.streak
        self.score += points
        self.drones_destroyed += 1
        self.player.shield_timer = min(SHIELD_MAX_TIME, self.player.shield_timer + SHIELD_KILL_BONUS)
        text = f"+{points}" if self.streak == 1 else f"+{points}  x{self.streak} STREAK"
        self.popups.append([drone.pos.copy(), POPUP_TIME, text, SHIELD_CYAN])
        self.shake_timer = SHAKE_TIME

    def update_level(self):
        while self.level < 1 + self.score // POINTS_PER_LEVEL:
            self.level += 1
            for drone in self.drones:
                drone.set_level(self.level)
            if len(self.drones) + len(self.drone_respawns) < DRONE_MAX_COUNT:
                self.drones.append(self.spawn_drone())
            self.level_banner_timer = LEVEL_BANNER_TIME
            self.sounds.play("level")

    def collect_batteries(self):
        for battery in self.batteries[:]:
            if self.player.rect.colliderect(battery.rect):
                self.batteries.remove(battery)
                self.score += BATTERY_POINTS
                self.batteries_collected += 1
                self.popups.append([battery.pos.copy(), POPUP_TIME, f"+{BATTERY_POINTS}", BATTERY_YELLOW])
                self.spawn_particles(battery.pos, BATTERY_YELLOW, 12, 160)
                self.sounds.play("battery")
                self.batteries.append(self.spawn_battery())

    def check_collisions(self):
        for drone in self.drones[:]:
            if not drone.touches(self.player.rect):
                continue
            if self.player.shield_timer > 0:
                self.destroy_drone(drone)
            elif self.player.hit():
                drone.back_off(self.player.pos)
                self.robot_hurt()
                return

        boss = self.boss
        if boss is not None and boss.touches(self.player.rect):
            if boss.state == BOSS_STUNNED:
                self.damage_boss()
            elif boss.state != BOSS_RECOVER and self.player.hit():
                boss.recover()
                self.robot_hurt()

    def robot_hurt(self):
        self.hit_flash_timer = HIT_FLASH_TIME
        self.shake_timer = SHAKE_TIME
        self.spawn_particles(self.player.pos, self.player.trim, 14)
        self.sounds.play("hit")
        if self.player.lives == 0:
            self.end_round()

    def end_round(self):
        self.new_best = self.best_score > 0 and self.score > self.best_score
        if self.score > self.best_score:
            self.best_score = self.score
            save_best_score(self.best_score)
        self.state = STATE_GAME_OVER
        self.sounds.play("game over")

    def draw(self):
        shake = pygame.Vector2(0, 0)
        if self.shake_timer > 0 and self.state == STATE_PLAYING:
            shake = random_direction() * SHAKE_STRENGTH * self.shake_timer / SHAKE_TIME
        self.camera.offset += shake
        self.draw_world()
        self.camera.offset -= shake
        if self.state == STATE_WELCOME:
            self.draw_welcome()
        elif self.state in (STATE_PLAYING, STATE_PAUSED):
            self.draw_hit_flash()
            self.draw_minimap()
            self.draw_battery_arrow()
            self.draw_hud()
            self.draw_level_banner()
            if self.state == STATE_PAUSED:
                self.draw_pause()
        elif self.state == STATE_GAME_OVER:
            self.draw_game_over()
        self.draw_text(f"{PHASE_OF_STATE[self.state]}  -  {self.difficulty}", self.text_font, TEXT_GREY,
                       (16, SCREEN_HEIGHT - 22), anchor="midleft")
        pygame.display.flip()

    def draw_hit_flash(self):
        if self.hit_flash_timer > 0:
            self.red_flash.set_alpha(round(HIT_FLASH_ALPHA * self.hit_flash_timer / HIT_FLASH_TIME))
            self.screen.blit(self.red_flash, (0, 0))

    def draw_minimap(self):
        if not self.show_minimap:
            return
        area = self.minimap.get_rect(bottomright=(SCREEN_WIDTH - MINIMAP_MARGIN, SCREEN_HEIGHT - MINIMAP_MARGIN))
        self.screen.blit(self.minimap, area)

        def to_minimap(position):
            return (area.x + position[0] * MINIMAP_SCALE, area.y + position[1] * MINIMAP_SCALE)

        view = self.camera.view
        frame = pygame.Rect(to_minimap(view.topleft), (view.width * MINIMAP_SCALE, view.height * MINIMAP_SCALE))
        pygame.draw.rect(self.screen, WHITE, frame, 1)
        radar = view.inflate(2 * RADAR_RANGE, 2 * RADAR_RANGE)
        radar_frame = pygame.Rect(to_minimap(radar.topleft), (radar.width * MINIMAP_SCALE, radar.height * MINIMAP_SCALE))
        pygame.draw.rect(self.screen, TEXT_GREY, radar_frame.clip(area), 1)
        for battery in self.batteries:
            pygame.draw.circle(self.screen, BATTERY_YELLOW, to_minimap(battery.pos), 2)
        for battery in self.big_batteries:
            pygame.draw.circle(self.screen, DEPOT_GREEN, to_minimap(battery.pos), 3)
        if self.shield is not None:
            pygame.draw.circle(self.screen, SHIELD_CYAN, to_minimap(self.shield.pos), 3)
        for drone in self.drones:
            if radar.collidepoint(drone.pos):
                pygame.draw.circle(self.screen, DRONE_RED, to_minimap(drone.pos), 2)
        if self.boss is not None and radar.collidepoint(self.boss.pos):
            pygame.draw.circle(self.screen, BOSS_ORANGE, to_minimap(self.boss.pos), 4)
        pygame.draw.circle(self.screen, self.player.trim, to_minimap(self.player.pos), 3)
        pygame.draw.rect(self.screen, TEXT_GREY, area, 1)

    def draw_pause(self):
        middle = SCREEN_WIDTH // 2
        self.screen.blit(self.overlay, (0, 0))
        self.draw_text("PAUSED", self.title_font, WHITE, (middle, 250))
        self.draw_text("P (in the control_node window): resume", self.text_font, TEXT_GREY, (middle, 440))
        self.draw_text(f"N: sound {'off' if self.sounds.muted else 'on'}    F11 (in this window): fullscreen",
                       self.text_font, TEXT_GREY, (middle, 485))

    def draw_world(self):
        self.screen.blit(self.floor, (0, 0), self.camera.view)
        for belt in self.conveyors:
            if self.camera.can_see(belt.rect):
                belt.draw(self.screen, self.camera, self.world_time)
        for vent in self.vents:
            if self.camera.can_see(vent.rect):
                vent.draw_grate(self.screen, self.camera)
        if self.camera.can_see(DEPOT_AREA):
            self.draw_charging_pads()
        if self.boss is not None:
            self.boss.draw_lane(self.screen, self.camera)
        for obstacle in self.obstacles:
            if self.camera.can_see(obstacle.rect):
                obstacle.draw(self.screen, self.camera)
        for battery in self.batteries + self.big_batteries:
            if self.camera.can_see(battery.rect.inflate(40, 40)):
                battery.draw(self.screen, self.camera)
        if self.shield is not None and self.camera.can_see(self.shield.rect.inflate(30, 30)):
            self.shield.draw(self.screen, self.camera)
        if self.state != STATE_GAME_OVER:
            self.player.draw(self.screen, self.camera)
        for press in self.presses:
            if self.camera.can_see(press.zone.inflate(140, 140)):
                press.draw(self.screen, self.camera, self.world_time)
        for vent in self.vents:
            if self.camera.can_see(vent.rect.inflate(2 * STEAM_RADIUS + 140, 2 * STEAM_RADIUS + 140)):
                vent.draw_cloud(self.screen, self.camera, self.world_time)
        if self.player.hidden and self.state == STATE_PLAYING:
            label = self.text_font.render("hidden", True, STEAM_WHITE)
            self.screen.blit(label, label.get_rect(center=self.camera.to_screen(self.player.pos) - (0, 44)))
        for drone in self.drones + ([self.boss] if self.boss else []):
            if self.camera.can_see(drone.rect.inflate(40, 100)):
                drone.draw(self.screen, self.camera, self.text_font)
        for position, _, time_left, colour in self.particles:
            pygame.draw.circle(self.screen, colour, self.camera.to_screen(position), 1 + 3 * time_left / PARTICLE_TIME)
        for position, time_left, text, colour in self.popups:
            image = self.text_font.render(text, True, colour)
            fade = min(1.0, time_left / POPUP_TIME)
            image.set_alpha(round(255 * fade))
            rise = POPUP_RISE * (1 - fade)
            self.screen.blit(image, image.get_rect(center=self.camera.to_screen(position) - (0, 30 + rise)))

    def draw_charging_pads(self):
        empty = self.empty_pads()
        for pad in CHARGING_PADS:
            charge = 1 - self.pad_timers[pad] / BIG_BATTERY_INTERVAL
            centre = self.camera.to_screen(pad)
            pygame.draw.circle(self.screen, CONVEYOR_DARK, centre, CHARGING_PAD_RADIUS)
            pygame.draw.circle(self.screen, MACHINE_GREY, centre, CHARGING_PAD_RADIUS, width=3)
            if pad in empty:
                ring = pygame.Rect(0, 0, 2 * CHARGING_PAD_RADIUS - 10, 2 * CHARGING_PAD_RADIUS - 10)
                ring.center = (round(centre.x), round(centre.y))
                pygame.draw.arc(self.screen, DEPOT_GREEN, ring, math.pi / 2, math.pi / 2 + math.tau * charge, 4)
            else:
                pygame.draw.circle(self.screen, DEPOT_GREEN, centre, CHARGING_PAD_RADIUS - 6, width=4)

    def draw_hud(self):
        middle_y = HUD_HEIGHT // 2
        self.screen.blit(self.hud_bar, (0, 0))
        self.draw_text(f"Score {self.score}", self.text_font, WHITE, (16, middle_y), anchor="midleft")
        self.draw_dash_meter(middle_y)
        self.draw_text(f"Level {self.level}", self.text_font, TEXT_GREY, (SCREEN_WIDTH // 2, middle_y))
        if self.player.shield_timer > 0:
            streak = f"   x{self.streak}" if self.streak > 1 else ""
            self.draw_text(f"Shield {math.ceil(self.player.shield_timer)}{streak}", self.text_font, SHIELD_CYAN,
                           (SHIELD_HUD_X, middle_y), anchor="midleft")

        first_slot_x = SCREEN_WIDTH - 16 - PLAYER_LIVES * 28 + 8
        self.draw_text("Lives", self.text_font, WHITE, (first_slot_x - 10, middle_y), anchor="midright")
        for i in range(PLAYER_LIVES):
            slot = pygame.Rect(first_slot_x + i * 28, middle_y - 10, 20, 20)
            if i < self.player.lives:
                pygame.draw.rect(self.screen, self.player.colour, slot, border_radius=4)
            pygame.draw.rect(self.screen, self.player.trim, slot, width=2, border_radius=4)

    def draw_dash_meter(self, middle_y):
        label = self.draw_text("Dash", self.text_font, TEXT_GREY, (DASH_METER_X, middle_y), anchor="midleft")
        bar = pygame.Rect(label.right + 8, middle_y - 6, DASH_METER_WIDTH, 12)
        ready = 1 - self.player.dash_cooldown / DASH_COOLDOWN
        pygame.draw.rect(self.screen, self.player.colour, (bar.x, bar.y, round(bar.width * ready), bar.height), border_radius=3)
        pygame.draw.rect(self.screen, self.player.trim if ready >= 1 else TEXT_GREY, bar, width=2, border_radius=3)

    def draw_level_banner(self):
        if self.level_banner_timer <= 0:
            return
        image = self.heading_font.render(f"Level {self.level}", True, BATTERY_YELLOW)
        image.set_alpha(round(255 * min(1.0, 2 * self.level_banner_timer / LEVEL_BANNER_TIME)))
        self.screen.blit(image, image.get_rect(center=(SCREEN_WIDTH // 2, HUD_HEIGHT + 60)))

    def draw_battery_arrow(self):
        if not any(self.camera.can_see(battery.rect) for battery in self.batteries):
            nearest = min(self.batteries, key=lambda battery: battery.pos.distance_to(self.player.pos))
            self.draw_edge_arrow(nearest.pos, BATTERY_YELLOW, BATTERY_DARK)
        if self.shield is not None and not self.camera.can_see(self.shield.rect):
            self.draw_edge_arrow(self.shield.pos, SHIELD_CYAN, SHIELD_DARK)

    def draw_edge_arrow(self, target, colour, outline):
        direction = target - self.player.pos
        if direction.length_squared() == 0:
            return
        direction.normalize_ip()

        area = pygame.Rect(ARROW_MARGIN, HUD_HEIGHT + ARROW_MARGIN,
                           SCREEN_WIDTH - 2 * ARROW_MARGIN, SCREEN_HEIGHT - HUD_HEIGHT - 2 * ARROW_MARGIN)
        start = pygame.Vector2(area.center)
        distances = []
        if direction.x != 0:
            distances.append(((area.right if direction.x > 0 else area.left) - start.x) / direction.x)
        if direction.y != 0:
            distances.append(((area.bottom if direction.y > 0 else area.top) - start.y) / direction.y)
        tip_centre = start + direction * min(distances)

        side = pygame.Vector2(-direction.y, direction.x)
        points = [tip_centre + direction * ARROW_SIZE,
                  tip_centre - direction * ARROW_SIZE * 0.7 + side * ARROW_SIZE * 0.8,
                  tip_centre - direction * ARROW_SIZE * 0.7 - side * ARROW_SIZE * 0.8]
        pygame.draw.polygon(self.screen, colour, points)
        pygame.draw.polygon(self.screen, outline, points, width=2)

    def draw_text(self, text, font, colour, position, anchor="center"):
        image = font.render(text, True, colour)
        rect = image.get_rect(**{anchor: position})
        self.screen.blit(image, rect)
        return rect

    def draw_welcome(self):
        middle = SCREEN_WIDTH // 2
        self.screen.blit(self.overlay, (0, 0))
        self.player.draw(self.screen, self.camera)
        self.draw_text("WELCOME", self.text_font, TEXT_GREY, (middle, 60))
        self.draw_text("ROBO RESCUE", self.title_font, PURPLE_LIGHT, (middle, 130))
        self.draw_text("Battery Run", self.heading_font, BATTERY_YELLOW, (middle, 215))
        if self.user is None:
            self.draw_text("Waiting for the player's data...", self.heading_font, WHITE, (middle, 300))
            self.draw_text(f"Run info_user_node and answer its questions ({USER_TOPIC})",
                           self.text_font, TEXT_GREY, (middle, 350))
        else:
            self.draw_text(f"Hello, {self.user.name}!", self.heading_font, WHITE, (middle, 300))
            self.draw_text(f"User data received: {self.user.username}, age {self.user.age}",
                           self.text_font, TEXT_GREY, (middle, 350))
        if self.best_score > 0:
            self.draw_text(f"Best score {self.best_score}", self.text_font, TEXT_GREY, (middle, 395))
        self.draw_text(f"Difficulty: {self.difficulty} (/difficulty service)", self.text_font, BATTERY_YELLOW,
                       (SCREEN_WIDTH - 16, 60), anchor="midright")
        self.draw_text("Collect batteries and dodge the security drones.", self.text_font, WHITE, (middle, 450))
        self.draw_text("Smash them with a shield, lure them into the presses, hide in the steam.",
                       self.text_font, SHIELD_CYAN, (middle, 488))
        self.draw_text("Big batteries charge in the loading bay. Its guard charges: make it crash, then hit it!",
                       self.text_font, DEPOT_GREEN, (middle, 526))
        self.draw_text("In the control_node window: arrows move    Space: dash    P: pause    M: map    N: sound",
                       self.text_font, TEXT_GREY, (middle, 575))
        if self.user is not None and pygame.time.get_ticks() // PROMPT_BLINK_PERIOD % 2 == 0:
            self.draw_text("Press any key in control_node to start", self.heading_font, WHITE, (middle, 650))

    def draw_game_over(self):
        middle = SCREEN_WIDTH // 2
        self.screen.blit(self.overlay, (0, 0))
        self.draw_text("FINAL", self.text_font, TEXT_GREY, (middle, 60))
        self.draw_text("GAME OVER", self.title_font, DRONE_RED, (middle, 130))
        self.draw_text(f"Score {self.score}", self.heading_font, WHITE, (middle, 235))
        if self.user is not None:
            self.draw_text(f"Username: {self.user.username}  -  Age: {self.user.age}",
                           self.text_font, TEXT_GREY, (middle, 290))
        if self.new_best:
            self.draw_text("New best score!", self.text_font, BATTERY_YELLOW, (middle, 330))
        else:
            self.draw_text(f"Best {self.best_score}", self.text_font, TEXT_GREY, (middle, 330))
        minutes, seconds = divmod(int(self.time_survived), 60)
        self.draw_text(f"Level {self.level}      Time {minutes}:{seconds:02d}", self.text_font, TEXT_GREY, (middle, 380))
        self.draw_text(f"Batteries {self.batteries_collected + self.big_batteries_collected}      Drones smashed {self.drones_destroyed}"
                       + (f"      Guardians {self.bosses_destroyed}" if self.bosses_destroyed else ""),
                       self.text_font, TEXT_GREY, (middle, 420))
        if self.score_published:
            self.draw_text(f"Result published on {RESULT_TOPIC}", self.text_font, DEPOT_GREEN, (middle, 470))
        self.draw_text("Enter (in control_node): play again", self.text_font, WHITE, (middle, 560))
        self.draw_text("Q (in control_node) or close this window: exit", self.text_font, WHITE, (middle, 605))


def main():
    pygame.mixer.pre_init(SAMPLE_RATE, -16, 1, 512)
    pygame.init()
    try:
        GameNode().run()
    except rospy.ROSInterruptException:
        pass
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
