
import pygame

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK = (25, 25, 35)
GRAY = (100, 100, 100)
YELLOW = (255, 220, 0)


def draw_text(screen, text, font, color, x, y, center=False):
    image = font.render(str(text), True, color)
    rect = image.get_rect()

    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)

    screen.blit(image, rect)


def draw_button(screen, text, rect, font, mouse_pos):
    if rect.collidepoint(mouse_pos):
        color = (90, 130, 180)
    else:
        color = (55, 85, 125)

    pygame.draw.rect(screen, color, rect, border_radius=8)
    pygame.draw.rect(screen, WHITE, rect, 2, border_radius=8)

    draw_text(
        screen, text, font, WHITE,
        rect.centerx, rect.centery, True
    )


def draw_menu(screen, fonts, username):
    screen.fill(DARK)

    title_font, font, small_font = fonts

    draw_text(screen, "RACER GAME", title_font,
              YELLOW, 250, 105, True)

    draw_text(screen, "Enter your username:",
              font, WHITE, 250, 190, True)

    name_rect = pygame.Rect(100, 220, 300, 45)

    pygame.draw.rect(screen, WHITE, name_rect, 2, border_radius=5)

    shown_name = username if username else "Player"

    draw_text(screen, shown_name, font,
              WHITE, 250, 242, True)

    mouse = pygame.mouse.get_pos()

    buttons = {
        "play": pygame.Rect(150, 300, 200, 48),
        "leaderboard": pygame.Rect(150, 360, 200, 48),
        "settings": pygame.Rect(150, 420, 200, 48),
        "quit": pygame.Rect(150, 480, 200, 48)
    }

    draw_button(screen, "PLAY", buttons["play"], font, mouse)
    draw_button(screen, "LEADERBOARD", buttons["leaderboard"], font, mouse)
    draw_button(screen, "SETTINGS", buttons["settings"], font, mouse)
    draw_button(screen, "QUIT", buttons["quit"], font, mouse)

    draw_text(screen, "Type your name, then click Play",
              small_font, WHITE, 250, 565, True)

    return buttons


def draw_settings(screen, fonts, settings):
    screen.fill(DARK)

    title_font, font, small_font = fonts

    draw_text(screen, "SETTINGS", title_font,
              YELLOW, 250, 110, True)

    mouse = pygame.mouse.get_pos()

    buttons = {
        "sound": pygame.Rect(100, 220, 300, 48),
        "color": pygame.Rect(100, 290, 300, 48),
        "difficulty": pygame.Rect(100, 360, 300, 48),
        "back": pygame.Rect(150, 480, 200, 48)
    }

    draw_button(
        screen,
        "Sound: " + ("ON" if settings["sound"] else "OFF"),
        buttons["sound"], font, mouse
    )

    draw_button(
        screen,
        "Car color: " + settings["car_color"].upper(),
        buttons["color"], font, mouse
    )

    draw_button(
        screen,
        "Difficulty: " + settings["difficulty"].upper(),
        buttons["difficulty"], font, mouse
    )

    draw_button(screen, "BACK", buttons["back"], font, mouse)

    draw_text(screen, "Click an option to change it",
              small_font, WHITE, 250, 555, True)

    return buttons


def draw_leaderboard(screen, fonts, scores):
    screen.fill(DARK)

    title_font, font, small_font = fonts

    draw_text(screen, "TOP 10 LEADERBOARD",
              title_font, YELLOW, 250, 75, True)

    draw_text(
        screen,
        "RANK       NAME                 SCORE       DISTANCE",
        small_font, WHITE, 35, 145
    )

    y = 185

    if not scores:
        draw_text(screen, "No scores saved yet.",
                  font, WHITE, 250, 260, True)

    for rank, entry in enumerate(scores[:10], start=1):

        name = str(entry.get("name", "Player"))[:15]
        score = entry.get("score", 0)
        distance = entry.get("distance", 0)

        line = f"{rank:<5} {name:<19} {score:<12} {distance} m"

        draw_text(screen, line, small_font, WHITE, 38, y)

        y += 35

    back_rect = pygame.Rect(150, 610, 200, 48)

    draw_button(
        screen, "BACK", back_rect,
        font, pygame.mouse.get_pos()
    )

    return {"back": back_rect}


def draw_game_over(screen, fonts, result):
    screen.fill(DARK)

    title_font, font, small_font = fonts

    draw_text(screen, "GAME OVER",
              title_font, YELLOW, 250, 130, True)

    draw_text(
        screen,
        "Score: " + str(result["score"]),
        font, WHITE, 250, 230, True
    )

    draw_text(
        screen,
        "Distance: " + str(result["distance"]) + " m",
        font, WHITE, 250, 275, True
    )

    draw_text(
        screen,
        "Coins: " + str(result["coins"]),
        font, WHITE, 250, 320, True
    )

    mouse = pygame.mouse.get_pos()

    buttons = {
        "retry": pygame.Rect(150, 410, 200, 48),
        "menu": pygame.Rect(150, 475, 200, 48)
    }

    draw_button(screen, "RETRY", buttons["retry"], font, mouse)
    draw_button(screen, "MAIN MENU", buttons["menu"], font, mouse)

    return buttons
