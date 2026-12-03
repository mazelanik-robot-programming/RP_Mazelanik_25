#!/usr/bin/env python3
"""game_node: Robo Rescue: Battery Run, played through ROS1.

The main node of the game. It owns the pygame window and runs the game logic in three phases:

  Phase 1 (Welcome)  waits for the player's data on /user_information (robotinfo_msgs/GameUserMsg)
                     and greets the player by name.
  Phase 2 (Game)     moves the purple robot with the commands control_node publishes on
                     /keyboard_control (std_msgs/String: UP, DOWN, LEFT, RIGHT, DASH, ...).
  Phase 3 (Final)    the last life is lost: calculates the final score and publishes it on
                     /result_information (std_msgs/Int64) for result_game_node.

Part II adds:
  Services    /user_score (GetUserScore): a user's last final score as a % of the best score.
              /difficulty (SetGameDifficulty): "easy", "medium" or "hard"; only in phase1.
  Parameters  ~user_name (string), ~change_player_color (int: 1 red, 2 purple, 3 blue; can be
              changed at any time, e.g. rosparam set /game_node/change_player_color 3) and
              ~screen_param (string: phase1, phase2 or phase3).

The game itself is the one from the first assignment (the Game branch, game.py): you steer a small
purple maintenance robot around a large factory floor, collect batteries and dodge security drones.
The only gameplay change is where the input comes from: the keyboard is read by control_node, so
this window does not react to keys (except F11 for fullscreen).

Run it with:  rosrun robot_info game_node.py
"""

import array
import math
import os
import queue
import random
import threading
import time

import pygame
import rospy
from std_msgs.msg import Int64, String

from robotinfo_msgs.msg import GameUserMsg
from robotinfo_msgs.srv import (GetUserScore, GetUserScoreResponse,
                                SetGameDifficulty, SetGameDifficultyResponse)


# ---------------------------------------------------------------------------
# Constants
# All tunable numbers live here, so the classes below contain no "magic numbers".
# ---------------------------------------------------------------------------

# Screen
SCREEN_WIDTH, SCREEN_HEIGHT = 1280, 720   # F11 switches to fullscreen (scaled, same size inside)
FPS = 60
MAX_DT = 0.05                    # longest time step allowed (s), so one slow frame can't make things jump through walls
TITLE = "Robo Rescue: Battery Run"

# The best score is saved in this file, so it's kept after closing the game.
# It lives in ~/.ros (ROS_HOME), so it does not depend on where the package is built or installed.
BEST_SCORE_FILE = os.path.join(os.environ.get("ROS_HOME", os.path.expanduser("~/.ros")), "robo_rescue_best_score.txt")

# Game states
STATE_WELCOME = "welcome"
STATE_PLAYING = "playing"
STATE_GAME_OVER = "game over"
STATE_PAUSED = "paused"

# ROS
USER_TOPIC = "/user_information"         # robotinfo_msgs/GameUserMsg from info_user_node
CONTROL_TOPIC = "/keyboard_control"      # std_msgs/String from control_node
RESULT_TOPIC = "/result_information"     # std_msgs/Int64 to result_game_node
SCORE_SERVICE = "/user_score"            # GetUserScore: result_game_node asks for a user's score (%)
DIFFICULTY_SERVICE = "/difficulty"       # SetGameDifficulty: info_user_node sets the difficulty
# The node's parameters (private: /game_node/user_name, ...)
PARAM_USER_NAME = "~user_name"
PARAM_PLAYER_COLOR = "~change_player_color"
PARAM_SCREEN = "~screen_param"
PARAM_CHECK_PERIOD = 0.5                 # seconds between checks of ~change_player_color
# The three phases of the assignment (the value of ~screen_param): Welcome, Game (also paused), Final
PHASE_OF_STATE = {STATE_WELCOME: "phase1", STATE_PLAYING: "phase2",
                  STATE_PAUSED: "phase2", STATE_GAME_OVER: "phase3"}
UNKNOWN_USER_SCORE = -1                  # /user_score answer for a user without a finished round
# Commands control_node sends on /keyboard_control (descriptive strings in capital letters)
DIRECTION_COMMANDS = {"UP": (0, -1), "DOWN": (0, 1), "LEFT": (-1, 0), "RIGHT": (1, 0)}
# A terminal only reports key presses (no releases): a held arrow key arrives as one press,
# a pause (the keyboard's repeat delay, about 0.5 s) and then a quick stream of repeats.
# So a direction stays "held" for KEY_FIRST_HOLD seconds after a new press, and every repeat
# keeps it held for KEY_REPEAT_HOLD more. Releasing the key stops the robot right after that.
KEY_FIRST_HOLD = 0.6
KEY_REPEAT_HOLD = 0.15

# Text and screens
TITLE_FONT_SIZE = 140
HEADING_FONT_SIZE = 72
TEXT_FONT_SIZE = 36
OVERLAY_ALPHA = 170              # how strongly the map is dimmed behind the welcome / game over text (0-255)
PROMPT_BLINK_PERIOD = 500        # milliseconds the "press any key" prompt stays on or off

# World (the map is bigger than the screen)
WORLD_WIDTH, WORLD_HEIGHT = 4000, 3000   # about 3 x 4 screens
WALL_THICKNESS = 40
TILE_SIZE = 80
STRIPE_WIDTH = 20                # width of one hazard stripe on the border walls
MARKING_WIDTH = 6                # width of the painted lines on the floor

# Colours (R, G, B)
PURPLE = (128, 0, 200)           # the player robot
PURPLE_LIGHT = (190, 120, 245)   # robot trim: outline and antenna
# ~change_player_color: value -> (body, trim) of the robot
PLAYER_COLOURS = {1: ((205, 30, 50), (255, 130, 140)),     # red
                  2: (PURPLE, PURPLE_LIGHT),                # purple (the default)
                  3: ((30, 80, 220), (120, 170, 255))}      # blue
PLAYER_COLOUR_NAMES = {1: "red", 2: "purple", 3: "blue"}
DEFAULT_PLAYER_COLOUR = 2
FLOOR = (30, 32, 40)
GRID = (42, 45, 56)
WALL = (70, 74, 88)
MARKING = (78, 70, 30)           # painted lines on the floor
HAZARD_YELLOW = (240, 200, 20)
MACHINE_GREY = (120, 125, 135)
MACHINE_DARK = (62, 66, 78)
CRATE_BROWN = (150, 105, 60)
CRATE_DARK = (96, 64, 34)
CONVEYOR_DARK = (50, 52, 60)
CONVEYOR_STRIPE = (82, 86, 98)
PILLAR_GREY = (160, 160, 150)
LIGHT_GREEN = (70, 220, 110)     # blinking lights on the machines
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

# Player
PLAYER_SIZE = 40
PLAYER_SPEED = 260               # pixels per second
PLAYER_TURN_SPEED = 14           # radians per second the robot turns to face its direction
PLAYER_LIVES = 3
INVINCIBLE_TIME = 1.5            # seconds of invincibility after a hit
INVINCIBLE_BLINK = 100           # milliseconds the robot is shown / hidden while invincible
DASH_SPEED = 2.6 * PLAYER_SPEED  # Space: a short burst of speed to escape (or catch) a drone
DASH_TIME = 0.18                 # seconds a dash lasts
DASH_COOLDOWN = 2.5              # seconds before the next dash is ready
DASH_TRAIL_TIME = 0.25           # seconds a fading afterimage of the robot stays behind a dash

# Camera
CAMERA_SMOOTHING = 8             # higher = follows the robot more tightly

# Obstacles
CRATE_SIZE = 80                  # one crate; a "crate stack" is several in a row
BLINK_PERIOD = 600               # milliseconds between machine lights switching

# Drones
DRONE_RADIUS = 16                # touching distance (and half the size of its collision box)
DRONE_SPEED = 150                # pixels per second while patrolling or searching
DRONE_CHASE_SPEED = 185          # while chasing; slower than the robot, so you can always escape
DRONE_START_COUNT = 10           # (medium; see DIFFICULTIES)
CHASE_RANGE = 350                # a drone notices the robot this close, if no obstacle blocks its view
LOSE_RANGE = 500                 # a chasing drone loses the robot beyond this distance
SEARCH_TIME = 3.0                # seconds a drone searches where it last saw the robot
NOTICE_COOLDOWN = 2.0            # seconds a drone ignores the robot after hitting it
SCAN_TURN_SPEED = 3.0            # radians per second a searching drone turns, looking around
ROTOR_SPIN_SPEED = 25            # radians per second (only for drawing)

# Drone states
DRONE_PATROL = "patrol"          # flying straight, bouncing off walls and obstacles
DRONE_CHASE = "chase"            # flying straight at the robot
DRONE_SEARCH = "search"          # lost the robot: checking where it was last seen
DRONE_FLEE = "flee"              # the robot has a shield: fly away from it

# The loading bay (the depot): an open yard in the bottom-right corner with charging pads where
# big batteries keep appearing. Crates and a machine around its edge (in OBSTACLES) give the
# boss something to crash into
DEPOT_AREA = pygame.Rect(3160, 2260, 800, 700)     # the whole bay, up to the map's corner walls
CHARGING_PADS = [(3480, 2560), (3640, 2730), (3460, 2800)]   # centres; one big battery each
CHARGING_PAD_RADIUS = 36
BIG_BATTERY_POINTS = 30
BIG_BATTERY_SIZE = 44
BIG_BATTERY_INTERVAL = 8.0       # seconds between new big batteries (on an empty pad)
DEPOT_GREEN = (60, 230, 120)     # colour of the big batteries and the charging pads
BAY_FLOOR = (44, 47, 58)         # the bay's concrete is a bit lighter than the factory floor

# The boss ("the Charger"): a big drone that guards the loading bay. It aims (a red lane shows
# where it will go), then charges in a straight line. If it crashes into an obstacle or a wall it
# is stunned for a moment, and touching it then damages it. Touching it otherwise costs a life
BOSS_RADIUS = 30
BOSS_HEALTH = 3                  # hits needed to destroy it
BOSS_HOVER_SPEED = 90            # pixels per second while it hovers around the bay
BOSS_HOVER_RADIUS = 160          # size of the circle it hovers on
BOSS_SIGHT = 600                 # it starts a charge at the robot this close (if it can see it)...
BOSS_LEASH = DEPOT_AREA.inflate(500, 500)   # ...and only while the robot is inside this area
BOSS_AIM_TIME = 1.0              # seconds it aims before charging...
BOSS_LOCK_TIME = 0.35            # ...the last part of it with its direction locked (dodge now!)
BOSS_CHARGE_SPEED = 720          # much faster than the robot, but in a straight line
BOSS_CHARGE_DISTANCE = 1100      # longest charge
BOSS_STUN_TIME = 2.2             # seconds it is stunned after crashing (hit it now!)
BOSS_RECOVER_TIME = 1.0          # seconds it pauses after a charge, a hit or hitting the robot
BOSS_POINTS = 200
BOSS_RESPAWN_TIME = 45.0         # seconds until a new boss guards the bay
BOSS_HOVER, BOSS_AIM, BOSS_CHARGE, BOSS_STUNNED, BOSS_RECOVER = "hover", "aim", "charge", "stunned", "recover"
BOSS_ORANGE = (255, 120, 30)
BOSS_DARK = (120, 40, 10)

