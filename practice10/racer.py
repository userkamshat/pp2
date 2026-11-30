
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

# Clock controls game speed
clock = pygame.time.Clock()
FPS = 60

# Fonts
font = pygame.font.SysFont("Arial", 28)
big_font = pygame.font.SysFont("Arial", 50)

# Player car
player_width = 50
player_height = 90
player_x = WIDTH // 2 - player_width // 2
player_y = HEIGHT - 120
player_speed = 6

# Enemy car
enemy_width = 50
enemy_height = 90
enemy_x = random.randint(100, WIDTH - 150)
enemy_y = -100
enemy_speed = 5

# Coin
coin_x = random.randint(100, WIDTH - 120)
coin_y = -200
coin_radius = 15
coin_speed = 5

# Score and game status
coins_collected = 0
game_over = False

# Timer for spawning coins
last_coin_time = pygame.time.get_ticks()

# Game loop
running = True

while running:

    # Check keyboard and window events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # Restart the game after losing
        if event.type == pygame.KEYDOWN and game_over:
            if event.key == pygame.K_r:
                player_x = WIDTH // 2 - player_width // 2
                enemy_y = -100
                coin_y = -200
                coins_collected = 0
                enemy_speed = 5
                game_over = False
                last_coin_time = pygame.time.get_ticks()

    if not game_over:

        # Get pressed keyboard keys
        keys = pygame.key.get_pressed()

        # Move player left and right
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player_x -= player_speed

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player_x += player_speed

        # Keep player inside the road
        if player_x < 85:
            player_x = 85

        if player_x > WIDTH - 85 - player_width:
            player_x = WIDTH - 85 - player_width

        # Move enemy car down
        enemy_y += enemy_speed

        # Create a new enemy after it leaves screen
        if enemy_y > HEIGHT:
            enemy_y = -100
            enemy_x = random.randint(100, WIDTH - 150)

        # Move coin down
        coin_y += coin_speed

        # Generate a new coin every 2 seconds
        current_time = pygame.time.get_ticks()

        if current_time - last_coin_time > 2000:

            # Only create a coin if the previous one is gone
            if coin_y > HEIGHT or coin_y < -coin_radius:
                coin_x = random.randint(100, WIDTH - 100)
                coin_y = -30

            last_coin_time = current_time

        # Create rectangles for collision detection
        player_rect = pygame.Rect(
            player_x, player_y, player_width, player_height
        )

        enemy_rect = pygame.Rect(
            enemy_x, enemy_y, enemy_width, enemy_height
        )

        coin_rect = pygame.Rect(
            coin_x - coin_radius,
            coin_y - coin_radius,
            coin_radius * 2,
            coin_radius * 2
        )

        # Check collision between player and enemy
        if player_rect.colliderect(enemy_rect):
            game_over = True

        # Check collision between player and coin
        if player_rect.colliderect(coin_rect):
            coins_collected += 1
            coin_y = HEIGHT + 100

        # Increase enemy speed every 5 collected coins
        enemy_speed = 5 + coins_collected // 5

    # Draw green background
    screen.fill(GREEN)

    # Draw gray road
    pygame.draw.rect(screen, GRAY, (80, 0, 340, HEIGHT))

    # Draw road borders
    pygame.draw.line(screen, WHITE, (80, 0), (80, HEIGHT), 5)
    pygame.draw.line(screen, WHITE, (420, 0), (420, HEIGHT), 5)

    # Draw moving road lines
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

    # Draw coin
    if coin_y < HEIGHT:
        pygame.draw.circle(screen, YELLOW, (coin_x, coin_y), coin_radius)
        pygame.draw.circle(screen, BLACK, (coin_x, coin_y), coin_radius, 2)

    # Show collected coins in the top-right corner
    coin_text = font.render(
        "Coins: " + str(coins_collected), True, WHITE
    )
    screen.blit(coin_text, (WIDTH - 140, 15))

    # Show game over message
    if game_over:
        text = big_font.render("GAME OVER", True, WHITE)
        restart_text = font.render("Press R to restart", True, WHITE)

        screen.blit(text, (110, 280))
        screen.blit(restart_text, (145, 350))

    # Update screen
    pygame.display.update()

    # Control FPS
    clock.tick(FPS)

# Close pygame
pygame.quit()
sys.exit()
