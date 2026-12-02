
import pygame
import random

WIDTH = 500
HEIGHT = 700

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (80, 80, 80)
GREEN = (30, 130, 50)
RED = (220, 30, 30)
YELLOW = (255, 220, 0)
ORANGE = (255, 140, 0)
GOLD = (255, 190, 0)

CAR_COLORS = {
    "blue": (30, 80, 220),
    "red": (220, 40, 40),
    "green": (20, 180, 90),
    "yellow": (240, 200, 20)
}

LANES = [135, 250, 365]


class RacerGame:

    def __init__(self, username, settings):

        self.username = username
        self.settings = settings

        # Player car
        self.player_width = 50
        self.player_height = 90
        self.player_x = WIDTH // 2 - 25
        self.player_y = HEIGHT - 120
        self.player_speed = 6

        # Score and distance
        self.coins = 0
        self.distance = 0
        self.finish_distance = 3000
        self.score = 0

        self.game_over = False
        self.won = False

        # Difficulty
        difficulty = settings.get("difficulty", "normal")

        self.difficulty_multiplier = {
            "easy": 0.8,
            "normal": 1.0,
            "hard": 1.3
        }.get(difficulty, 1.0)

        self.enemy_speed = 5 * self.difficulty_multiplier

        # Weighted coin settings from Practice 11
        self.coin_active = False
        self.coin_x = 0
        self.coin_y = -30
        self.coin_weight = 1
        self.coin_color = YELLOW
        self.coin_radius = 15

        self.last_coin_time = pygame.time.get_ticks()

        # Traffic cars
        self.traffic = []

        # Obstacles
        self.obstacles = []

        # Power-ups
        self.powerups = []

        self.active_powerup = None
        self.powerup_end_time = 0
        self.shield = False
        self.extra_life = False
        self.nitro_bonus = 0

        # Timers
        now = pygame.time.get_ticks()

        self.last_obstacle_time = now
        self.last_traffic_time = now
        self.last_powerup_time = now
        self.last_event_time = now

        # Road animation
        self.road_line_offset = 0

        # Road event
        self.event_text = ""
        self.event_end_time = 0

    # ==================================
    # CREATE RANDOM COIN
    # ==================================

    def create_coin(self):

        self.coin_x = random.randint(110, 375)
        self.coin_y = -30

        self.coin_weight = random.choice([1, 2, 5])

        if self.coin_weight == 1:
            self.coin_color = YELLOW

        elif self.coin_weight == 2:
            self.coin_color = ORANGE

        else:
            self.coin_color = GOLD

        self.coin_active = True

    # ==================================
    # CREATE OBSTACLE
    # ==================================

    def spawn_obstacle(self):

        safe_lanes = [
            lane for lane in LANES
            if abs(lane - self.player_x) > 80
        ]

        if not safe_lanes:
            safe_lanes = LANES[:]

        x = random.choice(safe_lanes)

        kind = random.choice([
            "barrier",
            "oil",
            "pothole"
        ])

        self.obstacles.append({
            "x": x,
            "y": -70,
            "kind": kind,
            "move": random.choice([-1, 1])
        })

    # ==================================
    # CREATE TRAFFIC
    # ==================================

    def spawn_traffic(self):

        safe_lanes = [
            lane for lane in LANES
            if abs(lane - self.player_x) > 70
        ]

        if not safe_lanes:
            return

        x = random.choice(safe_lanes)

        # Avoid cars spawning too close together
        for car in self.traffic:

            if car["x"] == x and car["y"] < 180:
                return

        self.traffic.append({
            "x": x,
            "y": -120,
            "speed": self.enemy_speed
        })

    # ==================================
    # CREATE POWER-UP
    # ==================================

    def spawn_powerup(self):

        x = random.choice(LANES)

        kind = random.choice([
            "nitro",
            "shield",
            "repair"
        ])

        self.powerups.append({
            "x": x + 25,
            "y": -30,
            "kind": kind,
            "created": pygame.time.get_ticks()
        })

    # ==================================
    # ACTIVATE POWER-UP
    # ==================================

    def activate_powerup(self, kind, now):

        self.active_powerup = kind

        if kind == "nitro":

            self.powerup_end_time = now + 4000
            self.nitro_bonus = 3

        elif kind == "shield":

            self.shield = True
            self.powerup_end_time = 0

        elif kind == "repair":

            if self.obstacles:

                nearest = min(
                    self.obstacles,
                    key=lambda item: abs(item["y"] - self.player_y)
                )

                self.obstacles.remove(nearest)

            else:

                self.extra_life = True

            self.powerup_end_time = now + 2500

    # ==================================
    # UPDATE GAME
    # ==================================

    def update(self):

        if self.game_over:
            return

        now = pygame.time.get_ticks()

        keys = pygame.key.get_pressed()

        # Player movement
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.player_x -= self.player_speed

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.player_x += self.player_speed

        # Keep player inside the road
        self.player_x = max(
            85,
            min(365, self.player_x)
        )

        # Difficulty increases with distance
        progress_level = self.distance // 500

        self.enemy_speed = (
            5 + progress_level * 0.6 + self.coins // 5
        ) * self.difficulty_multiplier

        road_speed = self.enemy_speed + self.nitro_bonus

        # Distance calculation
        self.distance += max(1, int(road_speed / 3))

        # Moving road lines
        self.road_line_offset = (
            self.road_line_offset + int(road_speed)
        ) % 100

        # ==================================
        # COINS
        # ==================================

        if not self.coin_active:

            if now - self.last_coin_time >= 1500:

                self.create_coin()
                self.last_coin_time = now

        if self.coin_active:

            self.coin_y += road_speed

            if self.coin_y > HEIGHT:
                self.coin_active = False

        # ==================================
        # SPAWN OBJECTS
        # ==================================

        obstacle_delay = max(
            650,
            1800 - progress_level * 120
        )

        traffic_delay = max(
            850,
            2300 - progress_level * 140
        )

        if now - self.last_obstacle_time > obstacle_delay:

            self.spawn_obstacle()
            self.last_obstacle_time = now

        if now - self.last_traffic_time > traffic_delay:

            self.spawn_traffic()
            self.last_traffic_time = now

        if now - self.last_powerup_time > 6500:

            self.spawn_powerup()
            self.last_powerup_time = now

        # ==================================
        # MOVE TRAFFIC
        # ==================================

        for car in self.traffic[:]:

            car["y"] += road_speed + car["speed"] * 0.25

            if car["y"] > HEIGHT:
                self.traffic.remove(car)

        # ==================================
        # MOVE OBSTACLES
        # ==================================

        for obstacle in self.obstacles[:]:

            obstacle["y"] += road_speed

            # Moving barrier
            if obstacle["kind"] == "barrier":

                if 100 < obstacle["y"] < 500:

                    obstacle["x"] += obstacle["move"] * 0.7

                    if obstacle["x"] < 105 or obstacle["x"] > 345:
                        obstacle["move"] *= -1

            if obstacle["y"] > HEIGHT:
                self.obstacles.remove(obstacle)

        # ==================================
        # MOVE POWER-UPS
        # ==================================

        for powerup in self.powerups[:]:

            powerup["y"] += road_speed

            # Disappear after 7 seconds
            if now - powerup["created"] > 7000:
                self.powerups.remove(powerup)

            elif powerup["y"] > HEIGHT:
                self.powerups.remove(powerup)

        # ==================================
        # NITRO ROAD EVENT
        # ==================================

        if now - self.last_event_time > 10000:

            self.event_text = "NITRO ROAD STRIP!"
            self.event_end_time = now + 2500
            self.last_event_time = now

        if self.event_text and now < self.event_end_time:

            strip_rect = pygame.Rect(105, 430, 290, 35)

            player_rect = pygame.Rect(
                self.player_x,
                self.player_y,
                50,
                90
            )

            if player_rect.colliderect(strip_rect):

                self.nitro_bonus = 3
                self.event_text = "NITRO BOOST!"
                self.event_end_time = now + 1500

        else:

            self.event_text = ""

            if self.active_powerup != "nitro":
                self.nitro_bonus = 0

        # ==================================
        # PLAYER RECTANGLE
        # ==================================

        player_rect = pygame.Rect(
            self.player_x,
            self.player_y,
            50,
            90
        )

        # ==================================
        # COIN COLLISION
        # ==================================

        if self.coin_active:

            coin_rect = pygame.Rect(
                self.coin_x - 15,
                self.coin_y - 15,
                30,
                30
            )

            if player_rect.colliderect(coin_rect):

                self.coins += self.coin_weight
                self.coin_active = False

        # ==================================
        # TRAFFIC COLLISION
        # ==================================

        for car in self.traffic[:]:

            car_rect = pygame.Rect(
                car["x"],
                car["y"],
                50,
                90
            )

            if player_rect.colliderect(car_rect):

                if self.shield:

                    self.shield = False
                    self.active_powerup = None
                    self.traffic.remove(car)

                elif self.extra_life:

                    self.extra_life = False
                    self.traffic.remove(car)

                else:

                    self.game_over = True

        # ==================================
        # OBSTACLE COLLISION
        # ==================================

        for obstacle in self.obstacles[:]:

            obstacle_rect = pygame.Rect(
                obstacle["x"],
                obstacle["y"],
                50,
                45
            )

            if player_rect.colliderect(obstacle_rect):

                if obstacle["kind"] == "oil":

                    self.player_x += random.choice([-35, 35])

                    self.player_x = max(
                        85,
                        min(365, self.player_x)
                    )

                    self.obstacles.remove(obstacle)

                elif self.shield:

                    self.shield = False
                    self.active_powerup = None
                    self.obstacles.remove(obstacle)

                elif self.extra_life:

                    self.extra_life = False
                    self.obstacles.remove(obstacle)

                else:

                    self.game_over = True

        # ==================================
        # POWER-UP COLLECTION
        # ==================================

        for powerup in self.powerups[:]:

            power_rect = pygame.Rect(
                powerup["x"] - 15,
                powerup["y"] - 15,
                30,
                30
            )

            if player_rect.colliderect(power_rect):

                if self.active_powerup is None:

                    self.activate_powerup(
                        powerup["kind"],
                        now
                    )

                self.powerups.remove(powerup)

        # ==================================
        # POWER-UP TIMEOUT
        # ==================================

        if (
            self.active_powerup == "nitro"
            and now > self.powerup_end_time
        ):

            self.active_powerup = None
            self.nitro_bonus = 0

        if (
            self.active_powerup == "repair"
            and now > self.powerup_end_time
        ):

            self.active_powerup = None

        # ==================================
        # FINISH LINE
        # ==================================

        if self.distance >= self.finish_distance:

            self.distance = self.finish_distance
            self.game_over = True
            self.won = True

        # ==================================
        # SCORE
        # ==================================

        self.score = (
            self.coins * 10
            + self.distance // 5
        )

        if self.won:
            self.score += 100

    # ==================================
    # DRAW GAME
    # ==================================

    def draw(self, screen, font, small_font):

        screen.fill(GREEN)

        # Road
        pygame.draw.rect(
            screen, GRAY,
            (80, 0, 340, HEIGHT)
        )

        # Road borders
        pygame.draw.line(
            screen, WHITE,
            (80, 0), (80, HEIGHT), 5
        )

        pygame.draw.line(
            screen, WHITE,
            (420, 0), (420, HEIGHT), 5
        )

        # Road lane markings
        for y in range(-100, HEIGHT, 100):

            line_y = (
                y + self.road_line_offset
            ) % (HEIGHT + 100) - 50

            pygame.draw.rect(
                screen, WHITE,
                (247, line_y, 6, 50)
            )

        # Nitro strip
        if self.event_text == "NITRO ROAD STRIP!":

            pygame.draw.rect(
                screen, (0, 220, 220),
                (105, 430, 290, 35)
            )

        # Draw obstacles
        for obstacle in self.obstacles:

            rect = pygame.Rect(
                obstacle["x"],
                obstacle["y"],
                50,
                45
            )

            if obstacle["kind"] == "barrier":

                pygame.draw.rect(
                    screen, (230, 120, 20), rect
                )

                pygame.draw.line(
                    screen, WHITE,
                    rect.topleft,
                    rect.bottomright,
                    4
                )

            elif obstacle["kind"] == "oil":

                pygame.draw.ellipse(
                    screen, BLACK, rect
                )

            else:

                pygame.draw.ellipse(
                    screen, (30, 30, 30), rect
                )

                pygame.draw.ellipse(
                    screen, GRAY,
                    rect.inflate(-15, -15)
                )

        # Draw traffic cars
        for car in self.traffic:

            pygame.draw.rect(
                screen, RED,
                (car["x"], car["y"], 50, 90),
                border_radius=7
            )

        # Draw coins
        if self.coin_active:

            pygame.draw.circle(
                screen,
                self.coin_color,
                (self.coin_x, int(self.coin_y)),
                self.coin_radius
            )

            pygame.draw.circle(
                screen, BLACK,
                (self.coin_x, int(self.coin_y)),
                self.coin_radius, 2
            )

            weight_text = small_font.render(
                str(self.coin_weight),
                True,
                BLACK
            )

            screen.blit(
                weight_text,
                (self.coin_x - 5, self.coin_y - 10)
            )

        # Draw power-ups
        power_colors = {
            "nitro": (0, 220, 220),
            "shield": (100, 150, 255),
            "repair": (80, 230, 100)
        }

        for powerup in self.powerups:

            pygame.draw.circle(
                screen,
                power_colors[powerup["kind"]],
                (powerup["x"], int(powerup["y"])),
                15
            )

            letter = {
                "nitro": "N",
                "shield": "S",
                "repair": "R"
            }[powerup["kind"]]

            label = small_font.render(
                letter, True, BLACK
            )

            screen.blit(
                label,
                (powerup["x"] - 5, powerup["y"] - 9)
            )

        # Player car
        car_color = CAR_COLORS.get(
            self.settings.get("car_color", "blue"),
            CAR_COLORS["blue"]
        )

        pygame.draw.rect(
            screen,
            car_color,
            (
                self.player_x,
                self.player_y,
                50,
                90
            ),
            border_radius=7
        )

        # Shield around the car
        if self.shield:

            pygame.draw.rect(
                screen,
                (100, 200, 255),
                (
                    self.player_x - 5,
                    self.player_y - 5,
                    60,
                    100
                ),
                3,
                border_radius=10
            )

        # ==================================
        # GAME INFORMATION
        # ==================================

        screen.blit(
            font.render(
                "Coins: " + str(self.coins),
                True, WHITE
            ),
            (330, 10)
        )

        screen.blit(
            small_font.render(
                "Score: " + str(self.score),
                True, WHITE
            ),
            (10, 10)
        )

        screen.blit(
            small_font.render(
                "Distance: " + str(self.distance) + " m",
                True, WHITE
            ),
            (10, 38)
        )

        screen.blit(
            small_font.render(
                "To finish: " +
                str(max(0, self.finish_distance - self.distance)) + " m",
                True, WHITE
            ),
            (10, 64)
        )

        screen.blit(
            small_font.render(
                "Speed: " +
                str(round(self.enemy_speed + self.nitro_bonus, 1)),
                True, WHITE
            ),
            (330, 42)
        )

        # Active power-up information
        if self.active_powerup:

            if self.active_powerup == "nitro":

                remaining = max(
                    0,
                    (self.powerup_end_time - pygame.time.get_ticks()) / 1000
                )

                power_text = "NITRO: " + str(round(remaining, 1)) + "s"

            elif self.active_powerup == "shield":

                power_text = "SHIELD: One hit"

            else:

                power_text = "REPAIR ACTIVE"

            screen.blit(
                small_font.render(
                    power_text, True, YELLOW
                ),
                (10, 92)
            )

        # Road event message
        if self.event_text:

            screen.blit(
                small_font.render(
                    self.event_text,
                    True,
                    YELLOW
                ),
                (250, 130)
            )
