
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
GRAY = (50, 50, 50)

# Game clock
clock = pygame.time.Clock()

# Font
font = pygame.font.SysFont("Arial", 25)
big_font = pygame.font.SysFont("Arial", 50)

# Create the snake in the center of the screen
snake = [
    (300, 300),
    (280, 300),
    (260, 300)
]

# Initial movement direction
direction = (CELL_SIZE, 0)

# Food position
food = (100, 100)

# Score and level
score = 0
level = 1

# Game status
game_over = False


# Function to generate food in a free position
def generate_food():

    while True:

        # Generate random grid coordinates
        x = random.randrange(0, WIDTH, CELL_SIZE)
        y = random.randrange(0, HEIGHT, CELL_SIZE)

        # Food must not appear on the snake
        if (x, y) not in snake:
            return (x, y)


# Generate the first food
food = generate_food()

# Main game loop
running = True

while running:

    # Handle events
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
                food = generate_food()
                game_over = False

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

        # Get the current head position
        head_x, head_y = snake[0]

        # Calculate the new head position
        new_head = (
            head_x + direction[0],
            head_y + direction[1]
        )

        # Check collision with walls
        if (new_head[0] < 0 or
            new_head[0] >= WIDTH or
            new_head[1] < 0 or
            new_head[1] >= HEIGHT):

            game_over = True

        else:

            # Check whether the snake eats food
            eating_food = new_head == food

            # Check collision with the snake's body
            body_to_check = snake if eating_food else snake[:-1]

            if new_head in body_to_check:
                game_over = True

            else:

                # Add new head to the snake
                snake.insert(0, new_head)

                # If food is eaten
                if eating_food:

                    # Increase score
                    score += 10

                    # Generate new food
                    food = generate_food()

                else:

                    # Remove the last part of the snake
                    snake.pop()

                # Increase level after every 3 foods
                level = (score // 30) + 1

    # Set speed according to level
    speed = 8 + (level - 1) * 2

    # Draw black background
    screen.fill(BLACK)

    # Draw grid lines
    for x in range(0, WIDTH, CELL_SIZE):
        pygame.draw.line(screen, GRAY, (x, 0), (x, HEIGHT))

    for y in range(0, HEIGHT, CELL_SIZE):
        pygame.draw.line(screen, GRAY, (0, y), (WIDTH, y))

    # Draw snake
    for i, segment in enumerate(snake):

        # Head is dark green, body is green
        color = DARK_GREEN if i == 0 else GREEN

        pygame.draw.rect(
            screen,
            color,
            (segment[0], segment[1], CELL_SIZE, CELL_SIZE)
        )

    # Draw food
    pygame.draw.rect(
        screen,
        RED,
        (food[0], food[1], CELL_SIZE, CELL_SIZE)
    )

    # Display score
    score_text = font.render("Score: " + str(score), True, WHITE)
    screen.blit(score_text, (10, 10))

    # Display level
    level_text = font.render("Level: " + str(level), True, WHITE)
    screen.blit(level_text, (450, 10))

    # Display game over message
    if game_over:

        over_text = big_font.render("GAME OVER", True, RED)
        restart_text = font.render("Press R to restart", True, WHITE)

        screen.blit(over_text, (160, 250))
        screen.blit(restart_text, (190, 320))

    # Update display
    pygame.display.update()

    # Control snake speed
    clock.tick(speed)

# Close pygame
pygame.quit()
sys.exit()