# Conveyor belts: floor that moves. They aren't solid: the robot can drive onto them and is
# carried along (faster when it goes with the belt, slower against it). Drones fly over them.
BELT_SPEED = 150                 # pixels per second the belt carries the robot
BELT_WIDTH = 100
CHEVRON_GAP = 40                 # distance between the arrows painted on a belt

# Presses: on some belts, two hydraulic jaws in housings on both sides of the belt slam
# together across it on a steady rhythm. Whatever is between them gets crushed: drones are
# destroyed, the boss loses health, the robot loses a life (unless shielded)
PRESS_LENGTH = 80                # how long the jaws are, along the belt
HOUSING_DEPTH = 50               # the solid housings stick out this far from each side of the belt
PRESS_OPEN_TIME = 2.2            # seconds open (safe)...
PRESS_WARN_TIME = 0.8            # ...blinking amber light, jaws twitching (get out!)...
PRESS_CLOSE_TIME = 0.1           # ...slamming shut...
PRESS_SHUT_TIME = 0.4            # ...shut (crushes)...
PRESS_OPENING_TIME = 0.6         # ...pulling back (safe)
PRESS_CYCLE = PRESS_OPEN_TIME + PRESS_WARN_TIME + PRESS_CLOSE_TIME + PRESS_SHUT_TIME + PRESS_OPENING_TIME
LIGHT_AMBER = (255, 170, 30)

# Steam vents: floor grates that puff a cloud of steam now and then. While the robot is
# inside a cloud, drones (and the boss) can't see it
VENT_SIZE = 90                   # the grate
STEAM_RADIUS = 125               # the cloud at full size
VENT_IDLE_TIME = 4.0             # seconds without steam...
VENT_STEAM_TIME = 5.0            # ...then this long with a cloud (it grows and shrinks at the ends)
VENT_CYCLE = VENT_IDLE_TIME + VENT_STEAM_TIME
STEAM_WHITE = (225, 230, 240)

# Spawning
SPAWN_SAFE_DISTANCE = 400        # drones/batteries never appear this close to the robot
SPAWN_MARGIN = 20                # gap kept from obstacles when spawning

# Batteries and score
BATTERY_COUNT = 8                # batteries on the map at the same time (outside the depot)
BATTERY_SIZE = 32                # pickup box; the battery is drawn a bit smaller
BATTERY_SPACING = 300            # a new battery appears at least this far from the others
BATTERY_PULSE_SPEED = 4          # radians per second of the glowing ring (only for drawing)
BATTERY_POINTS = 10
SURVIVAL_POINTS_PER_SECOND = 1
POPUP_TIME = 1.0                 # seconds the "+10" stays visible after a pickup
POPUP_RISE = 40                  # pixels it floats up in that time

# Shield power-up: for a few seconds drones can't hurt the robot, flee from it, and are
# destroyed if it catches them (dashing helps)
SHIELD_SIZE = 32                 # pickup box
SHIELD_TIME = 6.0                # seconds the shield lasts
SHIELD_WARNING_TIME = 1.5        # the bubble blinks when this little time is left
SHIELD_SPAWN_DELAY = 12.0        # seconds without a shield (on the map or on the robot) before a new one appears
SHIELD_RADIUS = 30               # size of the bubble drawn around the robot
DRONE_POINTS = 25                # for destroying a drone; a streak in one shield gives 25, 50, 75...
SHIELD_KILL_BONUS = 3.0          # each drone destroyed adds this many seconds to the shield...
SHIELD_MAX_TIME = 12.0           # ...up to this much shield time left
DRONE_RESPAWN_TIME = 12.0        # seconds until a destroyed drone is replaced, far from the robot

# Sound (all sounds are generated by the code, so there are no sound files)
SAMPLE_RATE = 22050
SOUND_VOLUME = 0.3               # overall loudness of the sounds, 0-1
ALERT_SOUND_GAP = 0.6            # seconds between two "spotted!" beeps, so many drones don't make noise

# Effects
PARTICLE_TIME = 0.6              # seconds a spark lives
PARTICLE_DRAG = 4.0              # how quickly sparks slow down
SHAKE_TIME = 0.3                 # seconds the camera shakes after a hit or an explosion
SHAKE_STRENGTH = 7               # pixels

# HUD (the bar at the top of the screen)
HUD_HEIGHT = 44
HUD_ALPHA = 150                  # how dark the bar is (0-255)
ARROW_MARGIN = 34                # distance of the battery arrow from the screen edge
ARROW_SIZE = 14
DASH_METER_X = 190               # where the dash meter starts (after the score)
DASH_METER_WIDTH = 60
SHIELD_HUD_X = SCREEN_WIDTH // 2 + 110              # where "Shield N" shows while the shield is on

# Levels
POINTS_PER_LEVEL = 50
# /difficulty: drones at the start of a round, and how fast they are (x the normal speed)
DIFFICULTIES = {"easy": {"drones": 6, "speed": 0.85},
                "medium": {"drones": DRONE_START_COUNT, "speed": 1.0},
                "hard": {"drones": 14, "speed": 1.15}}
DEFAULT_DIFFICULTY = "medium"
LEVEL_SPEED_FACTOR = 1.10        # drones get 10% faster each level...
DRONE_MAX_SPEED = 0.95 * PLAYER_SPEED   # ...but never faster than this, so you can still escape
DRONE_MAX_COUNT = 24             # one drone joins per level, up to this many
LEVEL_BANNER_TIME = 1.5          # seconds the "Level N" message shows after a level up

# Minimap and hit flash
MINIMAP_SCALE = 1 / 20           # the 4000 x 3000 map becomes a 200 x 150 picture
MINIMAP_MARGIN = 10              # distance from the bottom-right corner of the screen
MINIMAP_ALPHA = 230              # how solid the minimap is (0-255)
RADAR_RANGE = 300                # the minimap only shows drones up to this far beyond the screen edges
HIT_FLASH_TIME = 0.3             # seconds the screen flashes red after a hit
HIT_FLASH_ALPHA = 110            # how strong the red flash starts (0-255)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def clamp(value, low, high):
    """Keep value between low and high."""
    return max(low, min(high, value))


def random_direction():
    """A Vector2 of length 1 pointing in a random direction."""
    angle = random.uniform(0, math.tau)
    return pygame.Vector2(math.cos(angle), math.sin(angle))


def move_and_collide(pos, rect, step, bounds, obstacles):
    """Move a body by step, one axis at a time, stopping at the map edge and at obstacles.

    pos (the centre, a Vector2) and rect (the hitbox) are both updated.
    Returns (hit_x, hit_y): whether something blocked the movement along each axis.
    Handling x and y separately is what makes things slide along a wall when they move
    diagonally into it: the blocked axis stops, the free axis keeps going.
    """
    pos.x += step.x
    rect.centerx = round(pos.x)
    hit_x = False
    if rect.left < bounds.left:
        rect.left, hit_x = bounds.left, True
    elif rect.right > bounds.right:
        rect.right, hit_x = bounds.right, True
    for obstacle in obstacles:
        if rect.colliderect(obstacle.rect):
            if step.x > 0:                       # moving right: stop at its left side
                rect.right = obstacle.rect.left
            elif step.x < 0:                     # moving left: stop at its right side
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
            if step.y > 0:                       # moving down: stop at its top
                rect.bottom = obstacle.rect.top
            elif step.y < 0:                     # moving up: stop at its bottom
                rect.top = obstacle.rect.bottom
            hit_y = True
    if hit_y:
        pos.y = rect.centery

    return hit_x, hit_y


def line_crosses_circle(start, end, centre, radius):
    """True if the straight line from start to end passes within radius of centre."""
    segment = end - start
    length_squared = segment.length_squared()
    t = 0.0 if length_squared == 0 else clamp((centre - start).dot(segment) / length_squared, 0, 1)
    return (start + segment * t).distance_to(centre) < radius


def random_free_position(size, obstacles, bounds, away_from, min_distance):
    """A random spot for a size x size object: inside bounds, SPAWN_MARGIN clear of every
    obstacle, and at least min_distance from away_from (usually the robot).

    Nothing appears in NO_SPAWN_ZONES (the depot has its own batteries).
    If no spot that far away turns up in 200 tries, the farthest free spot found is used.
    """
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
    """The best score saved by an earlier game, or 0 if there is none (or the file is unreadable)."""
    try:
        with open(BEST_SCORE_FILE) as file:
            return max(0, int(file.read().strip()))
    except (OSError, ValueError):
        return 0


def save_best_score(score):
    """Save the best score; if the folder is read-only, the game simply doesn't remember it."""
    try:
        os.makedirs(os.path.dirname(BEST_SCORE_FILE), exist_ok=True)
        with open(BEST_SCORE_FILE, "w") as file:
            file.write(str(score))
    except OSError:
        pass


# ---------------------------------------------------------------------------
# Sound
# ---------------------------------------------------------------------------

# Each sound is one or more layers played together; a layer is a list of notes played one after
# the other: (start frequency, end frequency, seconds, wave) or, with a slow fade-in,
# (start, end, seconds, wave, fade-in seconds). The frequency slides from start to end.
# Waves: "sine" (soft and pure), "triangle" (a bit brighter) and "noise", which is filtered:
# its two numbers are how bright it sounds (low = a soft rumble or whoosh, high = a hiss).
# The number after the layers is the sound's loudness (0-1).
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
    """One layer of a sound as a list of floats (-1..1). Every note fades in and dies away smoothly."""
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
                # white noise through a simple low-pass filter: the lower the frequency, the softer
                blend = 1 - math.exp(-math.tau * frequency / sample_rate)
                smooth += blend * (random.uniform(-1, 1) - smooth)
                value = smooth * 2.5
            else:
                phase += frequency / sample_rate
                if wave == "sine":
                    value = math.sin(math.tau * phase)
                else:                                   # triangle
                    value = 4 * abs(phase % 1 - 0.5) - 1
            envelope = min(1.0, i / (fade_in * sample_rate)) * (1 - progress) ** 2
            samples.append(value * envelope)
    return samples


def synthesize(layers, loudness, sample_rate):
    """Mix the layers of a sound into 16-bit samples, gently limited so nothing clips."""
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
    """All the sound effects. If the computer has no sound device, the game runs silently."""

    def __init__(self):
        self.effects = {}
        self.muted = False
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init(SAMPLE_RATE, -16, 1)
            frequency, size, channels = pygame.mixer.get_init()
        except (pygame.error, TypeError):            # no sound device: play nothing
            return
        if size != -16:                              # we only make 16-bit samples
            return
        for name, (layers, loudness) in SOUND_EFFECTS.items():
            samples = synthesize(layers, loudness, frequency)
            if channels > 1:                         # the same sound in every speaker
                samples = array.array("h", (value for value in samples for _ in range(channels)))
            self.effects[name] = pygame.mixer.Sound(buffer=samples.tobytes())

    def play(self, name):
        if not self.muted and name in self.effects:
            self.effects[name].play()


