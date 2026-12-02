import pygame
from game.assets import AssetManager

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK = (17, 27, 43)
BLUE = (25, 95, 165)
YELLOW = (255, 215, 40)

_assets = None

def draw_text(screen, text, font, color, x, y, center=False):
    image = font.render(str(text), True, color)
    rect = image.get_rect()
    rect.center = (x, y) if center else rect.topleft
    if not center:
        rect.topleft = (x, y)
    screen.blit(image, rect)

def draw_button(screen, text, rect, font, mouse_pos):
    color = (35, 145, 75) if rect.collidepoint(mouse_pos) else BLUE
    pygame.draw.rect(screen, (8, 15, 28), rect.move(0, 4), border_radius=10)
    pygame.draw.rect(screen, color, rect, border_radius=10)
    pygame.draw.rect(screen, (150, 210, 255), rect, 2, border_radius=10)
    draw_text(screen, text, font, WHITE, rect.centerx, rect.centery, True)

def background(screen, title):
    screen.fill((35, 115, 65))
    pygame.draw.rect(screen, (50, 55, 64), (80, 0, 340, 700))
    pygame.draw.line(screen, WHITE, (80, 0), (80, 700), 5)
    pygame.draw.line(screen, WHITE, (420, 0), (420, 700), 5)
    for y in range(20, 700, 110):
        pygame.draw.rect(screen, WHITE, (247, y, 6, 48))
    pygame.draw.rect(screen, (12, 25, 45), (18, 18, 464, 664), border_radius=20)
    pygame.draw.rect(screen, (75, 155, 225), (18, 18, 464, 664), 3, border_radius=20)
    draw_text(screen, title, pygame.font.SysFont("Arial", 42, bold=True), YELLOW, 250, 95, True)

def draw_menu(screen, fonts, username):
    background(screen, "RACER GAME")
    title_font, font, small_font = fonts
    draw_text(screen, "Enter your username:", font, WHITE, 250, 170, True)
    name_rect = pygame.Rect(100, 195, 300, 44)
    pygame.draw.rect(screen, (30, 45, 65), name_rect, border_radius=6)
    pygame.draw.rect(screen, WHITE, name_rect, 2, border_radius=6)
    draw_text(screen, username or "Player", font, WHITE, 250, 217, True)
    mouse = pygame.mouse.get_pos()
    buttons = {
        "play": pygame.Rect(150, 275, 200, 48),
        "leaderboard": pygame.Rect(150, 335, 200, 48),
        "settings": pygame.Rect(150, 395, 200, 48),
        "quit": pygame.Rect(150, 455, 200, 48)
    }
    for key, label in [("play", "PLAY"), ("leaderboard", "LEADERBOARD"),
                       ("settings", "SETTINGS"), ("quit", "QUIT")]:
        draw_button(screen, label, buttons[key], font, mouse)
    draw_text(screen, "Arrow keys / A-D to drive", small_font, WHITE, 250, 555, True)
    return buttons

def draw_settings(screen, fonts, settings):
    background(screen, "SETTINGS")
    _, font, small_font = fonts
    mouse = pygame.mouse.get_pos()
    buttons = {
        "sound": pygame.Rect(100, 220, 300, 48),
        "color": pygame.Rect(100, 290, 300, 48),
        "difficulty": pygame.Rect(100, 360, 300, 48),
        "back": pygame.Rect(150, 480, 200, 48)
    }
    draw_button(screen, "Sound: " + ("ON" if settings["sound"] else "OFF"), buttons["sound"], font, mouse)
    draw_button(screen, "Car color: " + settings["car_color"].upper(), buttons["color"], font, mouse)
    draw_button(screen, "Difficulty: " + settings["difficulty"].upper(), buttons["difficulty"], font, mouse)
    draw_button(screen, "BACK", buttons["back"], font, mouse)
    return buttons

def draw_leaderboard(screen, fonts, scores):
    background(screen, "TOP 10")
    _, font, small_font = fonts
    draw_text(screen, "RANK       NAME             SCORE       DISTANCE", small_font, WHITE, 45, 155)
    y = 195
    if not scores:
        draw_text(screen, "No scores saved yet.", font, WHITE, 250, 270, True)
    for rank, entry in enumerate(scores[:10], start=1):
        line = f"{rank:<5} {str(entry.get('name', 'Player'))[:14]:<16} {entry.get('score', 0):<10} {entry.get('distance', 0)} m"
        draw_text(screen, line, small_font, WHITE, 45, y)
        y += 34
    back = pygame.Rect(150, 610, 200, 48)
    draw_button(screen, "BACK", back, font, pygame.mouse.get_pos())
    return {"back": back}

def draw_game_over(screen, fonts, result):
    background(screen, "GAME OVER")
    _, font, small_font = fonts
    draw_text(screen, "Score: " + str(result["score"]), font, WHITE, 250, 225, True)
    draw_text(screen, "Distance: " + str(result["distance"]) + " m", font, WHITE, 250, 275, True)
    draw_text(screen, "Coins: " + str(result["coins"]), font, WHITE, 250, 325, True)
    mouse = pygame.mouse.get_pos()
    buttons = {"retry": pygame.Rect(150, 410, 200, 48), "menu": pygame.Rect(150, 475, 200, 48)}
    draw_button(screen, "RETRY", buttons["retry"], font, mouse)
    draw_button(screen, "MAIN MENU", buttons["menu"], font, mouse)
    return buttons
