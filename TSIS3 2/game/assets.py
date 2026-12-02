import os
import pygame

ASSET_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "images")

class AssetManager:
    def __init__(self):
        self.images = {}
        names = [
            "player_blue", "player_red", "player_green", "enemy_car", "coin",
            "nitro", "shield", "repair", "barrier", "oil", "pothole",
            "speed_bump", "cone", "road", "tree", "bush", "boost_strip"
        ]
        for name in names:
            path = os.path.join(ASSET_DIR, name + ".png")
            if os.path.exists(path):
                self.images[name] = pygame.image.load(path).convert_alpha()

    def draw(self, screen, name, rect):
        image = self.images.get(name)
        if image:
            scaled = pygame.transform.smoothscale(image, (int(rect[2]), int(rect[3])))
            screen.blit(scaled, (int(rect[0]), int(rect[1])))
        else:
            pygame.draw.rect(screen, (220, 50, 50), rect, border_radius=6)