# ---------------------------------------------------------------------------
# Map
# The floor, grid, painted markings and border walls never change, so they are
# drawn once onto one big surface. Each frame only the part the camera sees is copied.
# ---------------------------------------------------------------------------

def draw_hazard_stripes(surface, rect):
    """Fill rect with diagonal yellow-and-grey hazard stripes."""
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
    """Draw a dashed line between two points (like lane markings on a factory floor)."""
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
    """Return a WORLD_WIDTH x WORLD_HEIGHT surface with the whole static map on it."""
    floor = pygame.Surface((WORLD_WIDTH, WORLD_HEIGHT))
    floor.fill(FLOOR)

    # Tile grid
    for x in range(0, WORLD_WIDTH, TILE_SIZE):
        pygame.draw.line(floor, GRID, (x, 0), (x, WORLD_HEIGHT))
    for y in range(0, WORLD_HEIGHT, TILE_SIZE):
        pygame.draw.line(floor, GRID, (0, y), (WORLD_WIDTH, y))

    # Painted markings so you can tell where you are: a ring in the middle (where the
    # robot starts) and dashed lanes that split the map into thirds.
    centre = (WORLD_WIDTH // 2, WORLD_HEIGHT // 2)
    pygame.draw.circle(floor, MARKING, centre, 150, MARKING_WIDTH)
    pygame.draw.circle(floor, MARKING, centre, 60, MARKING_WIDTH)
    for y in (WORLD_HEIGHT // 3, 2 * WORLD_HEIGHT // 3):
        draw_dashed_line(floor, MARKING, (WALL_THICKNESS, y), (WORLD_WIDTH - WALL_THICKNESS, y))
    for x in (WORLD_WIDTH // 3, 2 * WORLD_WIDTH // 3):
        draw_dashed_line(floor, MARKING, (x, WALL_THICKNESS), (x, WORLD_HEIGHT - WALL_THICKNESS))

    # The loading bay: a lighter concrete slab with a yellow boundary line, parking bays painted
    # along the bottom, and its name. The charging pads on it are drawn each frame (they glow).
    bay = DEPOT_AREA.clip(pygame.Rect(0, 0, WORLD_WIDTH - WALL_THICKNESS, WORLD_HEIGHT - WALL_THICKNESS))
    floor.fill(BAY_FLOOR, bay)
    for x in range(bay.left, bay.right, TILE_SIZE):
        pygame.draw.line(floor, GRID, (x, bay.top), (x, bay.bottom))
    for y in range(bay.top, bay.bottom, TILE_SIZE):
        pygame.draw.line(floor, GRID, (bay.left, y), (bay.right, y))
    for start, end in ((bay.topleft, bay.topright), (bay.topleft, bay.bottomleft)):
        draw_dashed_line(floor, HAZARD_YELLOW, start, end, dash=40, gap=20)
    for x in range(bay.left + 160, bay.right - 40, 100):     # parking bays along the bottom
        pygame.draw.line(floor, MARKING, (x, bay.bottom - 90), (x, bay.bottom), MARKING_WIDTH)
    sign = pygame.font.Font(None, 72).render("LOADING BAY", True, HAZARD_YELLOW)
    sign.set_alpha(70)
    floor.blit(sign, sign.get_rect(center=(bay.centerx + 40, bay.top + 230)))

    # Border walls
    for wall in (
        pygame.Rect(0, 0, WORLD_WIDTH, WALL_THICKNESS),                              # top
        pygame.Rect(0, WORLD_HEIGHT - WALL_THICKNESS, WORLD_WIDTH, WALL_THICKNESS),  # bottom
        pygame.Rect(0, 0, WALL_THICKNESS, WORLD_HEIGHT),                             # left
        pygame.Rect(WORLD_WIDTH - WALL_THICKNESS, 0, WALL_THICKNESS, WORLD_HEIGHT),  # right
    ):
        draw_hazard_stripes(floor, wall)

    return floor


# The obstacles: (x, y, width, height, kind) in map coordinates. The layout was made once with a
# helper script and is fixed: at least 120 px between any two obstacles and between an obstacle
# and the border walls (the robot is 40 px wide), nothing near the map centre where the robot
# starts, and every part of the floor reachable. A fixed layout is always fair.
OBSTACLES = [
    # top-left
    (300, 200, 160, 200, "machine"), (880, 320, 60, 60, "pillar"), (1220, 400, 240, 200, "machine"),
    (940, 660, 60, 60, "pillar"), (480, 800, 160, 240, "machine"),
    (1000, 960, 160, 80, "crate"),
    # top-middle
    (2080, 180, 60, 60, "pillar"), (1660, 460, 240, 240, "machine"),
    (2200, 480, 160, 80, "crate"), (2440, 840, 240, 160, "machine"),
    (2100, 900, 80, 80, "crate"),
    # top-right
    (2920, 180, 160, 240, "machine"), (3340, 340, 80, 80, "crate"),
    (2860, 720, 240, 160, "machine"), (3620, 720, 200, 160, "machine"),
    # middle-left
    (660, 1200, 160, 80, "crate"), (260, 1220, 200, 200, "machine"), (1260, 1240, 200, 240, "machine"),
    (720, 1440, 60, 60, "pillar"), (1020, 1440, 80, 160, "crate"), (540, 1740, 160, 80, "crate"),
    (1020, 1840, 80, 160, "crate"),
    # middle
    (1820, 1100, 60, 60, "pillar"), (2460, 1360, 160, 200, "machine"), (1380, 1760, 60, 60, "pillar"),
    (2400, 1840, 200, 160, "machine"),
    # middle-right
    (3100, 1060, 80, 160, "crate"), (3340, 1100, 160, 80, "crate"), (3660, 1300, 60, 60, "pillar"),
    (3180, 1640, 240, 240, "machine"),
    (2780, 1660, 60, 60, "pillar"),
    # bottom-left
    (460, 2040, 80, 240, "crate"), (700, 2160, 80, 160, "crate"), (200, 2180, 60, 60, "pillar"),
    (1180, 2560, 80, 160, "crate"), (440, 2620, 240, 80, "crate"), (960, 2760, 60, 60, "pillar"),
    # bottom-middle
    (1400, 2060, 160, 200, "machine"), (1980, 2280, 240, 80, "crate"), (2660, 2300, 60, 60, "pillar"),
    (1480, 2640, 60, 60, "pillar"), (2380, 2720, 60, 60, "pillar"),
    # bottom-right
    (2760, 2040, 60, 60, "pillar"), (2720, 2540, 240, 200, "machine"),
    # around the edge of the loading bay
    (3240, 2340, 160, 80, "crate"), (3640, 2320, 200, 160, "machine"), (3240, 2660, 80, 160, "crate"),
    (3720, 2720, 60, 60, "pillar"),
]


# Conveyor belts: (x, y, length or width, ..., direction). Long side 360 px, BELT_WIDTH across.
CONVEYORS = [
    (160, 660, BELT_WIDTH, 360, "down"), (2580, 200, BELT_WIDTH, 360, "up"),
    (1440, 860, 360, BELT_WIDTH, "right"), (3560, 200, BELT_WIDTH, 360, "down"),
    (2800, 1360, 360, BELT_WIDTH, "left"), (3720, 1620, BELT_WIDTH, 360, "down"),
    (1700, 1940, BELT_WIDTH, 360, "up"), (1860, 2700, 360, BELT_WIDTH, "right"),
    (3180, 2020, 360, BELT_WIDTH, "right"),
]
BELT_DIRECTIONS = {"right": (1, 0), "left": (-1, 0), "down": (0, 1), "up": (0, -1)}
PRESS_BELTS = [1, 2, 4, 6, 7, 8]  # belts (indexes into CONVEYORS) with a press; its housings keep 90+ px from everything

# Centres of the steam vents
STEAM_VENTS = [(220, 2640), (3740, 1200), (1420, 300), (1940, 840), (440, 1580), (1540, 1680), (2480, 540), (2540, 1180)]

# Places where random batteries, shields and drones never appear
NO_SPAWN_ZONES = ([DEPOT_AREA] + [pygame.Rect(x, y, w, h) for x, y, w, h, _ in CONVEYORS]
                  + [pygame.Rect(x - VENT_SIZE // 2, y - VENT_SIZE // 2, VENT_SIZE, VENT_SIZE) for x, y in STEAM_VENTS])


# ---------------------------------------------------------------------------
# Camera
# ---------------------------------------------------------------------------

class Camera:
    """A screen-sized window onto the map that follows a target smoothly.

    Everything in the game has a position on the map (world coordinates). The camera
    stores which map point is at the top-left corner of the screen; things are drawn at
    "world position minus that corner". The camera never leaves the map.
    """

    def __init__(self):
        self.offset = pygame.Vector2(0, 0)

    def target_offset(self, target):
        """The offset that would put target in the middle of the screen, kept inside the map."""
        return pygame.Vector2(
            clamp(target[0] - SCREEN_WIDTH / 2, 0, WORLD_WIDTH - SCREEN_WIDTH),
            clamp(target[1] - SCREEN_HEIGHT / 2, 0, WORLD_HEIGHT - SCREEN_HEIGHT),
        )

    def snap(self, target):
        """Jump straight to target (used when a round starts)."""
        self.offset = self.target_offset(target)

    def update(self, target, dt):
        """Move part of the way towards target. Using exp() makes this frame-rate independent."""
        blend = 1 - math.exp(-CAMERA_SMOOTHING * dt)
        self.offset += (self.target_offset(target) - self.offset) * blend

    @property
    def view(self):
        """The part of the map on screen, as a Rect in world coordinates (whole pixels)."""
        return pygame.Rect(round(self.offset.x), round(self.offset.y), SCREEN_WIDTH, SCREEN_HEIGHT)

    def to_screen(self, thing):
        """Convert a world Rect or point to screen coordinates."""
        view = self.view
        if isinstance(thing, pygame.Rect):
            return thing.move(-view.x, -view.y)
        return pygame.Vector2(thing) - view.topleft

    def can_see(self, rect):
        """True if any part of the world Rect is on screen (so it is worth drawing)."""
        return self.view.colliderect(rect)


# ---------------------------------------------------------------------------
# Obstacle
# ---------------------------------------------------------------------------

class Obstacle:
    """A solid factory object (machine, crate stack, pillar or press housing) that blocks the robot."""

    def __init__(self, x, y, width, height, kind):
        self.rect = pygame.Rect(x, y, width, height)
        self.kind = kind

    def draw(self, surface, camera):
        """Draw the obstacle where the camera sees it."""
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
        """Grey block with a control panel whose lights blink, and vents below it."""
        pygame.draw.rect(surface, MACHINE_GREY, rect, border_radius=6)
        pygame.draw.rect(surface, MACHINE_DARK, rect, width=3, border_radius=6)
        panel = pygame.Rect(rect.x + 12, rect.y + 12, rect.width - 24, 28)
        pygame.draw.rect(surface, MACHINE_DARK, panel, border_radius=4)
        # Each machine blinks a little differently, because its position is mixed into the pattern.
        step = pygame.time.get_ticks() // BLINK_PERIOD + self.rect.x // CRATE_SIZE
        for i, colour in enumerate((LIGHT_GREEN, LIGHT_RED, LIGHT_GREEN)):
            lit = (step + i) % 2 == 0
            centre = (panel.x + 18 + i * 22, panel.centery)
            pygame.draw.circle(surface, colour if lit else LIGHT_OFF, centre, 6)
        for y in range(rect.y + 56, rect.bottom - 12, 14):
            pygame.draw.line(surface, MACHINE_DARK, (rect.x + 16, y), (rect.right - 16, y), 2)

    def draw_crates(self, surface, rect):
        """A stack of wooden crates (squares with crossed planks), side by side or on top."""
        for x in range(rect.left, rect.right, CRATE_SIZE):
            for y in range(rect.top, rect.bottom, CRATE_SIZE):
                crate = pygame.Rect(x, y, CRATE_SIZE, CRATE_SIZE).inflate(-4, -4)
                pygame.draw.rect(surface, CRATE_BROWN, crate)
                pygame.draw.rect(surface, CRATE_DARK, crate, width=3)
                pygame.draw.line(surface, CRATE_DARK, crate.topleft, crate.bottomright, 3)
                pygame.draw.line(surface, CRATE_DARK, crate.topright, crate.bottomleft, 3)

    def draw_housing(self, surface, rect):
        """The housing of a press: a dark steel block with bolts in the corners."""
        pygame.draw.rect(surface, MACHINE_DARK, rect, border_radius=4)
        pygame.draw.rect(surface, MACHINE_GREY, rect, width=3, border_radius=4)
        for corner in (rect.topleft, rect.topright, rect.bottomleft, rect.bottomright):
            bolt = pygame.Vector2(corner) + ((7 if corner[0] == rect.left else -7), (7 if corner[1] == rect.top else -7))
            pygame.draw.circle(surface, MACHINE_GREY, bolt, 3)

    def draw_pillar(self, surface, rect):
        """A concrete pillar with a hazard-striped edge."""
        draw_hazard_stripes(surface, rect)
        pygame.draw.rect(surface, PILLAR_GREY, rect.inflate(-16, -16))


class Conveyor:
    """A conveyor belt in the floor. Chevrons painted on it slide along to show which way it runs."""

    def __init__(self, x, y, width, height, direction):
        self.rect = pygame.Rect(x, y, width, height)
        self.direction = pygame.Vector2(BELT_DIRECTIONS[direction])

    def carries(self, point):
        """True if point (the robot's centre) is on the belt."""
        return self.rect.collidepoint(point)

    def draw(self, surface, camera, time):
        """Dark belt, side rails, and chevrons (arrow heads) moving in the belt's direction."""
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
        for side in (-1, 1):                            # rails along both long edges
            offset = across * (half_width + 10) * side
            pygame.draw.line(surface, MACHINE_GREY, start + offset, start + along * length + offset, 4)


class Press:
    """Two jaws that slam together across the middle of a conveyor belt, from the sides.

    The housings (solid, added to the obstacles) sit on both sides of the belt; the jaws slide out
    of them over the belt. Every press runs the same cycle (open, warning, closing, shut, opening),
    each shifted in time so they don't all slam together.
    """

    def __init__(self, belt, index):
        self.horizontal = belt.direction.x != 0              # the belt runs left-right
        self.belt = belt.rect
        middle = belt.rect.center
        if self.horizontal:                                  # jaws come from above and below
            self.zone = pygame.Rect(0, 0, PRESS_LENGTH, belt.rect.height)
            self.zone.center = middle
            self.housings = [pygame.Rect(self.zone.x, belt.rect.top - HOUSING_DEPTH, PRESS_LENGTH, HOUSING_DEPTH),
                             pygame.Rect(self.zone.x, belt.rect.bottom, PRESS_LENGTH, HOUSING_DEPTH)]
        else:                                                # jaws come from the left and right
            self.zone = pygame.Rect(0, 0, belt.rect.width, PRESS_LENGTH)
            self.zone.center = middle
            self.housings = [pygame.Rect(belt.rect.left - HOUSING_DEPTH, self.zone.y, HOUSING_DEPTH, PRESS_LENGTH),
                             pygame.Rect(belt.rect.right, self.zone.y, HOUSING_DEPTH, PRESS_LENGTH)]
        self.offset = index * 1.1                            # seconds: spreads the slams out
        self.was_shut = False

    def phase(self, time):
        """("open" | "warn" | "closing" | "shut" | "opening", how far through that part 0..1)."""
        t = (time + self.offset) % PRESS_CYCLE
        for name, length in (("open", PRESS_OPEN_TIME), ("warn", PRESS_WARN_TIME), ("closing", PRESS_CLOSE_TIME),
                             ("shut", PRESS_SHUT_TIME), ("opening", PRESS_OPENING_TIME)):
            if t < length:
                return name, t / length
            t -= length
        return "open", 0.0

    def closed_amount(self, time):
        """0 = jaws fully back in the housings, 1 = jaws meeting in the middle of the belt."""
        name, progress = self.phase(time)
        if name == "warn":
            return 0.06 * (pygame.time.get_ticks() // 90 % 2)    # a nervous twitch
        return {"open": 0.0, "closing": progress, "shut": 1.0, "opening": 1 - progress}[name]

    def is_shut(self, time):
        return self.phase(time)[0] == "shut"

    def light_colour(self, time):
        name, _ = self.phase(time)
        if name == "warn":
            return LIGHT_AMBER if pygame.time.get_ticks() // 120 % 2 == 0 else LIGHT_OFF
        return LIGHT_GREEN if name == "open" else LIGHT_RED

    def draw(self, surface, camera, time):
        """The two jaws (steel plates with hazard stripes on the face) on their piston rods,
        and a status light on each housing."""
        closed = self.closed_amount(time)
        zone = camera.to_screen(self.zone)
        reach = (zone.height if self.horizontal else zone.width) / 2 * closed
        for side, housing in zip((-1, 1), self.housings):
            if self.horizontal:
                edge = zone.top if side < 0 else zone.bottom
                face = edge - side * reach                       # the jaw's front edge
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
    """A floor grate that puffs a cloud of steam for VENT_STEAM_TIME seconds every VENT_CYCLE seconds."""

    def __init__(self, x, y, index):
        self.pos = pygame.Vector2(x, y)
        self.rect = pygame.Rect(0, 0, VENT_SIZE, VENT_SIZE)
        self.rect.center = (x, y)
        self.offset = index * 1.7                      # seconds: the vents don't all puff together
        self.was_steaming = False
        # The cloud is a few puffs around the centre: (angle, distance, size) of each
        self.puffs = [(i * math.tau / 7, 55 + 15 * (i % 2), 55 + 10 * (i % 3)) for i in range(7)]

    def cloud_radius(self, time):
        """How big the cloud is right now (0 = no steam). It grows and shrinks over half a second."""
        t = (time + self.offset) % VENT_CYCLE - VENT_IDLE_TIME
        if t < 0:
            return 0.0
        return STEAM_RADIUS * min(1.0, t / 0.5, (VENT_STEAM_TIME - t) / 0.5)

    def hides(self, point, time):
        """True if point (the robot's centre) is inside the cloud."""
        return self.pos.distance_to(point) < self.cloud_radius(time)

    def draw_grate(self, surface, camera):
        """A dark grate with slots, drawn on the floor."""
        grate = camera.to_screen(self.rect)
        pygame.draw.rect(surface, CONVEYOR_DARK, grate, border_radius=8)
        for y in range(grate.top + 14, grate.bottom - 10, 12):
            pygame.draw.line(surface, BLACK, (grate.left + 12, y), (grate.right - 12, y), 4)
        pygame.draw.rect(surface, MACHINE_GREY, grate, width=3, border_radius=8)

    def draw_cloud(self, surface, camera, time):
        """Soft white puffs that drift a little; see-through, so the robot is just visible inside."""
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
    """The parts of the minimap that never change: floor, walls and obstacles, shrunk by MINIMAP_SCALE."""
    minimap = pygame.Surface((round(WORLD_WIDTH * MINIMAP_SCALE), round(WORLD_HEIGHT * MINIMAP_SCALE)))
    minimap.fill(FLOOR)
    pygame.draw.rect(minimap, HAZARD_YELLOW, minimap.get_rect(), max(1, round(WALL_THICKNESS * MINIMAP_SCALE)))
    for obstacle in obstacles:
        r = obstacle.rect
        pygame.draw.rect(minimap, MACHINE_GREY, (round(r.x * MINIMAP_SCALE), round(r.y * MINIMAP_SCALE),
                                                 max(1, round(r.width * MINIMAP_SCALE)),
                                                 max(1, round(r.height * MINIMAP_SCALE))))
    for x, y in STEAM_VENTS:                           # steam vents: small white circles
        pygame.draw.circle(minimap, STEAM_WHITE, (round(x * MINIMAP_SCALE), round(y * MINIMAP_SCALE)), 3, 1)
    bay = DEPOT_AREA                                   # the loading bay: a yellow outline
    pygame.draw.rect(minimap, HAZARD_YELLOW, (round(bay.x * MINIMAP_SCALE), round(bay.y * MINIMAP_SCALE),
                                              round(bay.width * MINIMAP_SCALE), round(bay.height * MINIMAP_SCALE)), 1)
    for x, y, w, h, _ in CONVEYORS:                    # conveyor belts: dark stripes
        pygame.draw.rect(minimap, CONVEYOR_STRIPE, (round(x * MINIMAP_SCALE), round(y * MINIMAP_SCALE),
                                                    round(w * MINIMAP_SCALE), round(h * MINIMAP_SCALE)))
    return minimap


# ---------------------------------------------------------------------------
# Player
# ---------------------------------------------------------------------------

class Player:
    """The purple robot. pos is the centre of its body.

    Only the drawing turns: the body (and hitbox) stays an axis-aligned square,
    while the eyes and antenna point in the direction the robot is facing.
    """

    def __init__(self, x, y):
        self.pos = pygame.Vector2(x, y)
        self.rect = pygame.Rect(0, 0, PLAYER_SIZE, PLAYER_SIZE)
        self.rect.center = (round(x), round(y))
        # Angle in radians: 0 = right, pi/2 = down (the screen's y axis points down).
        self.facing = 0.0
        self.lives = PLAYER_LIVES
        self.invincible_timer = 0.0      # > 0 means drones can't hurt the robot right now
        self.move_direction = pygame.Vector2(1, 0)   # last direction moved in (length 1), used to dash
        self.dash_timer = 0.0            # > 0 while dashing
        self.dash_cooldown = 0.0         # > 0 until the next dash is ready
        self.trail = []                  # afterimages left by a dash: [world position, seconds left]
        self.shield_timer = 0.0          # > 0 while the shield is on
        self.hidden = False              # True while inside a steam cloud: drones can't see it
        self.colour, self.trim = PURPLE, PURPLE_LIGHT   # body and outline (~change_player_color)

    def set_colour(self, value):
        """Use the colours of a ~change_player_color value (1 red, 2 purple, 3 blue)."""
        self.colour, self.trim = PLAYER_COLOURS[value]

    def update(self, dt, direction, bounds, obstacles):
        """Move in direction (length 1, or (0, 0) to stand still; it comes from /keyboard_control),
        stay inside bounds and out of obstacles, face the movement."""
        self.invincible_timer = max(0.0, self.invincible_timer - dt)
        self.shield_timer = max(0.0, self.shield_timer - dt)
        self.dash_cooldown = max(0.0, self.dash_cooldown - dt)
        for afterimage in self.trail:
            afterimage[1] -= dt
        self.trail = [afterimage for afterimage in self.trail if afterimage[1] > 0]

        if self.dash_timer > 0:              # dashing: fly straight on, the keys don't steer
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
        """Start a dash in direction (or, if it is (0, 0), where the robot last moved),
        if a dash is ready. True if it started.

        A dash step is at most DASH_SPEED * MAX_DT = 34 px, less than the thinnest obstacle
        (60 px), so the normal sliding collision still stops it at walls and obstacles.
        """
        if self.dash_cooldown > 0 or self.dash_timer > 0:
            return False
        if direction.length_squared() > 0:
            self.move_direction = direction
        self.facing = math.atan2(self.move_direction.y, self.move_direction.x)
        self.dash_timer = DASH_TIME
        self.dash_cooldown = DASH_COOLDOWN
        return True

    def hit(self):
        """A drone touched the robot. Lose a life unless invincible or shielded; True if a life was lost."""
        if self.invincible_timer > 0 or self.shield_timer > 0:
            return False
        self.lives -= 1
        self.invincible_timer = INVINCIBLE_TIME
        return True

    def turn_towards(self, target_angle, dt):
        """Rotate facing towards target_angle by the shortest way, at a limited speed."""
        difference = (target_angle - self.facing + math.pi) % math.tau - math.pi
        max_step = PLAYER_TURN_SPEED * dt
        self.facing = (self.facing + clamp(difference, -max_step, max_step)) % math.tau

    def draw(self, surface, camera):
        """Draw the robot: antenna, rounded body (purple by default), then eyes looking ahead.

        While invincible after a hit, it blinks: every other INVINCIBLE_BLINK ms it isn't drawn.
        """
        for position, time_left in self.trail:      # dash afterimages, fading out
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

        # Antenna first, so the body covers its start and it seems to grow out of the edge.
        tip = centre + forward * (PLAYER_SIZE / 2 + 10)
        pygame.draw.line(surface, self.trim, centre, tip, 3)
        pygame.draw.circle(surface, self.trim, tip, 4)

        pygame.draw.rect(surface, self.colour, body, border_radius=8)
        pygame.draw.rect(surface, self.trim, body, width=2, border_radius=8)

        for eye_side in (-1, 1):
            eye = centre + forward * 4 + side * (9 * eye_side)
            pygame.draw.circle(surface, WHITE, eye, 6)
            pygame.draw.circle(surface, BLACK, eye + forward * 2.5, 3)

        # Shield bubble; it blinks when it's about to run out.
        if self.shield_timer > SHIELD_WARNING_TIME or (
                self.shield_timer > 0 and pygame.time.get_ticks() // 120 % 2 == 0):
            bubble = pygame.Surface((2 * SHIELD_RADIUS + 4, 2 * SHIELD_RADIUS + 4), pygame.SRCALPHA)
            middle = bubble.get_rect().center
            pygame.draw.circle(bubble, SHIELD_CYAN + (50,), middle, SHIELD_RADIUS)
            pygame.draw.circle(bubble, SHIELD_CYAN + (230,), middle, SHIELD_RADIUS, width=3)
            surface.blit(bubble, bubble.get_rect(center=centre))


# ---------------------------------------------------------------------------
# Drone
# ---------------------------------------------------------------------------

class Drone:
    """A red security drone with three behaviours (states):

    PATROL  fly in a straight line and bounce off walls and obstacles.
    CHASE   the robot is within CHASE_RANGE and no obstacle blocks the view: fly straight at it.
    SEARCH  the robot got away (too far, or hidden behind an obstacle): fly to where it was
            last seen and look around for SEARCH_TIME seconds, then go back to patrolling.
    """

    def __init__(self, x, y, level=1, speed_factor=1.0):
        self.speed_factor = speed_factor # from the difficulty
        self.pos = pygame.Vector2(x, y)
        self.rect = pygame.Rect(0, 0, 2 * DRONE_RADIUS, 2 * DRONE_RADIUS)
        self.rect.center = (round(x), round(y))
        self.last_seen = None            # where the robot was when the drone last saw it
        self.search_timer = 0.0
        self.cooldown = 0.0              # > 0 means the drone ignores the robot (just hit it)
        self.radius = DRONE_RADIUS
        self.set_level(level)
        self.start_patrol()

    def set_level(self, level):
        """Speed for this level: LEVEL_SPEED_FACTOR faster per level, never above DRONE_MAX_SPEED."""
        factor = LEVEL_SPEED_FACTOR ** (level - 1) * self.speed_factor
        self.patrol_speed = min(DRONE_SPEED * factor, DRONE_MAX_SPEED)
        self.chase_speed = min(DRONE_CHASE_SPEED * factor, DRONE_MAX_SPEED)

    def start_patrol(self, direction=None):
        """Patrol in the given direction, or in a random one."""
        if direction is None or direction.length_squared() == 0:
            direction = random_direction()
        self.state = DRONE_PATROL
        self.direction = direction.normalize()           # length 1; the speed comes from the level
        self.facing = math.atan2(self.direction.y, self.direction.x)

    def can_see(self, target, obstacles):
        """True if target is in range and the straight line to it doesn't cross an obstacle."""
        if self.cooldown > 0:
            return False
        view_range = LOSE_RANGE if self.state == DRONE_CHASE else CHASE_RANGE
        if self.pos.distance_to(target) > view_range:
            return False
        return not any(obstacle.rect.clipline(self.pos, target) for obstacle in obstacles)

    def sees(self, player, obstacles, clouds):
        """Can this drone see the robot? Not through obstacles, and not through steam clouds
        (clouds is a list of (centre, radius) of the clouds there are right now)."""
        if not self.can_see(player.pos, obstacles):
            return False
        return not any(line_crosses_circle(self.pos, player.pos, centre, radius) for centre, radius in clouds)

    def update(self, dt, bounds, obstacles, player, clouds=()):
        """Decide what to do (notice, chase, flee, search, patrol), then move."""
        self.cooldown = max(0.0, self.cooldown - dt)

        if self.sees(player, obstacles, clouds):
            if player.shield_timer > 0:          # a shielded robot is dangerous: run away
                self.state = DRONE_FLEE
            else:
                self.state = DRONE_CHASE
                self.last_seen = player.pos.copy()
        elif self.state == DRONE_CHASE:          # just lost sight of it
            self.state = DRONE_SEARCH
            self.search_timer = SEARCH_TIME
        elif self.state == DRONE_FLEE:           # got away: patrol on, away from the robot
            self.start_patrol(self.pos - player.pos)

        if self.state == DRONE_FLEE:
            self.fly_towards(self.pos + (self.pos - player.pos), self.patrol_speed, dt, bounds, obstacles)
        elif self.state == DRONE_CHASE:
            self.fly_towards(player.pos, self.chase_speed, dt, bounds, obstacles)
        elif self.state == DRONE_SEARCH:
            if self.pos.distance_to(self.last_seen) > 2:
                self.fly_towards(self.last_seen, self.patrol_speed, dt, bounds, obstacles)
            else:
                self.facing += SCAN_TURN_SPEED * dt          # arrived: look around
            self.search_timer -= dt
            if self.search_timer <= 0:
                self.start_patrol()
        else:
            step = self.direction * self.patrol_speed * dt
            hit_x, hit_y = move_and_collide(self.pos, self.rect, step, bounds, obstacles)
            if hit_x:
                self.direction.x = -self.direction.x             # bounce
            if hit_y:
                self.direction.y = -self.direction.y
            self.facing = math.atan2(self.direction.y, self.direction.x)

    def fly_towards(self, target, speed, dt, bounds, obstacles):
        """Fly straight at target without overshooting it; slide along anything in the way."""
        offset = pygame.Vector2(target) - self.pos
        if offset.length_squared() == 0:
            return
        self.facing = math.atan2(offset.y, offset.x)
        if offset.length() > speed * dt:
            offset.scale_to_length(speed * dt)
        move_and_collide(self.pos, self.rect, offset, bounds, obstacles)

    def back_off(self, away_from):
        """After hitting the robot: fly away from it and ignore it for NOTICE_COOLDOWN seconds."""
        self.start_patrol(self.pos - away_from)
        self.cooldown = NOTICE_COOLDOWN

    def touches(self, rect):
        """True if the drone's circle overlaps rect (uses the point of rect closest to the drone)."""
        closest = (clamp(self.pos.x, rect.left, rect.right), clamp(self.pos.y, rect.top, rect.bottom))
        return self.pos.distance_squared_to(closest) < self.radius ** 2

    def draw(self, surface, camera, font):
        """Four spinning rotors, a red body, a sensor eye and "!" (chasing) or "?" (searching)."""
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


# ---------------------------------------------------------------------------
# Battery
# ---------------------------------------------------------------------------

class Boss(Drone):
    """The Charger: a big orange drone with BOSS_HEALTH health that guards the loading bay.

    HOVER    circle slowly around the bay; when the robot is close (inside BOSS_LEASH) and in
             sight, start aiming.
    AIM      stand still and turn towards the robot, showing a red lane; for the last
             BOSS_LOCK_TIME seconds the direction is locked.
    CHARGE   rush straight along the lane. Crashing into an obstacle or a wall: STUNNED.
             Going the whole distance (or hitting the robot): RECOVER.
    STUNNED  dazed (stars), and the only time it can be hurt by touching it.
    RECOVER  a short pause before hovering again.
    """

    def __init__(self):
        home = pygame.Vector2(DEPOT_AREA.center)
        super().__init__(home.x + BOSS_HOVER_RADIUS, home.y)
        self.home = home
        self.radius = BOSS_RADIUS
        self.rect = pygame.Rect(0, 0, 2 * BOSS_RADIUS, 2 * BOSS_RADIUS)
        self.rect.center = (round(self.pos.x), round(self.pos.y))
        self.health = BOSS_HEALTH
        self.state = BOSS_HOVER
        self.timer = 0.0                 # time left in the current state (aim, stunned, recover)
        self.hover_angle = 0.0
        self.aim = pygame.Vector2(1, 0)  # charge direction (length 1)
        self.lane = 0.0                  # how far the charge would go before hitting something
        self.travelled = 0.0             # distance covered in the current charge
        self.trail = []                  # afterimages while charging: [position, seconds left]

    def sees(self, player, obstacles, clouds):
        if not BOSS_LEASH.collidepoint(player.pos) or self.pos.distance_to(player.pos) > BOSS_SIGHT:
            return False
        if any(obstacle.rect.clipline(self.pos, player.pos) for obstacle in obstacles):
            return False
        return not any(line_crosses_circle(self.pos, player.pos, centre, radius) for centre, radius in clouds)

    def measure_lane(self, bounds, obstacles):
        """How far the boss can charge along self.aim before it hits something (checked in steps)."""
        box = self.rect.copy()
        for distance in range(0, BOSS_CHARGE_DISTANCE, 20):
            box.center = self.pos + self.aim * distance
            if not bounds.contains(box) or box.collidelist([obstacle.rect for obstacle in obstacles]) != -1:
                return distance
        return BOSS_CHARGE_DISTANCE

    def update(self, dt, bounds, obstacles, player, clouds=()):
        """Run the current state; returns an event for the game ("aim", "crash") or None."""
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
            if self.timer > BOSS_LOCK_TIME:                 # still turning to follow the robot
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
        elif self.timer <= 0:                               # stunned or recovering: time is up
            if self.state == BOSS_STUNNED:
                self.recover()
            else:
                self.state = BOSS_HOVER
        return None

    def recover(self):
        self.state, self.timer = BOSS_RECOVER, BOSS_RECOVER_TIME

    def damage(self):
        """Take one hit (only while stunned). Returns True if that destroyed it."""
        self.health -= 1
        self.recover()
        return self.health <= 0

    def draw_lane(self, surface, camera):
        """While aiming: a see-through red lane where the charge will go (brighter once locked)."""
        if self.state != BOSS_AIM:
            return
        locked = self.timer <= BOSS_LOCK_TIME
        start = camera.to_screen(self.pos)
        end = start + self.aim * self.lane
        side = pygame.Vector2(-self.aim.y, self.aim.x) * self.radius
        corners = [start + side, end + side, end - side, start - side]
        area = pygame.Rect(min(p.x for p in corners), min(p.y for p in corners), 0, 0)
        area.width, area.height = max(p.x for p in corners) - area.x + 1, max(p.y for p in corners) - area.y + 1
        lane = pygame.Surface(area.size, pygame.SRCALPHA)           # just big enough for the lane
        pygame.draw.polygon(lane, LIGHT_RED + ((110 if locked else 55),), [p - area.topleft for p in corners])
        surface.blit(lane, area)

    def draw(self, surface, camera, font):
        """A big drone: four large rotors, an orange body (red while aiming, flashing white while
        stunned, with stars circling), a motion trail while charging, and health pips."""
        for position, time_left in self.trail:
            ghost = pygame.Surface((2 * BOSS_RADIUS, 2 * BOSS_RADIUS), pygame.SRCALPHA)
            pygame.draw.circle(ghost, BOSS_ORANGE + (round(300 * time_left),), (BOSS_RADIUS, BOSS_RADIUS), 24)
            surface.blit(ghost, ghost.get_rect(center=camera.to_screen(position)))
        centre = pygame.Vector2(camera.to_screen(self.rect).center)
        if self.state == BOSS_AIM:                      # shaking with effort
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
        if self.state == BOSS_STUNNED:                  # dizzy stars
            turn = pygame.time.get_ticks() / 300
            for i in range(3):
                angle = turn + i * math.tau / 3
                star = centre + pygame.Vector2(math.cos(angle) * 34, math.sin(angle) * 12 - 42)
                pygame.draw.circle(surface, HAZARD_YELLOW, star, 5)
        for i in range(BOSS_HEALTH):                    # health pips above it
            pip = pygame.Rect(0, 0, 14, 6)
            pip.center = (centre.x + (i - (BOSS_HEALTH - 1) / 2) * 18, centre.y - 58)
            pygame.draw.rect(surface, BOSS_ORANGE if i < self.health else LIGHT_OFF, pip, border_radius=2)


class Battery:
    """A battery to collect. pos is its centre; rect is the pickup box.
    A big battery (only found in the depot) is green, larger and worth more."""

    def __init__(self, x, y, big=False):
        self.pos = pygame.Vector2(x, y)
        self.big = big
        self.points = BIG_BATTERY_POINTS if big else BATTERY_POINTS
        size = BIG_BATTERY_SIZE if big else BATTERY_SIZE
        self.rect = pygame.Rect(0, 0, size, size)
        self.rect.center = (round(x), round(y))

    def draw(self, surface, camera):
        """A battery cell with a lightning bolt, inside a softly pulsing ring so it's easy to spot."""
        scale = 1.5 if self.big else 1
        colour = DEPOT_GREEN if self.big else BATTERY_YELLOW
        centre = pygame.Vector2(camera.to_screen(self.rect).center)
        pulse = (math.sin(pygame.time.get_ticks() / 1000 * BATTERY_PULSE_SPEED) + 1) / 2   # 0..1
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
    """A cyan shield power-up. Only one is on the map at a time. pos is its centre."""

    def __init__(self, x, y):
        self.pos = pygame.Vector2(x, y)
        self.rect = pygame.Rect(0, 0, SHIELD_SIZE, SHIELD_SIZE)
        self.rect.center = (round(x), round(y))

    def draw(self, surface, camera):
        """A shield badge that bobs up and down inside a pulsing ring."""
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


# ---------------------------------------------------------------------------
# Game
# ---------------------------------------------------------------------------

class GameNode:
    """The ROS node game_node: owns the window, runs the main loop and switches between the phases.

    Phase 1  WELCOME --player data received + any command--> PLAYING (phase 2)
    Phase 2  PLAYING <--PAUSE--> PAUSED;  PLAYING --last life lost--> GAME_OVER (phase 3)
    Phase 3  GAME_OVER --START--> PLAYING (a fresh round)      GAME_OVER --QUIT--> exit

    Each phase has its own method (welcome_phase, game_phase, final_phase), called once per frame.
    ROS callbacks run in their own threads, so they only store what arrived; the main loop
    (one thread) does everything else.
    """

    def __init__(self):
        rospy.init_node("game_node")
        self.user = None                 # the last GameUserMsg received (phase 1)
        self.commands = queue.Queue()    # commands from /keyboard_control, not handled yet
        self.held = {}                   # direction command -> time (s) until it counts as released
        self.score_published = False     # phase 3 publishes the final score only once per round
        self.final_scores = {}           # username -> final score of their last round (for /user_score)
        self.lock = threading.Lock()     # /difficulty (a service thread) vs. the phase changes (main loop)
        self.difficulty = DEFAULT_DIFFICULTY
        self.state = STATE_WELCOME

        # Parameters: keep a value set beforehand (e.g. by the launch file), else create it.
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

        # SCALED: the game always draws at SCREEN_WIDTH x SCREEN_HEIGHT, and pygame stretches that
        # to fill the screen in fullscreen (F11), keeping the proportions.
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SCALED)
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

        self.title_font = pygame.font.Font(None, TITLE_FONT_SIZE)     # None = pygame's built-in font
        self.heading_font = pygame.font.Font(None, HEADING_FONT_SIZE)
        self.text_font = pygame.font.Font(None, TEXT_FONT_SIZE)
        self.overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))  # see-through black layer
        self.overlay.fill(BLACK)
        self.overlay.set_alpha(OVERLAY_ALPHA)
        self.hud_bar = pygame.Surface((SCREEN_WIDTH, HUD_HEIGHT))      # dark strip behind the HUD
        self.hud_bar.fill(BLACK)
        self.hud_bar.set_alpha(HUD_ALPHA)
        self.red_flash = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))  # shown for a moment after a hit
        self.red_flash.fill(DRONE_RED)

        self.sounds = Sounds()
        self.alert_timer = 0.0           # > 0 right after a "spotted!" beep
        self.floor = build_floor().convert()   # convert() makes copying it to the screen fast

        # The area the robot may move in: the whole map except the border walls.
        self.bounds = pygame.Rect(WALL_THICKNESS, WALL_THICKNESS,
                                  WORLD_WIDTH - 2 * WALL_THICKNESS,
                                  WORLD_HEIGHT - 2 * WALL_THICKNESS)
        self.obstacles = [Obstacle(*data) for data in OBSTACLES]
        self.conveyors = [Conveyor(*data) for data in CONVEYORS]
        self.presses = [Press(self.conveyors[belt], i) for i, belt in enumerate(PRESS_BELTS)]
        self.obstacles += [Obstacle(*housing, "housing") for press in self.presses for housing in press.housings]
        self.vents = [SteamVent(x, y, i) for i, (x, y) in enumerate(STEAM_VENTS)]
        self.clouds = []                 # (centre, radius) of each steam cloud right now
        self.world_time = 0.0            # seconds of play; belts, vents and presses run on it, so pausing stops them

        self.best_score = load_best_score()   # kept between rounds and saved to a file
        self.new_best = False            # did the last round beat the previous best?
        self.minimap = build_minimap(self.obstacles).convert()   # the static part, drawn once
        self.minimap.set_alpha(MINIMAP_ALPHA)
        self.show_minimap = True         # MAP switches it on and off (kept between rounds)
        self.reset()
        self.set_state(STATE_WELCOME)
        rospy.loginfo("Welcome phase started. Waiting for the player's data on %s.", USER_TOPIC)

    def reset(self):
        """Set up a fresh round: robot in the middle with full lives, new drones and batteries, score 0."""
        self.score = 0
        self.level = 1                   # set before the drones: new drones fly at the level's speed
        self.level_banner_timer = 0.0    # > 0 while "Level N" is shown after a level up
        self.hit_flash_timer = 0.0       # > 0 while the screen flashes red after a hit
        self.survival_timer = 0.0        # seconds survived since the last survival point
        self.time_survived = 0.0         # round statistics for the game over screen
        self.batteries_collected = 0
        self.drones_destroyed = 0
        self.popups = []                 # floating "+10" texts: [world position, seconds left, text, colour]
        self.particles = []              # sparks: [world position, velocity, seconds left, colour]
        self.shake_timer = 0.0           # > 0 while the camera shakes
        self.shield = None               # the shield pickup on the map, if there is one
        self.shield_spawn_timer = SHIELD_SPAWN_DELAY
        self.drone_respawns = []         # seconds until each destroyed drone is replaced
        self.streak = 0                  # drones destroyed during the current shield
        self.player = Player(WORLD_WIDTH / 2, WORLD_HEIGHT / 2)
        self.camera = Camera()
        self.camera.snap(self.player.pos)
        self.drones = [self.spawn_drone() for _ in range(DIFFICULTIES[self.difficulty]["drones"])]
        self.player.set_colour(self.player_colour)
        self.batteries = []
        for _ in range(BATTERY_COUNT):
            self.batteries.append(self.spawn_battery())
        self.big_batteries = []          # the depot's batteries
        # Seconds until each empty charging pad has a battery again (staggered at the start)
        self.pad_timers = {pad: i * BIG_BATTERY_INTERVAL / len(CHARGING_PADS) for i, pad in enumerate(CHARGING_PADS)}
        self.big_batteries_collected = 0
        self.boss = Boss()
        self.boss_respawn_timer = 0.0    # > 0 while the depot waits for a new boss
        self.bosses_destroyed = 0

    def spawn_battery(self):
        """A new battery at a free spot away from the robot, and not bunched up with the others."""
        for _ in range(20):
            spot = random_free_position(BATTERY_SIZE, self.obstacles, self.bounds,
                                        self.player.pos, SPAWN_SAFE_DISTANCE)
            if all(spot.distance_to(battery.pos) >= BATTERY_SPACING for battery in self.batteries):
                break
        return Battery(spot.x, spot.y)

    def spawn_drone(self):
        """A new drone at a random free spot, far enough from the robot not to notice it at once."""
        spot = random_free_position(2 * DRONE_RADIUS, self.obstacles, self.bounds,
                                    self.player.pos, SPAWN_SAFE_DISTANCE)
        return Drone(spot.x, spot.y, self.level, DIFFICULTIES[self.difficulty]["speed"])

    # ----- ROS callbacks (run in rospy's threads: only store what arrived) -----

    def user_callback(self, msg):
        """/user_information: the player's data from info_user_node."""
        rospy.loginfo("Player data received: name '%s', username '%s', age %d.", msg.name, msg.username, msg.age)
        self.user = msg
        rospy.set_param(PARAM_USER_NAME, msg.username)

    def handle_user_score(self, req):
        """/user_score: the last final score of req.username as a % of the best score (rounded),
        or UNKNOWN_USER_SCORE (-1) if that user hasn't finished a round yet."""
        score = self.final_scores.get(req.username)
        if score is None:
            rospy.logwarn("/user_score: no finished round for user '%s'.", req.username)
            return GetUserScoreResponse(score=UNKNOWN_USER_SCORE)
        percent = round(100 * score / self.best_score) if self.best_score > 0 else 0
        rospy.loginfo("/user_score: '%s' scored %d, %d%% of the best score %d.",
                      req.username, score, percent, self.best_score)
        return GetUserScoreResponse(score=percent)

    def handle_difficulty(self, req):
        """/difficulty: change the difficulty to easy, medium or hard; only allowed in phase1."""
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
        """Apply ~change_player_color if it holds a valid value (called every PARAM_CHECK_PERIOD s)."""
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
        """Switch the game state and keep ~screen_param on the matching phase."""
        self.state = state
        rospy.set_param(PARAM_SCREEN, PHASE_OF_STATE[state])

    def control_callback(self, msg):
        """/keyboard_control: one command from control_node, handled by the main loop."""
        self.commands.put(msg.data.strip().upper())

    # ----- Main loop -----

    def run(self):
        """Main loop: one pass through it is one frame, running the method of the current phase."""
        while self.running and not rospy.is_shutdown():
            # Wait so we run at FPS; dt is the seconds since the last frame (capped at MAX_DT,
            # because after a freeze, like dragging the window, one huge step would skip walls).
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
        """Window events. The game is controlled through /keyboard_control, so keys here do
        nothing except F11 (fullscreen); closing the window ends the node."""
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
            try:
                pygame.display.toggle_fullscreen()
            except pygame.error:                                # some systems can't: stay windowed
                pass

    def next_commands(self):
        """The commands that arrived since the last frame, oldest first."""
        commands = []
        while True:
            try:
                commands.append(self.commands.get_nowait())
            except queue.Empty:
                return commands

    def hold(self, command):
        """A direction command: the arrow key is (still) pressed. See KEY_FIRST_HOLD."""
        now = time.monotonic()
        if self.held.get(command, 0.0) > now:            # a repeat of a key that is held
            self.held[command] = now + KEY_REPEAT_HOLD
        else:                                            # a new press: replaces the other keys
            self.held = {command: now + KEY_FIRST_HOLD}

    def held_direction(self):
        """Where the held arrow keys point: length 1, or (0, 0) if none is held."""
        now = time.monotonic()
        direction = pygame.Vector2(0, 0)
        for command, until in self.held.items():
            if until > now:
                direction += DIRECTION_COMMANDS[command]
        if direction.length_squared() > 0:
            direction.normalize_ip()
        return direction

    def start_round(self):
        """Phase 2 starts: a fresh round."""
        with self.lock:                  # /difficulty can't change it while the round is set up
            self.reset()
            self.held = {}
            self.score_published = False
            self.set_state(STATE_PLAYING)
        rospy.loginfo("Game phase started (%s).", self.difficulty)

    # ----- The three phases -----

    def welcome_phase(self):
        """Phase 1: wait for the player's data, greet them, start the game on any command."""
        for command in self.next_commands():
            if command == "QUIT":
                self.running = False
            elif self.user is None:
                rospy.logwarn("Command %s ignored: no player data yet (run info_user_node).", command)
            else:
                self.start_round()
                if command in DIRECTION_COMMANDS:        # the first arrow also moves the robot
                    self.hold(command)
                return

    def game_phase(self, dt):
        """Phase 2: run the game with the commands from /keyboard_control until the last life is lost."""
        for command in self.next_commands():
            if command in DIRECTION_COMMANDS:
                if self.state == STATE_PLAYING:
                    self.hold(command)
            elif command == "PAUSE":
                self.set_state(STATE_PAUSED if self.state == STATE_PLAYING else STATE_PLAYING)
                self.held = {}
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
            self.set_state(STATE_GAME_OVER)          # end_round set it: update ~screen_param too
            rospy.loginfo("Final phase reached, calculating score.")

    def final_phase(self):
        """Phase 3: publish the final score once, then wait for START (play again) or QUIT."""
        if not self.score_published:
            if self.user is not None:
                self.final_scores[self.user.username] = self.score
            self.result_publisher.publish(Int64(data=self.score))
            self.score_published = True
            rospy.loginfo("Final score %d published on %s.", self.score, RESULT_TOPIC)
        for command in self.next_commands():
            if command == "START":
                self.start_round()
                return
            if command == "QUIT":
                self.running = False

    def update_world(self, dt):
        """Advance the round by dt seconds (phase 2, not paused): the game logic of the first assignment."""
        self.player.update(dt, self.held_direction(), self.bounds, self.obstacles)
        for belt in self.conveyors:                     # a belt carries the robot along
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
                self.sounds.play("alert")                   # a drone just spotted the robot
                self.alert_timer = ALERT_SOUND_GAP
        self.camera.update(self.player.pos, dt)    # after the player, so it follows the new position
        self.check_collisions()
        if self.state == STATE_PLAYING:
            self.world_time += dt
            self.update_presses()
        if self.state != STATE_PLAYING:              # that hit ended the round: freeze the score
            return
        self.collect_batteries()
        self.update_depot(dt)
        self.update_boss(dt)
        self.update_shield(dt)
        self.update_effects(dt)

        # Survival bonus: one point for every full second survived.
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
        """The charging pads that have no big battery on them right now."""
        return [pad for pad in CHARGING_PADS if all(battery.pos != pad for battery in self.big_batteries)]

    def update_depot(self, dt):
        """An empty charging pad charges up, and BIG_BATTERY_INTERVAL seconds after it was emptied a
        big battery appears on it. Touching one gives BIG_BATTERY_POINTS."""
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
        """Which steam clouds are there right now (drones can't see through them), and is the robot
        inside one? (Checked before the drones decide what to do.)"""
        self.clouds = [(vent.pos, radius) for vent in self.vents
                       if (radius := vent.cloud_radius(self.world_time)) > 0]
        self.player.hidden = any(vent.hides(self.player.pos, self.world_time) for vent in self.vents)
        for vent in self.vents:
            steaming = vent.cloud_radius(self.world_time) > 0
            if steaming and not vent.was_steaming and self.camera.can_see(vent.rect.inflate(200, 200)):
                self.sounds.play("steam")
            vent.was_steaming = steaming

    def update_presses(self):
        """A press that is shut crushes what's between its jaws: drones (points only if the drone
        was chasing the robot, so it was lured in), the boss (one health point), and the robot."""
        for press in self.presses:
            shut = press.is_shut(self.world_time)
            if shut and not press.was_shut and self.camera.can_see(press.zone.inflate(200, 200)):   # the slam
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
        """Run the boss; after it is destroyed, a new one arrives BOSS_RESPAWN_TIME seconds later
        (but not while the robot is right where it appears)."""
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
        """One hit on the boss (touching it while it's stunned, or a press); destroying it gives BOSS_POINTS."""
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
        """Place a new shield pickup after a while without one, and let the robot pick it up."""
        if self.player.shield_timer <= 0:
            self.streak = 0                              # the shield ran out: the streak is over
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
        """Move and age the sparks, count down the camera shake, and replace destroyed drones."""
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
        """A burst of sparks flying out from position in random directions."""
        for _ in range(count):
            velocity = random_direction() * random.uniform(0.3, 1) * speed
            self.particles.append([pygame.Vector2(position), velocity, PARTICLE_TIME * random.uniform(0.6, 1), colour])

    def destroy_drone(self, drone, crushed=False):
        """A drone is destroyed: an explosion and a new drone a while later.
        Caught by the shielded robot: points that grow with the streak (25, 50, 75...), and the
        shield lasts longer. Crushed by a press: 25 points if it was chasing the robot."""
        self.drones.remove(drone)
        self.drone_respawns.append(DRONE_RESPAWN_TIME)
        self.spawn_particles(drone.pos, DRONE_RED, 22, 300)
        self.spawn_particles(drone.pos, HAZARD_YELLOW, 10, 200)
        self.sounds.play("smash")
        if crushed:
            if drone.state == DRONE_CHASE:               # lured into the press: well done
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
        """Every POINTS_PER_LEVEL points is a new level: all drones get faster and one more joins.

        A while loop, because one battery can push the score past a level boundary by several
        points, and in theory past more than one boundary.
        """
        while self.level < 1 + self.score // POINTS_PER_LEVEL:
            self.level += 1
            for drone in self.drones:
                drone.set_level(self.level)
            if len(self.drones) + len(self.drone_respawns) < DRONE_MAX_COUNT:
                self.drones.append(self.spawn_drone())
            self.level_banner_timer = LEVEL_BANNER_TIME
            self.sounds.play("level")

    def collect_batteries(self):
        """Touching a battery: +10 points, a floating "+10", and a new battery somewhere else."""
        for battery in self.batteries[:]:                # a copy, because the list changes inside
            if self.player.rect.colliderect(battery.rect):
                self.batteries.remove(battery)
                self.score += BATTERY_POINTS
                self.batteries_collected += 1
                self.popups.append([battery.pos.copy(), POPUP_TIME, f"+{BATTERY_POINTS}", BATTERY_YELLOW])
                self.spawn_particles(battery.pos, BATTERY_YELLOW, 12, 160)
                self.sounds.play("battery")
                self.batteries.append(self.spawn_battery())

    def check_collisions(self):
        """A drone touching the robot costs a life (unless invincible); no lives left ends the game.
        With the shield on, a drone that touches the robot is destroyed instead."""
        for drone in self.drones[:]:                   # a copy: destroy_drone() changes the list
            if not drone.touches(self.player.rect):
                continue
            if self.player.shield_timer > 0:
                self.destroy_drone(drone)
            elif self.player.hit():
                drone.back_off(self.player.pos)
                self.robot_hurt()
                return                                  # at most one hit per frame

        boss = self.boss
        if boss is not None and boss.touches(self.player.rect):
            if boss.state == BOSS_STUNNED:               # it crashed: now you can hit it
                self.damage_boss()
            elif boss.state != BOSS_RECOVER and self.player.hit():
                boss.recover()                           # it pauses, so you can get away
                self.robot_hurt()

    def robot_hurt(self):
        """The robot just lost a life: flash, shake, sparks, sound, and game over at 0 lives."""
        self.hit_flash_timer = HIT_FLASH_TIME
        self.shake_timer = SHAKE_TIME
        self.spawn_particles(self.player.pos, self.player.trim, 14)
        self.sounds.play("hit")
        if self.player.lives == 0:
            self.end_round()

    def end_round(self):
        """The last life is gone: remember (and save) the best score and show the game over screen."""
        self.new_best = self.best_score > 0 and self.score > self.best_score
        if self.score > self.best_score:
            self.best_score = self.score
            save_best_score(self.best_score)
        self.state = STATE_GAME_OVER
        self.sounds.play("game over")

    def draw(self):
        """Draw the whole frame, then show it on the screen."""
        shake = pygame.Vector2(0, 0)
        if self.shake_timer > 0 and self.state == STATE_PLAYING:   # shake the map, not the HUD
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
        # ~screen_param, so the phase can be seen on screen too
        self.draw_text(f"{PHASE_OF_STATE[self.state]}  -  {self.difficulty}", self.text_font, TEXT_GREY,
                       (16, SCREEN_HEIGHT - 22), anchor="midleft")
        pygame.display.flip()

    def draw_hit_flash(self):
        """Right after a hit, the whole screen flashes red and fades back."""
        if self.hit_flash_timer > 0:
            self.red_flash.set_alpha(round(HIT_FLASH_ALPHA * self.hit_flash_timer / HIT_FLASH_TIME))
            self.screen.blit(self.red_flash, (0, 0))

    def draw_minimap(self):
        """The whole map, small, in the bottom-right corner: obstacles, batteries, the robot, a
        white frame showing the part of the map on screen, and the drones near it (radar range)."""
        if not self.show_minimap:
            return
        area = self.minimap.get_rect(bottomright=(SCREEN_WIDTH - MINIMAP_MARGIN, SCREEN_HEIGHT - MINIMAP_MARGIN))
        self.screen.blit(self.minimap, area)

        def to_minimap(position):
            return (area.x + position[0] * MINIMAP_SCALE, area.y + position[1] * MINIMAP_SCALE)

        view = self.camera.view
        frame = pygame.Rect(to_minimap(view.topleft), (view.width * MINIMAP_SCALE, view.height * MINIMAP_SCALE))
        pygame.draw.rect(self.screen, WHITE, frame, 1)
        radar = view.inflate(2 * RADAR_RANGE, 2 * RADAR_RANGE)    # drones further away stay hidden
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
        """The game is frozen behind a dimmed overlay until PAUSE arrives again."""
        middle = SCREEN_WIDTH // 2
        self.screen.blit(self.overlay, (0, 0))
        self.draw_text("PAUSED", self.title_font, WHITE, (middle, 250))
        self.draw_text("P (in the control_node terminal): resume", self.text_font, TEXT_GREY, (middle, 440))
        self.draw_text(f"N: sound {'off' if self.sounds.muted else 'on'}    F11 (in this window): fullscreen",
                       self.text_font, TEXT_GREY, (middle, 485))

    def draw_world(self):
        """Map layer: copy the part of the floor the camera sees, then draw things on top of it."""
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
            if self.camera.can_see(obstacle.rect):      # skip the ones off screen
                obstacle.draw(self.screen, self.camera)
        for battery in self.batteries + self.big_batteries:
            if self.camera.can_see(battery.rect.inflate(40, 40)):  # room for the pulsing ring
                battery.draw(self.screen, self.camera)
        if self.shield is not None and self.camera.can_see(self.shield.rect.inflate(30, 30)):
            self.shield.draw(self.screen, self.camera)
        if self.state != STATE_GAME_OVER:               # the robot is gone once the round is lost
            self.player.draw(self.screen, self.camera)
        for press in self.presses:                      # the jaws close over the robot
            if self.camera.can_see(press.zone.inflate(140, 140)):
                press.draw(self.screen, self.camera, self.world_time)
        for vent in self.vents:                         # steam covers the robot (drones fly above it)
            if self.camera.can_see(vent.rect.inflate(2 * STEAM_RADIUS + 140, 2 * STEAM_RADIUS + 140)):
                vent.draw_cloud(self.screen, self.camera, self.world_time)
        if self.player.hidden and self.state == STATE_PLAYING:
            label = self.text_font.render("hidden", True, STEAM_WHITE)
            self.screen.blit(label, label.get_rect(center=self.camera.to_screen(self.player.pos) - (0, 44)))
        for drone in self.drones + ([self.boss] if self.boss else []):   # drones fly, so they go on top
            if self.camera.can_see(drone.rect.inflate(40, 100)):  # room for rotors and the "!"
                drone.draw(self.screen, self.camera, self.text_font)
        for position, _, time_left, colour in self.particles:
            pygame.draw.circle(self.screen, colour, self.camera.to_screen(position), 1 + 3 * time_left / PARTICLE_TIME)
        for position, time_left, text, colour in self.popups:   # "+10" floats up and fades out
            image = self.text_font.render(text, True, colour)
            fade = min(1.0, time_left / POPUP_TIME)       # long popups stay still, then fade like the rest
            image.set_alpha(round(255 * fade))
            rise = POPUP_RISE * (1 - fade)
            self.screen.blit(image, image.get_rect(center=self.camera.to_screen(position) - (0, 30 + rise)))

    def draw_charging_pads(self):
        """Round charging pads in the loading bay. A pad with a battery glows; an empty pad shows a
        ring filling up until the next battery is ready."""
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
        """The bar at the top: score on the left, level in the middle, lives on the right."""
        middle_y = HUD_HEIGHT // 2
        self.screen.blit(self.hud_bar, (0, 0))
        self.draw_text(f"Score {self.score}", self.text_font, WHITE, (16, middle_y), anchor="midleft")
        self.draw_dash_meter(middle_y)
        self.draw_text(f"Level {self.level}", self.text_font, TEXT_GREY, (SCREEN_WIDTH // 2, middle_y))
        if self.player.shield_timer > 0:
            streak = f"   x{self.streak}" if self.streak > 1 else ""
            self.draw_text(f"Shield {math.ceil(self.player.shield_timer)}{streak}", self.text_font, SHIELD_CYAN,
                           (SHIELD_HUD_X, middle_y), anchor="midleft")

        # One slot per life; lost lives stay as empty outlines.
        first_slot_x = SCREEN_WIDTH - 16 - PLAYER_LIVES * 28 + 8
        self.draw_text("Lives", self.text_font, WHITE, (first_slot_x - 10, middle_y), anchor="midright")
        for i in range(PLAYER_LIVES):
            slot = pygame.Rect(first_slot_x + i * 28, middle_y - 10, 20, 20)
            if i < self.player.lives:
                pygame.draw.rect(self.screen, self.player.colour, slot, border_radius=4)
            pygame.draw.rect(self.screen, self.player.trim, slot, width=2, border_radius=4)

    def draw_dash_meter(self, middle_y):
        """A small bar in the HUD that fills up while the dash recharges; bright when it's ready."""
        label = self.draw_text("Dash", self.text_font, TEXT_GREY, (DASH_METER_X, middle_y), anchor="midleft")
        bar = pygame.Rect(label.right + 8, middle_y - 6, DASH_METER_WIDTH, 12)
        ready = 1 - self.player.dash_cooldown / DASH_COOLDOWN
        pygame.draw.rect(self.screen, self.player.colour, (bar.x, bar.y, round(bar.width * ready), bar.height), border_radius=3)
        pygame.draw.rect(self.screen, self.player.trim if ready >= 1 else TEXT_GREY, bar, width=2, border_radius=3)

    def draw_level_banner(self):
        """After a level up, "Level N" shows below the HUD for a moment and fades out."""
        if self.level_banner_timer <= 0:
            return
        image = self.heading_font.render(f"Level {self.level}", True, BATTERY_YELLOW)
        image.set_alpha(round(255 * min(1.0, 2 * self.level_banner_timer / LEVEL_BANNER_TIME)))
        self.screen.blit(image, image.get_rect(center=(SCREEN_WIDTH // 2, HUD_HEIGHT + 60)))

    def draw_battery_arrow(self):
        """If no battery is on screen, a yellow arrow at the screen edge points to the nearest one.
        A cyan arrow does the same for the shield pickup."""
        if not any(self.camera.can_see(battery.rect) for battery in self.batteries):
            nearest = min(self.batteries, key=lambda battery: battery.pos.distance_to(self.player.pos))
            self.draw_edge_arrow(nearest.pos, BATTERY_YELLOW, BATTERY_DARK)
        if self.shield is not None and not self.camera.can_see(self.shield.rect):
            self.draw_edge_arrow(self.shield.pos, SHIELD_CYAN, SHIELD_DARK)

    def draw_edge_arrow(self, target, colour, outline):
        """An arrow at the edge of the play area pointing from the robot towards target."""
        direction = target - self.player.pos
        if direction.length_squared() == 0:
            return
        direction.normalize_ip()

        # Walk from the middle of the play area in that direction until we reach its edge.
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
        """Draw text at a screen position (not shifted by the camera).

        anchor says which point of the text sits at position, e.g. "center" or "topleft".
        """
        image = font.render(text, True, colour)
        rect = image.get_rect(**{anchor: position})
        self.screen.blit(image, rect)
        return rect

    def draw_welcome(self):
        """Phase 1: title, the player's greeting (once their data arrived) and how to start."""
        middle = SCREEN_WIDTH // 2
        self.screen.blit(self.overlay, (0, 0))
        self.player.draw(self.screen, self.camera)      # keep the robot bright in the middle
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
        self.draw_text("In the control_node terminal: arrows move    Space: dash    P: pause    M: map    N: sound",
                       self.text_font, TEXT_GREY, (middle, 575))
        if self.user is not None and pygame.time.get_ticks() // PROMPT_BLINK_PERIOD % 2 == 0:
            self.draw_text("Press any key in control_node to start", self.heading_font, WHITE, (middle, 650))

    def draw_game_over(self):
        """Phase 3: final score, best score, the player, round statistics, and how to go on."""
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


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main():
    pygame.mixer.pre_init(SAMPLE_RATE, -16, 1, 512)   # small buffer: sounds play without delay
    pygame.init()
    try:
        GameNode().run()
    except rospy.ROSInterruptException:
        pass
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
