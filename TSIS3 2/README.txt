TSIS 3 - RACER GAME (RESTRUCTURED)

PROJECT STRUCTURE
- main.py: starts Pygame and handles screen navigation.
- game/racer.py: player, traffic, coins, obstacles, power-ups and scoring.
- game/assets.py: loads and draws image assets.
- game/audio.py: plays sound effects when sound is enabled.
- game/ui.py: menu, settings, leaderboard and game-over screens.
- game/storage.py: reads/writes JSON settings and top-10 leaderboard.
- assets/images: car, coin, road hazard and power-up PNG images.
- assets/sounds: coin, crash and nitro WAV sounds.
- data: settings.json and leaderboard.json.

INSTALL AND RUN
1. Open Terminal in this folder.
2. Install Pygame: python3 -m pip install pygame
3. Run: python3 main.py

CONTROLS
- LEFT / RIGHT or A / D: move.
- ESC: return to main menu.

GAME FEATURES
- Weighted coins: 1, 2 or 5 points.
- Traffic cars and obstacles: barriers, oil and potholes.
- Difficulty increases as distance and coins increase.
- Nitro, shield and repair power-ups.
- Temporary nitro road strip.
- Score uses collected coins and distance; finishing gives a bonus.
- Top 10 leaderboard saved in JSON.
- Settings saved in JSON: sound, car color and difficulty.

GITHUB
git init
git add .
git commit -m "Restructure TSIS3 racer game and add image assets"
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
