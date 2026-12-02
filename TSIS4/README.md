# TSIS 4 - Snake Game

## Features
- Username entry on the main menu
- PostgreSQL player and game-session tables
- Automatic score saving after Game Over
- Top 10 leaderboard and personal best
- Weighted normal food, disappearing food, and poison food
- Speed boost, slow motion, and one-use shield power-ups
- Random obstacles beginning at Level 3
- JSON settings for snake color, grid, and sound preference
- Main menu, gameplay, Game Over, leaderboard, and settings screens

## 1. Requirements
Python 3.9+ and PostgreSQL.

Install packages:
```bash
python3 -m pip install pygame psycopg2-binary
```

## 2. Database setup
Create a database named `snake_game` in pgAdmin, or change `database` in `config.py` to your existing database.

Open `config.py` and set your PostgreSQL password:
```python
"password": "YOUR_POSTGRES_PASSWORD"
```

The game creates `players` and `game_sessions` automatically on startup.
You can also run `schema.sql` in pgAdmin Query Tool.

## 3. Run
Open Terminal in this folder and run:
```bash
python3 main.py
```

## Controls
- Arrow keys: move
- Escape during game: return to menu (the interrupted run is not saved)
- Type username on the first screen and press Enter

## Notes
- The `sound` preference is saved in `settings.json`; this version does not require external sound assets.
- Power-ups appear randomly and disappear after 8 seconds.
- Speed boost and slow motion last 5 seconds.
- Shield absorbs one wall, obstacle, or self-collision.
- Obstacles are regenerated on each level-up from Level 3 onward.
