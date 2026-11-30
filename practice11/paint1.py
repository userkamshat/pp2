
import pygame
import math

pygame.init()

# Window settings
WIDTH = 1200
HEIGHT = 750
TOOLBAR_HEIGHT = 120

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Paint Application")

clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 18)

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 180, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 140, 0)
PURPLE = (160, 32, 240)
PINK = (255, 105, 180)
GRAY = (200, 200, 200)

# Available colors
colors = [BLACK, RED, GREEN, BLUE, YELLOW, ORANGE, PURPLE, PINK]
current_color = BLACK

# Available tools
tools = [
    "brush",
    "rectangle",
    "circle",
    "square",
    "right triangle",
    "equilateral triangle",
    "rhombus",
    "eraser"
]

current_tool = "brush"

# Create toolbar buttons
tool_buttons = []

for i, tool in enumerate(tools):
    button = pygame.Rect(350 + i * 105, 15, 100, 40)
    tool_buttons.append((button, tool))

# Create color buttons
color_buttons = []

for i, color in enumerate(colors):
    button = pygame.Rect(15 + i * 40, 15, 30, 30)
    color_buttons.append((button, color))

# Create white drawing area
canvas = pygame.Surface((WIDTH, HEIGHT - TOOLBAR_HEIGHT))
canvas.fill(WHITE)

drawing = False
start_pos = None
last_pos = None


# Function to draw shapes
def draw_shape(surface, tool, start, end, color):

    x1, y1 = start
    x2, y2 = end

    # Rectangle
    if tool == "rectangle":
        rect = pygame.Rect(x1, y1, x2 - x1, y2 - y1)
        rect.normalize()
        pygame.draw.rect(surface, color, rect, 3)

    # Circle
    elif tool == "circle":
        radius = int(math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2))
        pygame.draw.circle(surface, color, (x1, y1), radius, 3)

    # Square
    elif tool == "square":
        dx = x2 - x1
        dy = y2 - y1

        # Use the larger distance to make equal sides
        side = max(abs(dx), abs(dy))

        if dx >= 0:
            new_x = x1 + side
        else:
            new_x = x1 - side

        if dy >= 0:
            new_y = y1 + side
        else:
            new_y = y1 - side

        square = pygame.Rect(x1, y1, new_x - x1, new_y - y1)
        square.normalize()
        pygame.draw.rect(surface, color, square, 3)

    # Right triangle
    elif tool == "right triangle":
        points = [
            (x1, y1),
            (x2, y1),
            (x2, y2)
        ]
        pygame.draw.polygon(surface, color, points, 3)

    # Equilateral triangle
    elif tool == "equilateral triangle":
        left = min(x1, x2)
        right = max(x1, x2)
        top = min(y1, y2)
        bottom = max(y1, y2)

        # Calculate triangle dimensions
        width = right - left
        height = width * math.sqrt(3) / 2

        # Keep the triangle inside the selected area
        if height > bottom - top:
            height = bottom - top
            width = height * 2 / math.sqrt(3)

        center_x = (left + right) // 2

        points = [
            (center_x, int(top)),
            (int(center_x - width / 2), int(top + height)),
            (int(center_x + width / 2), int(top + height))
        ]

        pygame.draw.polygon(surface, color, points, 3)

    # Rhombus
    elif tool == "rhombus":
        center_x = (x1 + x2) // 2
        center_y = (y1 + y2) // 2

        points = [
            (center_x, y1),  # Top
            (x2, center_y),  # Right
            (center_x, y2),  # Bottom
            (x1, center_y)   # Left
        ]

        pygame.draw.polygon(surface, color, points, 3)


# Main program loop
running = True

while running:

    for event in pygame.event.get():

        # Close the program
        if event.type == pygame.QUIT:
            running = False

        # Mouse button pressed
        elif event.type == pygame.MOUSEBUTTONDOWN:

            mouse_x, mouse_y = event.pos

            # Check color selection
            for button, color in color_buttons:
                if button.collidepoint(event.pos):
                    current_color = color

            # Check tool selection
            for button, tool in tool_buttons:
                if button.collidepoint(event.pos):
                    current_tool = tool

            # Start drawing only on the canvas
            if mouse_y >= TOOLBAR_HEIGHT:
                drawing = True

                # Convert screen coordinates to canvas coordinates
                start_pos = (mouse_x, mouse_y - TOOLBAR_HEIGHT)
                last_pos = start_pos

        # Mouse movement
        elif event.type == pygame.MOUSEMOTION and drawing:

            mouse_x, mouse_y = event.pos

            if mouse_y >= TOOLBAR_HEIGHT:

                current_pos = (mouse_x, mouse_y - TOOLBAR_HEIGHT)

                # Brush draws continuously
                if current_tool == "brush":
                    pygame.draw.line(
                        canvas, current_color,
                        last_pos, current_pos, 5
                    )

                # Eraser draws with white color
                elif current_tool == "eraser":
                    pygame.draw.line(
                        canvas, WHITE,
                        last_pos, current_pos, 20
                    )

                last_pos = current_pos

        # Mouse button released
        elif event.type == pygame.MOUSEBUTTONUP and drawing:

            mouse_x, mouse_y = event.pos

            end_pos = (
                mouse_x,
                max(0, min(mouse_y - TOOLBAR_HEIGHT, HEIGHT - TOOLBAR_HEIGHT))
            )

            # Draw selected shape
            if current_tool not in ["brush", "eraser"]:
                draw_shape(
                    canvas,
                    current_tool,
                    start_pos,
                    end_pos,
                    current_color
                )

            drawing = False
            start_pos = None
            last_pos = None

    # Draw toolbar background
    screen.fill(GRAY)

    # Draw color buttons
    for button, color in color_buttons:
        pygame.draw.rect(screen, color, button)

        # Highlight selected color
        if color == current_color:
            pygame.draw.rect(screen, BLACK, button, 3)

    # Draw tool buttons
    for button, tool in tool_buttons:
        pygame.draw.rect(screen, WHITE, button)

        if tool == current_tool:
            pygame.draw.rect(screen, BLUE, button, 3)
        else:
            pygame.draw.rect(screen, BLACK, button, 1)

        text = font.render(tool, True, BLACK)
        screen.blit(text, (button.x + 5, button.y + 12))

    # Show current tool
    info = font.render(
        "Current tool: " + current_tool,
        True,
        BLACK
    )
    screen.blit(info, (15, 70))

    # Show drawing area
    screen.blit(canvas, (0, TOOLBAR_HEIGHT))

    # Update display
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
