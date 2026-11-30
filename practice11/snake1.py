
import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Screen settings
WIDTH = 600
HEIGHT = 600
CELL_SIZE = 20

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 200, 0)
DARK_GREEN = (0, 120, 0)
RED = (255, 0, 0)
YELLOW = (255, 220, 0)
ORANGE = (255, 140, 0)
GRAY = (50, 50, 50)

# Game clock
clock = pygame.time.Clock()

# Fonts
font = pygame.font.SysFont("Arial", 25)
big_font = pygame.font.SysFont("Arial", 50)

# Initial snake position
snake = [
    (300, 300),
    (280, 300),
    (260, 300)
]

# Initial movement direction
direction = (CELL_SIZE, 0)

# Food settings
food = (100, 100)
food_weight = 10
food_color = RED

# Food timer
food_start_time = pygame.time.get_ticks()
FOOD_LIFETIME = 5000  # Food disappears after 5 seconds

# Score and level
score = 0
level = 1
foods_eaten = 0

# Game status
game_over = False


# Function to generate food
def generate_food():

    global food_weight, food_color

    # Generate a random position
    while True:

        x = random.randrange(0, WIDTH, CELL_SIZE)
        y = random.randrange(0, HEIGHT, CELL_SIZE)

        # Food cannot appear on the snake
        if (x, y) not in snake:

            # Randomly choose food weight
            food_weight = random.choice([10, 20, 30])

            # Choose color according to food weight
            if food_weight == 10:
                food_color = RED
            elif food_weight == 20:
                food_color = YELLOW
            else:
                food_color = ORANGE

            return (x, y)


# Create the first food
food = generate_food()

# Main game loop
running = True

while running:

    # Handle keyboard and window events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Restart game after losing
        if event.type == pygame.KEYDOWN and game_over:

            if event.key == pygame.K_r:

                snake = [
                    (300, 300),
                    (280, 300),
                    (260, 300)
                ]

                direction = (CELL_SIZE, 0)

                score = 0
                level = 1
                foods_eaten = 0

                game_over = False

                # Generate new food and reset timer
                food = generate_food()
                food_start_time = pygame.time.get_ticks()

        # Control snake direction
        if event.type == pygame.KEYDOWN and not game_over:

            # Move up
            if event.key == pygame.K_UP and direction != (0, CELL_SIZE):
                direction = (0, -CELL_SIZE)

            # Move down
            elif event.key == pygame.K_DOWN and direction != (0, -CELL_SIZE):
                direction = (0, CELL_SIZE)

            # Move left
            elif event.key == pygame.K_LEFT and direction != (CELL_SIZE, 0):
                direction = (-CELL_SIZE, 0)

            # Move right
            elif event.key == pygame.K_RIGHT and direction != (-CELL_SIZE, 0):
                direction = (CELL_SIZE, 0)

    if not game_over:

        # Get current time
        current_time = pygame.time.get_ticks()

        # Check if food has disappeared after 5 seconds
        if current_time - food_start_time >= FOOD_LIFETIME:

            # Generate new food
            food = generate_food()

            # Reset food timer
            food_start_time = current_time

        # Calculate new snake head position
        head_x, head_y = snake[0]

        new_head = (
            head_x + direction[0],
            head_y + direction[1]
        )

        # Check wall collision
        if (new_head[0] < 0 or
            new_head[0] >= WIDTH or
            new_head[1] < 0 or
            new_head[1] >= HEIGHT):

            game_over = True

        else:

            # Check if snake eats food
            eating_food = new_head == food

            # Check collision with snake body
            # The tail moves away if food is not eaten
            body_to_check = snake if eating_food else snake[:-1]

            if new_head in body_to_check:

                game_over = True

            else:

                # Add new head
                snake.insert(0, new_head)

                if eating_food:

                    # Add food weight to score
                    score += food_weight

                    # Count collected food
                    foods_eaten += 1

                    # Generate new food
                    food = generate_food()

                    # Reset food timer
                    food_start_time = pygame.time.get_ticks()

                else:

                    # Remove tail if food was not eaten
                    snake.pop()

        # Increase level after every 3 foods
        level = (foods_eaten // 3) + 1

    # Increase snake speed with each level
    speed = 8 + (level - 1) * 2

    # Draw background
    screen.fill(BLACK)

    # Draw grid
    for x in range(0, WIDTH, CELL_SIZE):
        pygame.draw.line(screen, GRAY, (x, 0), (x, HEIGHT))

    for y in range(0, HEIGHT, CELL_SIZE):
        pygame.draw.line(screen, GRAY, (0, y), (WIDTH, y))

    # Draw snake
    for i, segment in enumerate(snake):

        # Give the head a darker color
        if i == 0:
            color = DARK_GREEN
        else:
            color = GREEN

        pygame.draw.rect(
            screen,
            color,
            (segment[0], segment[1], CELL_SIZE, CELL_SIZE)
        )

    # Draw food with its selected color
    pygame.draw.rect(
        screen,
        food_color,
        (food[0], food[1], CELL_SIZE, CELL_SIZE)
    )

    # Display score
    score_text = font.render(
        "Score: " + str(score), True, WHITE
    )

    screen.blit(score_text, (10, 10))

    # Display level
    level_text = font.render(
        "Level: " + str(level), True, WHITE
    )

    screen.blit(level_text, (450, 10))

    # Display remaining food time
    remaining_time = max(
        0,
        (FOOD_LIFETIME - (pygame.time.get_ticks() - food_start_time)) // 1000
    )

    timer_text = font.render(
        "Food time: " + str(remaining_time), True, WHITE
    )

    screen.blit(timer_text, (200, 10))

    # Display game over message
    if game_over:

        over_text = big_font.render(
            "GAME OVER", True, RED
        )

        restart_text = font.render(
            "Press R to restart", True, WHITE
        )

        screen.blit(over_text, (160, 250))
        screen.blit(restart_text, (190, 320))

    # Update display
    pygame.display.update()

    # Control snake speed
    clock.tick(speed)

# Close pygame
pygame.quit()
sys.exit()
