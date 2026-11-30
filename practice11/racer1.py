
import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Screen settings
WIDTH = 500
HEIGHT = 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Racer Game")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (80, 80, 80)
GREEN = (30, 130, 50)
RED = (220, 30, 30)
BLUE = (30, 80, 220)
YELLOW = (255, 220, 0)
ORANGE = (255, 140, 0)
GOLD = (255, 190, 0)

# Game settings
clock = pygame.time.Clock()
FPS = 60

# Fonts
font = pygame.font.SysFont("Arial", 25)
big_font = pygame.font.SysFont("Arial", 50)

# Player car settings
player_width = 50
player_height = 90
player_x = WIDTH // 2 - player_width // 2
player_y = HEIGHT - 120
player_speed = 6

# Enemy car settings
enemy_width = 50
enemy_height = 90
enemy_x = random.randint(100, 350)
enemy_y = -100
enemy_speed = 5

# Coin settings
coin_x = 0
coin_y = 0
coin_radius = 15
coin_speed = 5
coin_weight = 1
coin_color = YELLOW
coin_active = False

# Time settings
last_coin_time = pygame.time.get_ticks()

# Score and speed settings
coins_collected = 0
N = 5  # Enemy speed increases every 5 coin points

# Game status
game_over = False


# Function to create a random coin
def create_coin():

    global coin_x, coin_y, coin_weight
    global coin_color, coin_active

    # Generate random coin position on the road
    coin_x = random.randint(105, 395)
    coin_y = -30

    # Randomly select coin weight
    coin_weight = random.choice([1, 2, 5])

    # Select coin color according to its weight
    if coin_weight == 1:
        coin_color = YELLOW
    elif coin_weight == 2:
        coin_color = ORANGE
    else:
        coin_color = GOLD

    # Activate the coin
    coin_active = True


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

                player_x = WIDTH // 2 - player_width // 2
                enemy_x = random.randint(100, 350)
                enemy_y = -100
                enemy_speed = 5

                coins_collected = 0
                coin_active = False
                last_coin_time = pygame.time.get_ticks()

                game_over = False

    if not game_over:

        # Read keyboard input
        keys = pygame.key.get_pressed()

        # Move player left
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player_x -= player_speed

        # Move player right
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player_x += player_speed

        # Keep player inside the road
        if player_x < 85:
            player_x = 85

        if player_x > WIDTH - 85 - player_width:
            player_x = WIDTH - 85 - player_width

        # Move enemy down
        enemy_y += enemy_speed

        # Create a new enemy when it leaves the screen
        if enemy_y > HEIGHT:
            enemy_y = -100
            enemy_x = random.randint(100, 350)

        # Get current time
        current_time = pygame.time.get_ticks()

        # Generate a coin every 1.5 seconds
        if not coin_active and current_time - last_coin_time >= 1500:
            create_coin()
            last_coin_time = current_time

        # Move coin down
        if coin_active:

            coin_y += coin_speed

            # Remove coin if it leaves the screen
            if coin_y > HEIGHT:
                coin_active = False

        # Create rectangles for collision detection
        player_rect = pygame.Rect(
            player_x, player_y,
            player_width, player_height
        )

        enemy_rect = pygame.Rect(
            enemy_x, enemy_y,
            enemy_width, enemy_height
        )

        # Check collision with enemy
        if player_rect.colliderect(enemy_rect):
            game_over = True

        # Check collision with coin
        if coin_active:

            coin_rect = pygame.Rect(
                coin_x - coin_radius,
                coin_y - coin_radius,
                coin_radius * 2,
                coin_radius * 2
            )

            if player_rect.colliderect(coin_rect):

                # Add coin weight to total score
                coins_collected += coin_weight

                # Remove collected coin
                coin_active = False

        # Increase enemy speed every N points
        enemy_speed = 5 + (coins_collected // N)

    # Draw background
    screen.fill(GREEN)

    # Draw road
    pygame.draw.rect(screen, GRAY, (80, 0, 340, HEIGHT))

    # Draw road borders
    pygame.draw.line(screen, WHITE, (80, 0), (80, HEIGHT), 5)
    pygame.draw.line(screen, WHITE, (420, 0), (420, HEIGHT), 5)

    # Draw road markings
    for y in range(0, HEIGHT, 100):
        pygame.draw.rect(screen, WHITE, (247, y, 6, 50))

    # Draw player car
    pygame.draw.rect(
        screen, BLUE,
        (player_x, player_y, player_width, player_height)
    )

    # Draw enemy car
    pygame.draw.rect(
        screen, RED,
        (enemy_x, enemy_y, enemy_width, enemy_height)
    )

    # Draw active coin
    if coin_active:

        pygame.draw.circle(
            screen, coin_color,
            (coin_x, coin_y), coin_radius
        )

        pygame.draw.circle(
            screen, BLACK,
            (coin_x, coin_y), coin_radius, 2
        )

        # Display coin weight
        weight_text = font.render(
            str(coin_weight), True, BLACK
        )

        screen.blit(
            weight_text,
            (coin_x - 7, coin_y - 12)
        )

    # Display total coin points
    coin_text = font.render(
        "Coins: " + str(coins_collected), True, WHITE
    )

    screen.blit(coin_text, (WIDTH - 145, 15))

    # Display enemy speed
    speed_text = font.render(
        "Speed: " + str(enemy_speed), True, WHITE
    )

    screen.blit(speed_text, (10, 15))

    # Display game over message
    if game_over:

        text = big_font.render("GAME OVER", True, WHITE)
        restart_text = font.render(
            "Press R to restart", True, WHITE
        )

        screen.blit(text, (110, 280))
        screen.blit(restart_text, (145, 350))

    # Update display
    pygame.display.update()

    # Control FPS
    clock.tick(FPS)

# Close pygame
pygame.quit()
sys.exit()
