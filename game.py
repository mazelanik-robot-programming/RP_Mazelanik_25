"""Robo Rescue: Battery Run

A robot-themed arcade survival game made with pygame. You steer a small purple
maintenance robot around a large factory floor, collect batteries and dodge
security drones. Machines and crates block the way, and the camera follows the
robot across a map bigger than the screen.

Run it with:  python game.py

Work in progress, built step by step (see docs/WORK_PLAN.md): so far the window,
the game loop, the purple robot you drive with the arrow keys or WASD, and the big
factory floor with machines, crates, conveyors and pillars in the way, a camera
that follows the robot, and the welcome / playing / game over screens.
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
MAX_DT = 0.05                    # longest time step allowed (s), so one slow frame can't make things jump through walls
TITLE = "Robo Rescue: Battery Run"

# Game states
STATE_WELCOME = "welcome"
STATE_PLAYING = "playing"
STATE_GAME_OVER = "game over"

# Text and screens
TITLE_FONT_SIZE = 110
HEADING_FONT_SIZE = 64
TEXT_FONT_SIZE = 34
OVERLAY_ALPHA = 170              # how strongly the map is dimmed behind the welcome / game over text (0-255)
PROMPT_BLINK_PERIOD = 500        # milliseconds the "press any key" prompt stays on or off

# World (the map is bigger than the screen)
WORLD_WIDTH, WORLD_HEIGHT = 2400, 1800
WALL_THICKNESS = 40
TILE_SIZE = 80
STRIPE_WIDTH = 20                # width of one hazard stripe on the border walls
MARKING_WIDTH = 6                # width of the painted lines on the floor

# Colours (R, G, B)
PURPLE = (128, 0, 200)           # the player robot
PURPLE_LIGHT = (190, 120, 245)   # robot trim: outline and antenna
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
BATTERY_YELLOW = (255, 220, 0)
WHITE = (255, 255, 255)
TEXT_GREY = (190, 195, 210)
BLACK = (0, 0, 0)

# Player
PLAYER_SIZE = 40
PLAYER_SPEED = 260               # pixels per second
PLAYER_TURN_SPEED = 14           # radians per second the robot turns to face its direction
PLAYER_LIVES = 3
INVINCIBLE_TIME = 1.5            # seconds of invincibility after a hit

# Camera
CAMERA_SMOOTHING = 8             # higher = follows the robot more tightly

# Obstacles
CRATE_SIZE = 80                  # one crate; a "crate stack" is several in a row
BLINK_PERIOD = 600               # milliseconds between machine lights switching
CONVEYOR_SPEED = 40              # pixels per second the conveyor stripes move
CONVEYOR_STRIPE_WIDTH = 14
CONVEYOR_STRIPE_GAP = 26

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

    # Border walls
    for wall in (
        pygame.Rect(0, 0, WORLD_WIDTH, WALL_THICKNESS),                              # top
        pygame.Rect(0, WORLD_HEIGHT - WALL_THICKNESS, WORLD_WIDTH, WALL_THICKNESS),  # bottom
        pygame.Rect(0, 0, WALL_THICKNESS, WORLD_HEIGHT),                             # left
        pygame.Rect(WORLD_WIDTH - WALL_THICKNESS, 0, WALL_THICKNESS, WORLD_HEIGHT),  # right
    ):
        draw_hazard_stripes(floor, wall)

    return floor


# The obstacles, placed by hand: (x, y, width, height, kind) in map coordinates.
# The layout keeps at least 120 px between any two obstacles and between an obstacle and a
# wall (the robot is 40 px wide), and nothing within 300 px of the map centre, where the
# robot starts. A fixed layout is always fair: no spot is ever sealed off.
OBSTACLES = [
    # top-left
    (240, 220, 240, 160, "machine"), (420, 520, 360, 60, "conveyor"), (620, 240, 60, 60, "pillar"),
    # top-middle
    (1000, 200, 80, 160, "crate"), (1240, 200, 200, 200, "machine"), (1100, 500, 60, 60, "pillar"),
    # top-right
    (1620, 180, 160, 160, "machine"), (1900, 340, 80, 240, "crate"), (2100, 200, 60, 360, "conveyor"),
    # middle-left
    (220, 720, 200, 240, "machine"), (560, 900, 160, 80, "crate"), (560, 700, 60, 60, "pillar"),
    # middle (around the start area)
    (840, 700, 60, 60, "pillar"), (1500, 1100, 60, 60, "pillar"),
    # middle-right
    (1900, 760, 240, 200, "machine"), (1700, 1060, 80, 240, "crate"), (2160, 1100, 80, 160, "crate"),
    # bottom-left
    (240, 1400, 360, 60, "conveyor"), (240, 1190, 80, 80, "crate"), (760, 1260, 200, 200, "machine"),
    # bottom-middle
    (1100, 1500, 360, 60, "conveyor"), (1240, 1220, 80, 160, "crate"),
    # bottom-right
    (1880, 1380, 240, 200, "machine"), (1620, 1480, 60, 60, "pillar"),
]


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
    """A solid factory object (machine, crate stack, conveyor or pillar) that blocks the robot."""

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
        elif self.kind == "conveyor":
            self.draw_conveyor(surface, rect)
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

    def draw_conveyor(self, surface, rect):
        """A dark belt with light stripes that slide along it, and grey rails."""
        pygame.draw.rect(surface, CONVEYOR_DARK, rect)
        period = CONVEYOR_STRIPE_WIDTH + CONVEYOR_STRIPE_GAP
        shift = pygame.time.get_ticks() * CONVEYOR_SPEED // 1000 % period
        surface.set_clip(rect)
        if rect.width >= rect.height:                    # horizontal belt: stripes slant across it
            for left in range(rect.left - rect.height - period, rect.right, period):
                x = left + shift
                pygame.draw.polygon(surface, CONVEYOR_STRIPE, [
                    (x, rect.bottom), (x + CONVEYOR_STRIPE_WIDTH, rect.bottom),
                    (x + CONVEYOR_STRIPE_WIDTH + rect.height, rect.top), (x + rect.height, rect.top)])
        else:                                            # vertical belt
            for top in range(rect.top - rect.width - period, rect.bottom, period):
                y = top + shift
                pygame.draw.polygon(surface, CONVEYOR_STRIPE, [
                    (rect.left, y), (rect.left, y + CONVEYOR_STRIPE_WIDTH),
                    (rect.right, y + CONVEYOR_STRIPE_WIDTH + rect.width), (rect.right, y + rect.width)])
        surface.set_clip(None)
        pygame.draw.rect(surface, MACHINE_GREY, rect, width=4)

    def draw_pillar(self, surface, rect):
        """A concrete pillar with a hazard-striped edge."""
        draw_hazard_stripes(surface, rect)
        pygame.draw.rect(surface, PILLAR_GREY, rect.inflate(-16, -16))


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

    def update(self, dt, keys, bounds, obstacles):
        """Move with the arrow keys / WASD, stay inside bounds and out of obstacles, face the movement."""
        direction = pygame.Vector2(0, 0)
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            direction.x -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            direction.x += 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            direction.y -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            direction.y += 1

        step = pygame.Vector2(0, 0)
        if direction.length_squared() > 0:
            # Normalising makes a diagonal exactly as fast as a straight line.
            direction.normalize_ip()
            step = direction * PLAYER_SPEED * dt
            self.turn_towards(math.atan2(direction.y, direction.x), dt)
        self.move(step, bounds, obstacles)

    def move(self, step, bounds, obstacles):
        """Move by step, one axis at a time, and stop at the edge of anything solid.

        Handling x and y separately is what makes the robot slide along a wall when you
        push diagonally into it: the blocked axis stops, the free axis keeps going.
        """
        half = PLAYER_SIZE / 2

        self.pos.x = clamp(self.pos.x + step.x, bounds.left + half, bounds.right - half)
        self.rect.centerx = round(self.pos.x)
        for obstacle in obstacles:
            if self.rect.colliderect(obstacle.rect):
                if step.x > 0:                       # moving right: stop at its left side
                    self.rect.right = obstacle.rect.left
                elif step.x < 0:                     # moving left: stop at its right side
                    self.rect.left = obstacle.rect.right
                self.pos.x = self.rect.centerx

        self.pos.y = clamp(self.pos.y + step.y, bounds.top + half, bounds.bottom - half)
        self.rect.centery = round(self.pos.y)
        for obstacle in obstacles:
            if self.rect.colliderect(obstacle.rect):
                if step.y > 0:                       # moving down: stop at its top
                    self.rect.bottom = obstacle.rect.top
                elif step.y < 0:                     # moving up: stop at its bottom
                    self.rect.top = obstacle.rect.bottom
                self.pos.y = self.rect.centery

    def turn_towards(self, target_angle, dt):
        """Rotate facing towards target_angle by the shortest way, at a limited speed."""
        difference = (target_angle - self.facing + math.pi) % math.tau - math.pi
        max_step = PLAYER_TURN_SPEED * dt
        self.facing = (self.facing + clamp(difference, -max_step, max_step)) % math.tau

    def draw(self, surface, camera):
        """Draw the robot: antenna, rounded purple body, then eyes looking ahead."""
        body = camera.to_screen(self.rect)
        centre = pygame.Vector2(body.center)
        forward = pygame.Vector2(math.cos(self.facing), math.sin(self.facing))
        side = pygame.Vector2(-forward.y, forward.x)

        # Antenna first, so the body covers its start and it seems to grow out of the edge.
        tip = centre + forward * (PLAYER_SIZE / 2 + 10)
        pygame.draw.line(surface, PURPLE_LIGHT, centre, tip, 3)
        pygame.draw.circle(surface, PURPLE_LIGHT, tip, 4)

        pygame.draw.rect(surface, PURPLE, body, border_radius=8)
        pygame.draw.rect(surface, PURPLE_LIGHT, body, width=2, border_radius=8)

        for eye_side in (-1, 1):
            eye = centre + forward * 4 + side * (9 * eye_side)
            pygame.draw.circle(surface, WHITE, eye, 6)
            pygame.draw.circle(surface, BLACK, eye + forward * 2.5, 3)


# ---------------------------------------------------------------------------
# Game
# ---------------------------------------------------------------------------

class Game:
    """Owns the window, runs the main loop and switches between the game states.

    WELCOME --any key--> PLAYING --Esc (placeholder until lives exist)--> GAME_OVER
    GAME_OVER --R / Enter--> PLAYING (a fresh round)      GAME_OVER --Esc / Q--> exit
    """

    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

        self.title_font = pygame.font.Font(None, TITLE_FONT_SIZE)     # None = pygame's built-in font
        self.heading_font = pygame.font.Font(None, HEADING_FONT_SIZE)
        self.text_font = pygame.font.Font(None, TEXT_FONT_SIZE)
        self.overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))  # see-through black layer
        self.overlay.fill(BLACK)
        self.overlay.set_alpha(OVERLAY_ALPHA)

        self.floor = build_floor().convert()   # convert() makes copying it to the screen fast

        # The area the robot may move in: the whole map except the border walls.
        self.bounds = pygame.Rect(WALL_THICKNESS, WALL_THICKNESS,
                                  WORLD_WIDTH - 2 * WALL_THICKNESS,
                                  WORLD_HEIGHT - 2 * WALL_THICKNESS)
        self.obstacles = [Obstacle(*data) for data in OBSTACLES]

        self.reset()
        self.state = STATE_WELCOME

    def reset(self):
        """Set up a fresh round: robot back in the middle of the map, camera on it."""
        self.player = Player(WORLD_WIDTH / 2, WORLD_HEIGHT / 2)
        self.camera = Camera()
        self.camera.snap(self.player.pos)

    def run(self):
        """Main loop: one pass through it is one frame."""
        while self.running:
            # Wait so we run at FPS; dt is the seconds since the last frame (capped at MAX_DT,
            # because after a freeze, like dragging the window, one huge step would skip walls).
            dt = min(self.clock.tick(FPS) / 1000, MAX_DT)

            for event in pygame.event.get():
                self.handle_event(event)

            self.update(dt)
            self.draw()

    def handle_event(self, event):
        """React to a single event. What a key press means depends on the current state."""
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type == pygame.KEYDOWN:
            if self.state == STATE_WELCOME:
                self.state = STATE_PLAYING                      # any key starts the game
            elif self.state == STATE_PLAYING:
                if event.key == pygame.K_ESCAPE:
                    self.state = STATE_GAME_OVER                # placeholder: lives will end the game in step 6
            elif self.state == STATE_GAME_OVER:
                if event.key in (pygame.K_r, pygame.K_RETURN, pygame.K_KP_ENTER):
                    self.reset()
                    self.state = STATE_PLAYING
                elif event.key in (pygame.K_ESCAPE, pygame.K_q):
                    self.running = False

    def update(self, dt):
        """Advance the game by dt seconds. Only the PLAYING state moves anything."""
        if self.state != STATE_PLAYING:
            return
        self.player.update(dt, pygame.key.get_pressed(), self.bounds, self.obstacles)
        self.camera.update(self.player.pos, dt)    # after the player, so it follows the new position

    def draw(self):
        """Draw the whole frame, then show it on the screen."""
        self.draw_world()
        if self.state == STATE_WELCOME:
            self.draw_welcome()
        elif self.state == STATE_GAME_OVER:
            self.draw_game_over()
        pygame.display.flip()

    def draw_world(self):
        """Map layer: copy the part of the floor the camera sees, then draw things on top of it."""
        self.screen.blit(self.floor, (0, 0), self.camera.view)
        for obstacle in self.obstacles:
            if self.camera.can_see(obstacle.rect):      # skip the ones off screen
                obstacle.draw(self.screen, self.camera)
        self.player.draw(self.screen, self.camera)

    def draw_text(self, text, font, colour, centre):
        """Draw text centred on a screen position (not shifted by the camera)."""
        image = font.render(text, True, colour)
        rect = image.get_rect(center=centre)
        self.screen.blit(image, rect)
        return rect

    def draw_welcome(self):
        """Title, short instructions and a blinking prompt over the dimmed map."""
        middle = SCREEN_WIDTH // 2
        self.screen.blit(self.overlay, (0, 0))
        self.player.draw(self.screen, self.camera)      # keep the robot bright in the middle
        self.draw_text("ROBO RESCUE", self.title_font, PURPLE_LIGHT, (middle, 110))
        self.draw_text("Battery Run", self.heading_font, BATTERY_YELLOW, (middle, 180))
        self.draw_text("Collect batteries and dodge the security drones.", self.text_font, WHITE, (middle, 400))
        self.draw_text("Arrow keys or WASD to move", self.text_font, TEXT_GREY, (middle, 445))
        if pygame.time.get_ticks() // PROMPT_BLINK_PERIOD % 2 == 0:
            self.draw_text("Press any key to start", self.heading_font, WHITE, (middle, 530))

    def draw_game_over(self):
        """Placeholder game over screen; step 8 adds the score and level."""
        middle = SCREEN_WIDTH // 2
        self.screen.blit(self.overlay, (0, 0))
        self.draw_text("GAME OVER", self.title_font, DRONE_RED, (middle, 200))
        self.draw_text("R or Enter: play again", self.text_font, WHITE, (middle, 340))
        self.draw_text("Esc or Q: exit", self.text_font, WHITE, (middle, 385))


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main():
    pygame.init()
    Game().run()
    pygame.quit()


if __name__ == "__main__":
    main()
