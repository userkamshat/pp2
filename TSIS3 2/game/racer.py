import pygame
import random
from game.assets import AssetManager
from game.audio import SoundManager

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

LANES = [135, 250, 365]  # x coordinate for the left side of each car


class RacerGame:
    def __init__(self, username, settings):
        self.username = username
        self.assets = AssetManager()
        self.sounds = SoundManager(settings.get('sound', True))
        self.settings = settings
        self.player_width = 50
        self.player_height = 90
        self.player_x = WIDTH // 2 - self.player_width // 2
        self.player_y = HEIGHT - 120
        self.player_speed = 6

        self.coins = 0
        self.distance = 0
        self.finish_distance = 3000
        self.score = 0
        self.game_over = False
        self.won = False

        difficulty = settings.get("difficulty", "normal")
        self.difficulty_multiplier = {"easy": 0.8, "normal": 1.0, "hard": 1.3}.get(difficulty, 1.0)

        self.enemy_speed = 5 * self.difficulty_multiplier

        self.coin_active = False
        self.coin_x = 0
        self.coin_y = -30
        self.coin_weight = 1
        self.coin_color = YELLOW
        self.coin_radius = 15
        self.last_coin_time = pygame.time.get_ticks()

        self.obstacles = []
        self.traffic = []
        self.powerups = []
        self.last_obstacle_time = pygame.time.get_ticks()
        self.last_traffic_time = pygame.time.get_ticks()
        self.last_powerup_time = pygame.time.get_ticks()

        self.active_powerup = None
        self.powerup_end_time = 0
        self.extra_life_end_time = 0
        self.event_active = False
        self.shield = False
        self.extra_life = False
        self.nitro_bonus = 0

        self.road_line_offset = 0
        self.event_text = ""
        self.event_end_time = 0
        self.last_event_time = pygame.time.get_ticks()
        self.moving_barrier = None

    def create_coin(self):
        self.coin_x = random.randint(110, 375)
        self.coin_y = -30
        self.coin_weight = random.choice([1, 2, 5])
        self.coin_color = {1: YELLOW, 2: ORANGE, 5: GOLD}[self.coin_weight]
        self.coin_active = True

    def spawn_obstacle(self):
        # Keep a clear area around the player when an object is created.
        safe_lanes = [x for x in LANES if abs(x - self.player_x) > 80]
        if not safe_lanes:
            safe_lanes = LANES[:]
        x = random.choice(safe_lanes)
        kind = random.choice(["barrier", "oil", "pothole"])
        self.obstacles.append({"x": x, "y": -70, "kind": kind, "move": random.choice([-1, 1])})

    def spawn_traffic(self):
        safe_lanes = [x for x in LANES if not (x == min(LANES, key=lambda lane: abs(lane - self.player_x)))]
        x = random.choice(safe_lanes)
        # Do not place a new traffic car too close to another car at the top.
        for car in self.traffic:
            if car["x"] == x and car["y"] < 180:
                return
        self.traffic.append({"x": x, "y": -120, "speed": self.enemy_speed + random.randint(0, 2)})

    def spawn_powerup(self):
        x = random.choice(LANES)
        kind = random.choice(["nitro", "shield", "repair"])
        self.powerups.append({"x": x + 25, "y": -30, "kind": kind, "created": pygame.time.get_ticks()})

    def activate_powerup(self, kind, now):
        # Only one power-up can be active at a time.
        self.active_powerup = kind
        if kind == "nitro":
            self.powerup_end_time = now + 4000
            self.nitro_bonus = 4
            self.sounds.play('nitro')
        elif kind == "shield":
            self.shield = True
            self.powerup_end_time = now + 5000
        elif kind == "repair":
            # Repair removes the nearest obstacle; otherwise it grants one extra crash.
            if self.obstacles:
                nearest = min(self.obstacles, key=lambda item: abs(item["y"] - self.player_y))
                self.obstacles.remove(nearest)
            else:
                self.extra_life = True
                self.extra_life_end_time = now + 5000
            self.active_powerup = "repair"
            self.powerup_end_time = now + 2500

    def update(self):
        if self.game_over:
            return

        now = pygame.time.get_ticks()
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.player_x -= self.player_speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.player_x += self.player_speed

        self.player_x = max(85, min(WIDTH - 85 - self.player_width, self.player_x))

        # Difficulty grows with distance.
        progress_level = self.distance // 500
        self.enemy_speed = (5 + progress_level * 0.6 + self.coins // 5) * self.difficulty_multiplier
        road_speed = self.enemy_speed + self.nitro_bonus

        self.distance += max(1, int(road_speed / 3))
        self.road_line_offset = (self.road_line_offset + int(road_speed)) % 100

        # Keep the Practice 11 weighted coin system.
        if not self.coin_active and now - self.last_coin_time >= 1500:
            self.create_coin()
            self.last_coin_time = now
        if self.coin_active:
            self.coin_y += road_speed
            if self.coin_y > HEIGHT:
                self.coin_active = False

        # Spawn frequency increases with progress.
        obstacle_delay = max(650, 1800 - progress_level * 120)
        traffic_delay = max(850, 2300 - progress_level * 140)
        if now - self.last_obstacle_time > obstacle_delay:
            self.spawn_obstacle()
            self.last_obstacle_time = now
        if now - self.last_traffic_time > traffic_delay:
            self.spawn_traffic()
            self.last_traffic_time = now
        if now - self.last_powerup_time > 6500:
            self.spawn_powerup()
            self.last_powerup_time = now

        # Move traffic and obstacles down the road.
        for car in self.traffic[:]:
            car["y"] += road_speed + car["speed"] * 0.25
            if car["y"] > HEIGHT:
                self.traffic.remove(car)

        for obstacle in self.obstacles[:]:
            obstacle["y"] += road_speed
            if obstacle["kind"] == "barrier" and 100 < obstacle["y"] < 500:
                obstacle["x"] += obstacle["move"] * 0.7
                if obstacle["x"] < 105 or obstacle["x"] > 345:
                    obstacle["move"] *= -1
            if obstacle["y"] > HEIGHT:
                self.obstacles.remove(obstacle)

        # Power-ups disappear after 7 seconds if not collected.
        for powerup in self.powerups[:]:
            powerup["y"] += road_speed
            if now - powerup["created"] > 7000 or powerup["y"] > HEIGHT:
                self.powerups.remove(powerup)

        # Occasional road event: a temporary nitro strip.
        if now - self.last_event_time > 10000 and not self.event_active:
            self.event_text = "NITRO ROAD STRIP!"
            self.event_end_time = now + 2500
            self.event_active = True
            self.last_event_time = now
        if self.event_active and now < self.event_end_time:
            strip_rect = pygame.Rect(105, 430, 290, 35)
            player_rect = pygame.Rect(self.player_x, self.player_y, 50, 90)
            if player_rect.colliderect(strip_rect) and self.event_text == "NITRO ROAD STRIP!":
                self.nitro_bonus = max(self.nitro_bonus, 3)
                self.event_text = "NITRO BOOST!"
                self.event_end_time = now + 1500
        elif self.event_active:
            self.event_active = False
            self.event_text = ""
            if self.active_powerup != "nitro":
                self.nitro_bonus = 0

        player_rect = pygame.Rect(self.player_x, self.player_y, 50, 90)

        # Coin collision.
        if self.coin_active:
            coin_rect = pygame.Rect(self.coin_x - 15, self.coin_y - 15, 30, 30)
            if player_rect.colliderect(coin_rect):
                self.coins += self.coin_weight
                self.sounds.play('coin')
                self.coin_active = False

        # Traffic collision.
        for car in self.traffic[:]:
            car_rect = pygame.Rect(car["x"], car["y"], 50, 90)
            if player_rect.colliderect(car_rect):
                if self.shield:
                    self.shield = False
                    self.active_powerup = None
                    self.traffic.remove(car)
                elif self.extra_life:
                    self.extra_life = False
                    self.traffic.remove(car)
                else:
                    self.sounds.play('crash')
                    self.game_over = True

        # Obstacle collision.
        for obstacle in self.obstacles[:]:
            obstacle_rect = pygame.Rect(obstacle["x"], obstacle["y"], 50, 45)
            if player_rect.colliderect(obstacle_rect):
                if obstacle["kind"] == "oil":
                    self.player_x += random.choice([-35, 35])
                    self.player_x = max(85, min(365, self.player_x))
                    self.obstacles.remove(obstacle)
                elif self.shield:
                    self.shield = False
                    self.active_powerup = None
                    self.obstacles.remove(obstacle)
                elif self.extra_life:
                    self.extra_life = False
                    self.obstacles.remove(obstacle)
                else:
                    self.sounds.play('crash')
                    self.game_over = True

        # Collect power-ups.
        for powerup in self.powerups[:]:
            power_rect = pygame.Rect(powerup["x"] - 15, powerup["y"] - 15, 30, 30)
            if player_rect.colliderect(power_rect):
                if self.active_powerup is None:
                    self.activate_powerup(powerup["kind"], now)
                self.powerups.remove(powerup)

        # Timed power-ups end.
        if self.active_powerup == "nitro" and now > self.powerup_end_time:
            self.active_powerup = None
            self.nitro_bonus = 0
        if self.active_powerup == "repair" and now > self.powerup_end_time:
            self.active_powerup = None
        if self.active_powerup == "shield" and now > self.powerup_end_time:
            self.active_powerup = None
            self.shield = False
        if self.extra_life and now > self.extra_life_end_time:
            self.extra_life = False

        if self.distance >= self.finish_distance:
            self.distance = self.finish_distance
            self.game_over = True
            self.won = True

        self.score = self.coins * 10 + self.distance // 5
        if self.won:
            self.score += 100


    def draw(self, screen, font, small_font):
        screen.fill((35, 130, 55))
        # Road and moving lane markings
        self.assets.draw(screen, "road", (80, 0, 340, HEIGHT))
        pygame.draw.line(screen, (245, 245, 245), (80, 0), (80, HEIGHT), 5)
        pygame.draw.line(screen, (245, 245, 245), (420, 0), (420, HEIGHT), 5)
        for y in range(-100, HEIGHT, 100):
            line_y = (y + self.road_line_offset) % (HEIGHT + 100) - 50
            pygame.draw.rect(screen, (245, 245, 245), (247, line_y, 6, 50))

        # Side scenery gives the road more depth.
        for y in range(-80, HEIGHT, 170):
            yy = (y + self.road_line_offset * 2) % (HEIGHT + 170) - 80
            self.assets.draw(screen, "tree", (12, yy, 55, 65))
            self.assets.draw(screen, "bush", (430, yy + 55, 55, 42))

        if self.event_text == "NITRO ROAD STRIP!":
            self.assets.draw(screen, "boost_strip", (105, 420, 290, 48))

        for obstacle in self.obstacles:
            key = {"barrier": "barrier", "oil": "oil", "pothole": "pothole"}.get(obstacle["kind"])
            self.assets.draw(screen, key, (obstacle["x"] - 8, obstacle["y"] - 5, 66, 55))

        for car in self.traffic:
            self.assets.draw(screen, "enemy_car", (car["x"], car["y"], 50, 90))

        if self.coin_active:
            self.assets.draw(screen, "coin", (self.coin_x - 17, self.coin_y - 17, 34, 34))
            weight_text = small_font.render(str(self.coin_weight), True, (30, 30, 30))
            screen.blit(weight_text, weight_text.get_rect(center=(self.coin_x, int(self.coin_y))))

        for powerup in self.powerups:
            self.assets.draw(screen, powerup["kind"], (powerup["x"] - 18, powerup["y"] - 18, 36, 36))

        car_key = "player_" + self.settings.get("car_color", "blue")
        if car_key not in self.assets.images:
            car_key = "player_blue"
        self.assets.draw(screen, car_key, (self.player_x - 4, self.player_y - 4, 58, 98))

        if self.shield:
            pygame.draw.ellipse(screen, (100, 210, 255), (self.player_x - 8, self.player_y - 8, 66, 106), 3)

        # HUD panel
        pygame.draw.rect(screen, (15, 25, 40), (0, 0, WIDTH, 112))
        pygame.draw.line(screen, (80, 190, 255), (0, 111), (WIDTH, 111), 2)
        screen.blit(font.render("Coins: " + str(self.coins), True, (255, 220, 0)), (330, 8))
        screen.blit(small_font.render("Score: " + str(self.score), True, WHITE), (12, 10))
        screen.blit(small_font.render("Distance: " + str(self.distance) + " m", True, WHITE), (12, 38))
        screen.blit(small_font.render("To finish: " + str(max(0, self.finish_distance - self.distance)) + " m",
                                      True, WHITE), (12, 64))
        screen.blit(small_font.render("Speed: " + str(round(self.enemy_speed + self.nitro_bonus, 1)),
                                      True, WHITE), (330, 42))

        if self.active_powerup:
            if self.active_powerup == "nitro":
                remaining = max(0, (self.powerup_end_time - pygame.time.get_ticks()) / 1000)
                label = "NITRO " + str(round(remaining, 1)) + "s"
            elif self.active_powerup == "shield":
                remaining = max(0, (self.powerup_end_time - pygame.time.get_ticks()) / 1000)
                label = "SHIELD " + str(round(remaining, 1)) + "s"
            else:
                label = "REPAIR"
            screen.blit(small_font.render("Power: " + label, True, (255, 230, 80)), (12, 88))
        elif self.extra_life:
            screen.blit(small_font.render("Repair protection ready", True, (120, 255, 140)), (12, 88))

        if self.event_text:
            screen.blit(small_font.render(self.event_text, True, (255, 240, 100)), (250, 130))
