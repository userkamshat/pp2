
import pygame
import sys
import math

# Initialize pygame
pygame.init()

# Screen settings
WIDTH = 1000
HEIGHT = 700
TOOLBAR_HEIGHT = 100

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("My Paint Application")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 180, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 220, 0)
PURPLE = (150, 0, 200)
ORANGE = (255, 140, 0)
PINK = (255, 100, 150)
GRAY = (180, 180, 180)

# Available colors
colors = [
    BLACK, RED, GREEN, BLUE,
    YELLOW, PURPLE, ORANGE, PINK
]

# Selected color and tool
current_color = BLACK
current_tool = "brush"

# Create drawing canvas
canvas = pygame.Surface((WIDTH, HEIGHT - TOOLBAR_HEIGHT))
canvas.fill(WHITE)

# Clock
clock = pygame.time.Clock()

# Font
font = pygame.font.SysFont("Arial", 22)

# Mouse drawing variables
drawing = False
start_pos = None
last_pos = None

# Main game loop
running = True

while running:

    # Create a copy for shape preview
    preview = canvas.copy()

    for event in pygame.event.get():

        # Close application
        if event.type == pygame.QUIT:
            running = False

        # Mouse button pressed
        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                mouse_x, mouse_y = event.pos

                # Check if mouse is on toolbar
                if mouse_y < TOOLBAR_HEIGHT:

                    # Select a color
                    for i, color in enumerate(colors):

                        color_rect = pygame.Rect(
                            10 + i * 50, 15, 35, 35
                        )

                        if color_rect.collidepoint(event.pos):
                            current_color = color

                    # Select drawing tool
                    if 420 <= mouse_x < 540:
                        current_tool = "brush"

                    elif 540 <= mouse_x < 660:
                        current_tool = "rectangle"

                    elif 660 <= mouse_x < 780:
                        current_tool = "circle"

                    elif 780 <= mouse_x < 900:
                        current_tool = "eraser"

                else:

                    # Start drawing on canvas
                    drawing = True

                    # Convert screen coordinates to canvas coordinates
                    start_pos = (
                        mouse_x,
                        mouse_y - TOOLBAR_HEIGHT
                    )

                    last_pos = start_pos

        # Mouse button released
        if event.type == pygame.MOUSEBUTTONUP:

            if event.button == 1 and drawing:

                mouse_x, mouse_y = event.pos

                # Keep drawing inside canvas
                mouse_x = max(0, min(WIDTH - 1, mouse_x))
                mouse_y = max(
                    TOOLBAR_HEIGHT,
                    min(HEIGHT - 1, mouse_y)
                )

                end_pos = (
                    mouse_x,
                    mouse_y - TOOLBAR_HEIGHT
                )

                # Draw rectangle
                if current_tool == "rectangle":

                    rect = pygame.Rect(
                        start_pos[0],
                        start_pos[1],
                        end_pos[0] - start_pos[0],
                        end_pos[1] - start_pos[1]
                    )

                    rect.normalize()

                    pygame.draw.rect(
                        canvas, current_color, rect, 3
                    )

                # Draw circle
                elif current_tool == "circle":

                    radius = int(math.dist(start_pos, end_pos))

                    pygame.draw.circle(
                        canvas,
                        current_color,
                        start_pos,
                        radius,
                        3
                    )

                drawing = False
                start_pos = None
                last_pos = None

        # Draw while moving the mouse
        if event.type == pygame.MOUSEMOTION and drawing:

            mouse_x, mouse_y = event.pos

            # Check that mouse is inside canvas
            if mouse_y >= TOOLBAR_HEIGHT:

                current_pos = (
                    mouse_x,
                    mouse_y - TOOLBAR_HEIGHT
                )

                # Freehand brush
                if current_tool == "brush":

                    pygame.draw.line(
                        canvas,
                        current_color,
                        last_pos,
                        current_pos,
                        5
                    )

                    last_pos = current_pos

                # Eraser
                elif current_tool == "eraser":

                    pygame.draw.line(
                        canvas,
                        WHITE,
                        last_pos,
                        current_pos,
                        25
                    )

                    last_pos = current_pos

    # Draw toolbar background
    screen.fill(GRAY)

    # Draw color palette
    for i, color in enumerate(colors):

        color_rect = pygame.Rect(
            10 + i * 50, 15, 35, 35
        )

        pygame.draw.rect(screen, color, color_rect)

        # Highlight selected color
        if color == current_color:
            pygame.draw.rect(
                screen, BLACK, color_rect, 3
            )

    # Draw tool buttons
    tools = ["Brush", "Rectangle", "Circle", "Eraser"]

    for i, tool in enumerate(tools):

        button_rect = pygame.Rect(
            420 + i * 120, 15, 110, 40
        )

        pygame.draw.rect(
            screen,
            WHITE,
            button_rect
        )

        # Show selected tool
        if current_tool == tool.lower():
            pygame.draw.rect(
                screen, BLUE, button_rect, 3
            )

        text = font.render(tool, True, BLACK)

        screen.blit(
            text,
            (button_rect.x + 10, button_rect.y + 8)
        )

    # Show selected color and tool
    info = font.render(
        "Tool: " + current_tool +
        " | Color: " + str(current_color),
        True,
        BLACK
    )

    screen.blit(info, (10, 60))

    # Display canvas
    screen.blit(canvas, (0, TOOLBAR_HEIGHT))

    # Show rectangle or circle preview while dragging
    if drawing and start_pos is not None:

        mouse_x, mouse_y = pygame.mouse.get_pos()

        if mouse_y >= TOOLBAR_HEIGHT:

            current_pos = (
                mouse_x,
                mouse_y - TOOLBAR_HEIGHT
            )

            if current_tool == "rectangle":

                rect = pygame.Rect(
                    start_pos[0],
                    start_pos[1],
                    current_pos[0] - start_pos[0],
                    current_pos[1] - start_pos[1]
                )

                rect.normalize()

                pygame.draw.rect(
                    preview, current_color, rect, 3
                )

            elif current_tool == "circle":

                radius = int(math.dist(start_pos, current_pos))

                pygame.draw.circle(
                    preview,
                    current_color,
                    start_pos,
                    radius,
                    3
                )

            # Display preview
            screen.blit(preview, (0, TOOLBAR_HEIGHT))

    # Update screen
    pygame.display.update()

    # Limit FPS
    clock.tick(60)

# Close pygame
pygame.quit()
sys.exit()
