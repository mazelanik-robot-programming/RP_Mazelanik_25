"""Robo Rescue: Battery Run

A robot-themed arcade survival game made with pygame. You steer a small purple
maintenance robot around a large factory floor, collect batteries and dodge
security drones. Machines and crates block the way, and the camera follows the
robot across a map bigger than the screen.

Run it with:  python game.py

Work in progress, built step by step (see docs/WORK_PLAN.md): so far the window,
the game loop and the purple robot you drive with the arrow keys or WASD.
"""

import math

import pygame


# ---------------------------------------------------------------------------
# Constants
# All tunable numbers live here, so the classes below contain no "magic numbers".
# ---------------------------------------------------------------------------

# Screen
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600
FPS = 60
TITLE = "Robo Rescue: Battery Run"

# World (the map is bigger than the screen)
WORLD_WIDTH, WORLD_HEIGHT = 2400, 1800
WALL_THICKNESS = 40
TILE_SIZE = 80

# Colours (R, G, B)
PURPLE = (128, 0, 200)           # the player robot
PURPLE_LIGHT = (190, 120, 245)   # robot trim: outline and antenna
FLOOR = (30, 32, 40)
GRID = (42, 45, 56)
WALL = (70, 74, 88)
HAZARD_YELLOW = (240, 200, 20)
MACHINE_GREY = (120, 125, 135)
CRATE_BROWN = (150, 105, 60)
CONVEYOR_DARK = (50, 52, 60)
PILLAR_GREY = (160, 160, 150)
DRONE_RED = (220, 40, 40)
BATTERY_YELLOW = (255, 220, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Player
PLAYER_SIZE = 40
PLAYER_SPEED = 260               # pixels per second
PLAYER_TURN_SPEED = 14           # radians per second the robot turns to face its direction
PLAYER_LIVES = 3
INVINCIBLE_TIME = 1.5            # seconds of invincibility after a hit

# Camera
CAMERA_SMOOTHING = 8             # higher = follows the robot more tightly

# Drones
DRONE_RADIUS = 16
DRONE_SPEED = 150                # pixels per second
DRONE_START_COUNT = 6
CHASE_RANGE = 350                # a chasing drone notices the robot this close

# Spawning
SPAWN_SAFE_DISTANCE = 400        # drones/batteries never appear this close to the robot
SPAWN_MARGIN = 20                # gap kept from obstacles when spawning

# Score
BATTERY_COUNT = 5
BATTERY_POINTS = 10
SURVIVAL_POINTS_PER_SECOND = 1

# Levels
POINTS_PER_LEVEL = 50
LEVEL_SPEED_FACTOR = 1.10        # drones get 10% faster each level
CHASE_FROM_LEVEL = 4


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def clamp(value, low, high):
    """Keep value between low and high."""
    return max(low, min(high, value))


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

    def update(self, dt, keys, bounds):
        """Move with the arrow keys / WASD, stay inside bounds, turn to face the movement."""
        direction = pygame.Vector2(0, 0)
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            direction.x -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            direction.x += 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            direction.y -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            direction.y += 1

        if direction.length_squared() > 0:
            # Normalising makes a diagonal exactly as fast as a straight line.
            direction.normalize_ip()
            self.pos += direction * PLAYER_SPEED * dt
            self.turn_towards(math.atan2(direction.y, direction.x), dt)

        half = PLAYER_SIZE / 2
        self.pos.x = clamp(self.pos.x, bounds.left + half, bounds.right - half)
        self.pos.y = clamp(self.pos.y, bounds.top + half, bounds.bottom - half)
        self.rect.center = (round(self.pos.x), round(self.pos.y))

    def turn_towards(self, target_angle, dt):
        """Rotate facing towards target_angle by the shortest way, at a limited speed."""
        difference = (target_angle - self.facing + math.pi) % math.tau - math.pi
        max_step = PLAYER_TURN_SPEED * dt
        self.facing = (self.facing + clamp(difference, -max_step, max_step)) % math.tau

    def draw(self, surface):
        """Draw the robot: antenna, rounded purple body, then eyes looking ahead."""
        centre = pygame.Vector2(self.rect.center)
        forward = pygame.Vector2(math.cos(self.facing), math.sin(self.facing))
        side = pygame.Vector2(-forward.y, forward.x)

        # Antenna first, so the body covers its start and it seems to grow out of the edge.
        tip = centre + forward * (PLAYER_SIZE / 2 + 10)
        pygame.draw.line(surface, PURPLE_LIGHT, centre, tip, 3)
        pygame.draw.circle(surface, PURPLE_LIGHT, tip, 4)

        pygame.draw.rect(surface, PURPLE, self.rect, border_radius=8)
        pygame.draw.rect(surface, PURPLE_LIGHT, self.rect, width=2, border_radius=8)

        for eye_side in (-1, 1):
            eye = centre + forward * 4 + side * (9 * eye_side)
            pygame.draw.circle(surface, WHITE, eye, 6)
            pygame.draw.circle(surface, BLACK, eye + forward * 2.5, 3)


# ---------------------------------------------------------------------------
# Game
# ---------------------------------------------------------------------------

class Game:
    """Owns the window and runs the main loop."""

    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

        # The area the robot may move in. For now it is the window; the map comes in step 3.
        self.bounds = pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        self.player = Player(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2)

    def run(self):
        """Main loop: one pass through it is one frame."""
        while self.running:
            # Wait so we run at FPS; dt is the seconds since the last frame.
            dt = self.clock.tick(FPS) / 1000

            for event in pygame.event.get():
                self.handle_event(event)

            self.update(dt)
            self.draw()

    def handle_event(self, event):
        """React to a single event (closing the window, key presses, ...)."""
        if event.type == pygame.QUIT:
            self.running = False

    def update(self, dt):
        """Advance the game by dt seconds.

        Later this will also move the drones and the camera and check collisions.
        """
        self.player.update(dt, pygame.key.get_pressed(), self.bounds)

    def draw(self):
        """Draw the whole frame, then show it on the screen."""
        self.screen.fill(FLOOR)
        self.player.draw(self.screen)
        pygame.display.flip()


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main():
    pygame.init()
    Game().run()
    pygame.quit()


if __name__ == "__main__":
    main()
