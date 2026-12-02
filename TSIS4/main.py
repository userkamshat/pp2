import json
import os
import sys
import pygame

import db
from game import SnakeGame

pygame.init()
WIDTH, HEIGHT = 600, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game - TSIS 4")
clock = pygame.time.Clock()

WHITE = (245, 245, 245)
BLACK = (15, 17, 24)
GREEN = (0, 200, 0)
BLUE = (60, 130, 230)
GRAY = (80, 85, 95)
SETTINGS_FILE = "settings.json"

DEFAULT_SETTINGS = {"snake_color": [0, 200, 0], "grid": True, "sound": False}
COLORS = [
    (0, 200, 0), (30, 144, 255), (255, 215, 0),
    (220, 60, 60), (190, 90, 220), (255, 140, 0)
]


def load_settings():
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
        for key, value in DEFAULT_SETTINGS.items():
            if key not in data:
                data[key] = value
        return data
    except (FileNotFoundError, json.JSONDecodeError):
        return DEFAULT_SETTINGS.copy()


def save_settings(settings):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=4)


settings = load_settings()
font = pygame.font.SysFont("Arial", 25)
small_font = pygame.font.SysFont("Arial", 19)
title_font = pygame.font.SysFont("Arial", 48)


def draw_text(text, y, font_obj=font, color=WHITE):
    image = font_obj.render(text, True, color)
    screen.blit(image, image.get_rect(center=(WIDTH // 2, y)))


def button(text, y, width=250, height=48):
    rect = pygame.Rect(WIDTH // 2 - width // 2, y, width, height)
    pygame.draw.rect(screen, BLUE, rect, border_radius=8)
    label = font.render(text, True, WHITE)
    screen.blit(label, label.get_rect(center=rect.center))
    return rect


def wait_for_click_or_key():
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "back"
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return event.pos
    return None


def username_screen():
    username = ""
    active = True
    while active:
        screen.fill(BLACK)
        draw_text("SNAKE GAME", 150, title_font, GREEN)
        draw_text("Enter username (max 50 characters)", 235)
        pygame.draw.rect(screen, WHITE, (120, 285, 360, 48), 2, border_radius=5)
        value = font.render(username + "|", True, WHITE)
        screen.blit(value, (135, 294))
        draw_text("ENTER - continue     ESC - quit", 390, small_font, GRAY)
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                if event.key == pygame.K_RETURN and username.strip():
                    return username.strip()
                if event.key == pygame.K_BACKSPACE:
                    username = username[:-1]
                elif event.unicode.isprintable() and len(username) < 50:
                    username += event.unicode
        clock.tick(30)


def leaderboard_screen():
    while True:
        screen.fill(BLACK)
        draw_text("TOP 10 LEADERBOARD", 55, title_font)
        try:
            rows = db.get_leaderboard(10)
            if not rows:
                draw_text("No saved scores yet.", 150, font, GRAY)
            else:
                headings = [("Rank", 45), ("Username", 125), ("Score", 330),
                            ("Level", 420), ("Date", 500)]
                for label, x in headings:
                    screen.blit(small_font.render(label, True, GREEN), (x, 115))
                for index, row in enumerate(rows, start=1):
                    date_text = row["played_at"].strftime("%d-%m-%Y")
                    values = [
                        (str(index), 50), (row["username"][:14], 125),
                        (str(row["score"]), 330), (str(row["level_reached"]), 420),
                        (date_text, 490)
                    ]
                    y = 155 + (index - 1) * 32
                    for value, x in values:
                        screen.blit(small_font.render(value, True, WHITE), (x, y))
        except Exception as error:
            draw_text("Database error. Check config.py and PostgreSQL.", 180, small_font, (255, 100, 100))
            draw_text(str(error)[:65], 215, small_font, GRAY)

        back_rect = button("Back", 525)
        pygame.display.flip()
        action = wait_for_click_or_key()
        if action == "back" or (isinstance(action, tuple) and back_rect.collidepoint(action)):
            return
        clock.tick(30)


def settings_screen():
    color_index = COLORS.index(tuple(settings["snake_color"])) if tuple(settings["snake_color"]) in COLORS else 0
    while True:
        screen.fill(BLACK)
        draw_text("SETTINGS", 100, title_font)
        grid_rect = button("Grid: " + ("ON" if settings["grid"] else "OFF"), 205)
        sound_rect = button("Sound: " + ("ON" if settings["sound"] else "OFF"), 275)
        color_rect = button("Snake color: " + str(COLORS[color_index]), 345)
        pygame.draw.rect(screen, COLORS[color_index], (270, 410, 60, 35))
        save_rect = button("Save & Back", 500)
        draw_text("Click options to change them", 155, small_font, GRAY)
        pygame.display.flip()

        action = wait_for_click_or_key()
        if action == "back":
            return
        if isinstance(action, tuple):
            if grid_rect.collidepoint(action):
                settings["grid"] = not settings["grid"]
            elif sound_rect.collidepoint(action):
                settings["sound"] = not settings["sound"]
            elif color_rect.collidepoint(action):
                color_index = (color_index + 1) % len(COLORS)
                settings["snake_color"] = list(COLORS[color_index])
            elif save_rect.collidepoint(action):
                save_settings(settings)
                return
        clock.tick(30)


def game_over_screen(score, level, personal_best):
    while True:
        screen.fill(BLACK)
        draw_text("GAME OVER", 145, title_font, (255, 70, 70))
        draw_text("Final score: " + str(score), 230)
        draw_text("Level reached: " + str(level), 275)
        draw_text("Personal best: " + str(max(score, personal_best)), 320)
        retry_rect = button("Retry", 400)
        menu_rect = button("Main Menu", 465)
        pygame.display.flip()
        action = wait_for_click_or_key()
        if action == "back" or (isinstance(action, tuple) and menu_rect.collidepoint(action)):
            return "menu"
        if isinstance(action, tuple) and retry_rect.collidepoint(action):
            return "retry"
        clock.tick(30)


def main_menu(username):
    while True:
        screen.fill(BLACK)
        draw_text("SNAKE GAME", 115, title_font, GREEN)
        draw_text("Player: " + username, 180, small_font)
        play_rect = button("Play", 235)
        leaderboard_rect = button("Leaderboard", 300)
        settings_rect = button("Settings", 365)
        quit_rect = button("Quit", 430)
        pygame.display.flip()

        action = wait_for_click_or_key()
        if action == "back":
            continue
        if isinstance(action, tuple):
            if play_rect.collidepoint(action):
                return "play"
            if leaderboard_rect.collidepoint(action):
                leaderboard_screen()
            elif settings_rect.collidepoint(action):
                settings_screen()
            elif quit_rect.collidepoint(action):
                return "quit"
        clock.tick(30)


def main():
    try:
        db.initialize_database()
        database_ready = True
    except Exception as error:
        database_ready = False
        print("Database connection failed:", error)
        print("The game can still run, but leaderboard and saving need PostgreSQL.")

    username = username_screen()
    while True:
        choice = main_menu(username)
        if choice == "quit":
            break

        if choice == "play":
            try:
                personal_best = db.get_personal_best(username) if database_ready else 0
            except Exception as error:
                print("Could not load personal best:", error)
                personal_best = 0

            game = SnakeGame(screen, clock, username, settings, personal_best)
            score, level, finished = game.run()

            if not finished:
                continue

            if database_ready:
                try:
                    db.save_result(username, score, level)
                    personal_best = max(personal_best, score)
                except Exception as error:
                    print("Could not save game result:", error)

            result = game_over_screen(score, level, personal_best)
            if result == "retry":
                # Start a fresh game immediately with the updated personal best.
                while result == "retry":
                    game = SnakeGame(screen, clock, username, settings, personal_best)
                    score, level, finished = game.run()
                    if not finished:
                        break
                    if database_ready:
                        try:
                            db.save_result(username, score, level)
                            personal_best = max(personal_best, score)
                        except Exception as error:
                            print("Could not save game result:", error)
                    result = game_over_screen(score, level, personal_best)

    save_settings(settings)
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
