import pygame
import random

CELL = 20
BLACK = (0, 0, 0)
WHITE = (245, 245, 245)
GREEN = (0, 200, 0)
DARK_GREEN = (0, 120, 0)
RED = (255, 40, 40)
DARK_RED = (125, 0, 20)
YELLOW = (255, 220, 0)
ORANGE = (255, 140, 0)
BLUE = (40, 130, 255)
PURPLE = (170, 80, 220)
GRAY = (90, 90, 100)


class SnakeGame:
    def __init__(self, screen, clock, username, settings, personal_best):
        self.screen = screen
        self.clock = clock
        self.username = username
        self.settings = settings
        self.personal_best = personal_best
        self.width, self.height = screen.get_size()
        self.cols = self.width // CELL
        self.rows = self.height // CELL

        self.reset()

    def reset(self):
        center = (self.cols // 2 * CELL, self.rows // 2 * CELL)
        self.snake = [center, (center[0] - CELL, center[1]),
                      (center[0] - 2 * CELL, center[1])]
        self.direction = (CELL, 0)
        self.next_direction = (CELL, 0)
        self.score = 0
        self.level = 1
        self.foods_eaten = 0
        self.obstacles = []
        self.food = None
        self.food_kind = "normal"
        self.food_points = 10
        self.food_started = pygame.time.get_ticks()
        self.food_lifetime = 7000
        self.powerup = None
        self.powerup_kind = None
        self.powerup_started = 0
        self.effect = None
        self.effect_until = 0
        self.shield_ready = False
        self.game_over = False
        self.last_move = pygame.time.get_ticks()
        self.spawn_food()

    def occupied(self):
        return set(self.snake) | set(self.obstacles)

    def random_cell(self, extra_blocked=None):
        blocked = self.occupied()
        if extra_blocked:
            blocked |= set(extra_blocked)
        cells = [
            (x * CELL, y * CELL)
            for x in range(1, self.cols - 1)
            for y in range(2, self.rows - 1)
            if (x * CELL, y * CELL) not in blocked
        ]
        return random.choice(cells) if cells else None

    def spawn_food(self):
        self.food = self.random_cell([self.powerup] if self.powerup else [])
        roll = random.random()
        if roll < 0.12:
            self.food_kind, self.food_points, self.food_lifetime = "poison", 0, 7000
        elif roll < 0.38:
            self.food_kind, self.food_points, self.food_lifetime = "bonus", 30, 5000
        else:
            self.food_kind, self.food_points, self.food_lifetime = "normal", 10, 7000
        self.food_started = pygame.time.get_ticks()

    def spawn_powerup(self):
        self.powerup = self.random_cell([self.food] if self.food else [])
        if self.powerup is not None:
            self.powerup_kind = random.choice(["speed", "slow", "shield"])
            self.powerup_started = pygame.time.get_ticks()

    def add_obstacles_for_level(self):
        # Keep a 7-by-7 safe area around the snake when placing blocks.
        head_x, head_y = self.snake[0]
        safe = {
            (x * CELL, y * CELL)
            for x in range(head_x // CELL - 3, head_x // CELL + 4)
            for y in range(head_y // CELL - 3, head_y // CELL + 4)
        }
        self.obstacles = []
        wanted = min(3 + self.level, 18)
        attempts = 0
        while len(self.obstacles) < wanted and attempts < 1000:
            attempts += 1
            cell = (random.randrange(1, self.cols - 1) * CELL,
                    random.randrange(2, self.rows - 1) * CELL)
            if cell in safe or cell in self.snake or cell in self.obstacles:
                continue
            self.obstacles.append(cell)
        if self.food in self.obstacles:
            self.spawn_food()
        if self.powerup in self.obstacles:
            self.powerup = None
            self.powerup_kind = None

    def speed(self):
        value = 8 + (self.level - 1) * 2
        now = pygame.time.get_ticks()
        if self.effect == "speed" and now < self.effect_until:
            value *= 1.7
        elif self.effect == "slow" and now < self.effect_until:
            value *= 0.55
        elif self.effect in ("speed", "slow") and now >= self.effect_until:
            self.effect = None
        return max(3, int(value))

    def activate_powerup(self):
        now = pygame.time.get_ticks()
        if self.powerup_kind == "shield":
            self.shield_ready = True
            self.effect = "shield"
        else:
            self.effect = self.powerup_kind
            self.effect_until = now + 5000
        self.powerup = None
        self.powerup_kind = None

    def collision(self, new_head):
        x, y = new_head
        wall = x < CELL or x >= self.width - CELL or y < CELL or y >= self.height - CELL
        obstacle = new_head in self.obstacles
        body = new_head in self.snake[:-1]
        if wall or obstacle or body:
            if self.shield_ready:
                self.shield_ready = False
                self.effect = None
                # Shield absorbs the collision; the snake stays in place for this tick.
                return True
            self.game_over = True
            return True
        return False

    def update(self):
        now = pygame.time.get_ticks()

        if self.food and now - self.food_started >= self.food_lifetime:
            self.spawn_food()

        if self.powerup is None and random.random() < 0.002:
            self.spawn_powerup()
        if self.powerup and now - self.powerup_started >= 8000:
            self.powerup = None
            self.powerup_kind = None

        self.direction = self.next_direction
        head = self.snake[0]
        new_head = (head[0] + self.direction[0], head[1] + self.direction[1])

        if self.collision(new_head):
            return

        self.snake.insert(0, new_head)

        if new_head == self.food:
            if self.food_kind == "poison":
                for _ in range(2):
                    if len(self.snake) > 1:
                        self.snake.pop()
                if len(self.snake) <= 1:
                    self.game_over = True
                    return
            else:
                self.score += self.food_points
                self.foods_eaten += 1
                new_level = self.foods_eaten // 3 + 1
                if new_level > self.level:
                    self.level = new_level
                    if self.level >= 3:
                        self.add_obstacles_for_level()
            self.spawn_food()
        else:
            self.snake.pop()

        if self.powerup and new_head == self.powerup:
            self.activate_powerup()

    def draw_cell(self, position, color, inset=2):
        pygame.draw.rect(
            self.screen, color,
            (position[0] + inset, position[1] + inset,
             CELL - inset * 2, CELL - inset * 2),
            border_radius=3
        )

    def draw(self):
        self.screen.fill(BLACK)
        if self.settings.get("grid", True):
            for x in range(0, self.width, CELL):
                pygame.draw.line(self.screen, (35, 35, 35), (x, 0), (x, self.height))
            for y in range(0, self.height, CELL):
                pygame.draw.line(self.screen, (35, 35, 35), (0, y), (self.width, y))

        pygame.draw.rect(self.screen, WHITE, (0, 0, self.width, self.height), 2)

        for block in self.obstacles:
            self.draw_cell(block, GRAY)
        if self.food:
            color = DARK_RED if self.food_kind == "poison" else (
                YELLOW if self.food_kind == "bonus" else RED
            )
            self.draw_cell(self.food, color)
        if self.powerup:
            colors = {"speed": BLUE, "slow": PURPLE, "shield": WHITE}
            self.draw_cell(self.powerup, colors[self.powerup_kind], 1)

        snake_color = tuple(self.settings.get("snake_color", GREEN))
        for index, part in enumerate(self.snake):
            self.draw_cell(part, DARK_GREEN if index == 0 else snake_color)

        font = pygame.font.SysFont("Arial", 18)
        info = f"{self.username} | Score: {self.score} | Level: {self.level} | Best: {self.personal_best}"
        self.screen.blit(font.render(info, True, WHITE), (8, 5))

        if self.shield_ready:
            effect_text = "Shield ready"
        elif self.effect in ("speed", "slow"):
            left = max(0, (self.effect_until - pygame.time.get_ticks()) // 1000)
            effect_text = f"{self.effect.title()} {left}s"
        else:
            effect_text = "Power-up: none"
        self.screen.blit(font.render(effect_text, True, WHITE), (8, 27))
        pygame.display.flip()

    def run(self):
        running = True
        while running and not self.game_over:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return self.score, self.level, False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return self.score, self.level, False
                    if event.key == pygame.K_UP and self.direction != (0, CELL):
                        self.next_direction = (0, -CELL)
                    elif event.key == pygame.K_DOWN and self.direction != (0, -CELL):
                        self.next_direction = (0, CELL)
                    elif event.key == pygame.K_LEFT and self.direction != (CELL, 0):
                        self.next_direction = (-CELL, 0)
                    elif event.key == pygame.K_RIGHT and self.direction != (-CELL, 0):
                        self.next_direction = (CELL, 0)

            now = pygame.time.get_ticks()
            if now - self.last_move >= 1000 // self.speed():
                self.update()
                self.last_move = now

            self.draw()
            self.clock.tick(60)

        return self.score, self.level, True
