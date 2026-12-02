import os
import pygame

class SoundManager:
    def __init__(self, enabled=True):
        self.enabled = enabled
        self.sounds = {}
        folder = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "sounds")
        if pygame.mixer.get_init():
            for name in ["coin", "crash", "nitro"]:
                path = os.path.join(folder, name + ".wav")
                if os.path.exists(path):
                    try:
                        self.sounds[name] = pygame.mixer.Sound(path)
                    except pygame.error:
                        pass

    def play(self, name):
        if self.enabled and name in self.sounds:
            self.sounds[name].play()

    def set_enabled(self, enabled):
        self.enabled = enabled
