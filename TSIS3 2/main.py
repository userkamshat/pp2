import pygame
import sys

from game.storage import load_settings, save_settings, load_leaderboard, save_score
from game.racer import RacerGame
from game.ui import draw_menu, draw_settings, draw_leaderboard, draw_game_over

pygame.init()
try:
    pygame.mixer.init()
except pygame.error:
    pass

WIDTH, HEIGHT = 500, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TSIS 3 - Racer Game")
clock = pygame.time.Clock()
FPS = 60

title_font = pygame.font.SysFont("Arial", 42, bold=True)
font = pygame.font.SysFont("Arial", 24, bold=True)
small_font = pygame.font.SysFont("Arial", 17)
fonts = (title_font, font, small_font)

settings = load_settings()
screen_name = "menu"
username = ""
game = None
game_result = None
score_saved = False
running = True

def start_game():
    global game, screen_name, score_saved
    game = RacerGame(username.strip() or "Player", settings)
    score_saved = False
    screen_name = "game"

while running:
    mouse_pos = pygame.mouse.get_pos()
    click = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if screen_name == "menu" and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                username = username[:-1]
            elif event.key == pygame.K_RETURN:
                username = username.strip()
            elif event.unicode.isprintable() and len(username) < 15:
                username += event.unicode

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            click = True

        if screen_name == "game" and event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            screen_name = "menu"

    if screen_name == "menu":
        buttons = draw_menu(screen, fonts, username)
        if click:
            if buttons["play"].collidepoint(mouse_pos):
                start_game()
            elif buttons["leaderboard"].collidepoint(mouse_pos):
                screen_name = "leaderboard"
            elif buttons["settings"].collidepoint(mouse_pos):
                screen_name = "settings"
            elif buttons["quit"].collidepoint(mouse_pos):
                running = False

    elif screen_name == "settings":
        buttons = draw_settings(screen, fonts, settings)
        if click:
            if buttons["sound"].collidepoint(mouse_pos):
                settings["sound"] = not settings["sound"]
                save_settings(settings)
            elif buttons["color"].collidepoint(mouse_pos):
                colors = ["blue", "red", "green"]
                index = colors.index(settings["car_color"]) if settings["car_color"] in colors else 0
                settings["car_color"] = colors[(index + 1) % len(colors)]
                save_settings(settings)
            elif buttons["difficulty"].collidepoint(mouse_pos):
                levels = ["easy", "normal", "hard"]
                index = levels.index(settings["difficulty"]) if settings["difficulty"] in levels else 1
                settings["difficulty"] = levels[(index + 1) % len(levels)]
                save_settings(settings)
            elif buttons["back"].collidepoint(mouse_pos):
                screen_name = "menu"

    elif screen_name == "leaderboard":
        buttons = draw_leaderboard(screen, fonts, load_leaderboard())
        if click and buttons["back"].collidepoint(mouse_pos):
            screen_name = "menu"

    elif screen_name == "game":
        game.update()
        game.draw(screen, font, small_font)
        if game.game_over:
            game_result = {"score": game.score, "distance": game.distance, "coins": game.coins}
            if not score_saved:
                save_score(username.strip() or "Player", game.score, game.distance)
                score_saved = True
            screen_name = "game_over"

    elif screen_name == "game_over":
        buttons = draw_game_over(screen, fonts, game_result)
        if click:
            if buttons["retry"].collidepoint(mouse_pos):
                start_game()
            elif buttons["menu"].collidepoint(mouse_pos):
                screen_name = "menu"

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()
