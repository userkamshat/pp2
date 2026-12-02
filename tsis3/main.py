
import pygame
import sys

from persistence import (
    load_settings,
    save_settings,
    load_leaderboard,
    save_score
)

from racer import RacerGame

from ui import (
    draw_menu,
    draw_settings,
    draw_leaderboard,
    draw_game_over
)

# ==================================
# INITIALIZATION
# ==================================

pygame.init()

WIDTH = 500
HEIGHT = 700

screen = pygame.display.set_mode((WIDTH, HEIGHT))

pygame.display.set_caption("TSIS 3 - Racer Game")

clock = pygame.time.Clock()
FPS = 60

# Fonts
title_font = pygame.font.SysFont("Arial", 42, bold=True)
font = pygame.font.SysFont("Arial", 24)
small_font = pygame.font.SysFont("Arial", 17)

fonts = (title_font, font, small_font)

# ==================================
# LOAD SAVED DATA
# ==================================

settings = load_settings()
leaderboard = load_leaderboard()

# ==================================
# GAME VARIABLES
# ==================================

screen_name = "menu"

username = ""

game = None
game_result = None

score_saved = False

running = True


# ==================================
# START NEW GAME
# ==================================

def start_game():

    global game
    global screen_name
    global score_saved

    game = RacerGame(username.strip() or "Player", settings)

    score_saved = False

    screen_name = "game"


# ==================================
# MAIN LOOP
# ==================================

while running:

    mouse_pos = pygame.mouse.get_pos()

    click = False

    # Handle events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

        # Username input
        if screen_name == "menu":

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_BACKSPACE:

                    username = username[:-1]

                elif event.key == pygame.K_RETURN:

                    username = username.strip()

                elif event.unicode.isprintable() and len(username) < 15:

                    username += event.unicode

        # Mouse click
        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:
                click = True

        # Return to menu
        if screen_name == "game" and event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:

                screen_name = "menu"

    # ==================================
    # MAIN MENU
    # ==================================

    if screen_name == "menu":

        buttons = draw_menu(
            screen,
            fonts,
            username
        )

        if click:

            if buttons["play"].collidepoint(mouse_pos):

                start_game()

            elif buttons["leaderboard"].collidepoint(mouse_pos):

                screen_name = "leaderboard"

            elif buttons["settings"].collidepoint(mouse_pos):

                screen_name = "settings"

            elif buttons["quit"].collidepoint(mouse_pos):

                running = False

    # ==================================
    # SETTINGS
    # ==================================

    elif screen_name == "settings":

        buttons = draw_settings(
            screen,
            fonts,
            settings
        )

        if click:

            # Toggle sound
            if buttons["sound"].collidepoint(mouse_pos):

                settings["sound"] = not settings["sound"]

                save_settings(settings)

            # Change car color
            elif buttons["color"].collidepoint(mouse_pos):

                colors = [
                    "blue",
                    "red",
                    "green",
                    "yellow"
                ]

                index = colors.index(
                    settings["car_color"]
                ) if settings["car_color"] in colors else 0

                settings["car_color"] = colors[
                    (index + 1) % len(colors)
                ]

                save_settings(settings)

            # Change difficulty
            elif buttons["difficulty"].collidepoint(mouse_pos):

                levels = [
                    "easy",
                    "normal",
                    "hard"
                ]

                index = levels.index(
                    settings["difficulty"]
                ) if settings["difficulty"] in levels else 1

                settings["difficulty"] = levels[
                    (index + 1) % len(levels)
                ]

                save_settings(settings)

            # Back to menu
            elif buttons["back"].collidepoint(mouse_pos):

                screen_name = "menu"

    # ==================================
    # LEADERBOARD
    # ==================================

    elif screen_name == "leaderboard":

        buttons = draw_leaderboard(
            screen,
            fonts,
            load_leaderboard()
        )

        if click:

            if buttons["back"].collidepoint(mouse_pos):

                screen_name = "menu"

    # ==================================
    # GAME
    # ==================================

    elif screen_name == "game":

        game.update()

        game.draw(
            screen,
            font,
            small_font
        )

        # Check if game is over
        if game.game_over:

            game_result = {
                "score": game.score,
                "distance": game.distance,
                "coins": game.coins
            }

            # Save score only once
            if not score_saved:

                save_score(
                    username.strip() or "Player",
                    game.score,
                    game.distance
                )

                score_saved = True

            screen_name = "game_over"

    # ==================================
    # GAME OVER
    # ==================================

    elif screen_name == "game_over":

        buttons = draw_game_over(
            screen,
            fonts,
            game_result
        )

        if click:

            # Restart
            if buttons["retry"].collidepoint(mouse_pos):

                start_game()

            # Return to main menu
            elif buttons["menu"].collidepoint(mouse_pos):

                screen_name = "menu"

    # Update screen
    pygame.display.flip()

    clock.tick(FPS)


# ==================================
# CLOSE GAME
# ==================================

pygame.quit()

sys.exit()
