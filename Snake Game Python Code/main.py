"""
SNAKE PASS: JUNGLE ADVENTURE
Architecture: Pure Python Standard Library Engine (Zero Dependencies / Python 3.14 Native)
Visuals: Stylized Cartoon Vectors, Layered Coral-Patterned Snake, Animated Eyes & Foliage
"""

import os
import json
import math
import random
import tkinter as tk
from typing import List, Tuple, Dict, Any, Optional

# ==========================================
# CONFIGURATION & JUNGLE DESIGN MATRIX
# ==========================================
WINDOW_WIDTH = 450
WINDOW_HEIGHT = 800
GRID_SIZE = 25
TARGET_FPS = 60
SAVE_FILE = "snake_pass_save.json"

JUNGLE_THEME = {
    "sky_top": "#4da2e3",         # Bright tropical sky
    "sky_bottom": "#a1db58",      # Soft misty jungle floor background
    "grass_dark": "#1e4d2b",      # Deep foliage shades
    "grass_light": "#2d7a3e",     # Vibrant tropical leaves
    "wood_dark": "#5c3a21",       # Tribal temple stone / wood accents
    "wood_light": "#8b5a2b",      # Text buttons
    "snake_orange": "#ff6600",    # Core Coral Snake primary color
    "snake_yellow": "#ffcc00",    # Structural band pattern 1
    "snake_black": "#222222",     # Structural band pattern 2
    "berry_red": "#ff2244",       # Normal juicy fruit
    "berry_gold": "#ffaa00",      # Super rare golden nectar
    "text_title": "#ffd000",      # Golden sun text drop-shadows
    "text_body": "#ffffff"
}

# ==========================================
# PERSISTENT STORAGE
# ==========================================
class ProfileStorage:
    def __init__(self):
        self.data = {"high_score": 0, "coins": 0, "games_played": 0}
        self.load()

    def load(self):
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE, 'r') as f:
                    self.data.update(json.load(f))
            except Exception:
                pass

    def save(self):
        try:
            with open(SAVE_FILE, 'w') as f:
                json.dump(self.data, f, indent=4)
        except Exception as e:
            print(f"[SAVE ERROR] {e}")

storage = ProfileStorage()

# ==========================================
# CORE SIMULATION CALCULATOR
# ==========================================
class LogicEngine:
    def __init__(self, grid_w: int, grid_h: int):
        self.grid_w = grid_w
        self.grid_h = grid_h
        self.reset()

    def reset(self):
        mid_y = self.grid_h // 2
        self.body: List[Tuple[int, int]] = [(6, mid_y), (5, mid_y), (4, mid_y)]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.food_pos = (0, 0)
        self.food_type = "normal"
        self.obstacles: List[Tuple[int, int]] = []
        self.score = 0
        self.is_alive = True
        self.spawn_food()

    def generate_obstacles(self, level: int):
        self.obstacles.clear()
        if level >= 2:
            cx, cy = self.grid_w // 2, self.grid_h // 2
            # Generates ruins/totem block obstacles
            for i in range(-2, 3):
                if level % 2 == 0:
                    self.obstacles.append((cx + i, cy))
                else:
                    self.obstacles.append((cx, cy + i))

    def set_direction(self, dx: int, dy: int):
        if (dx * -1, dy * -1) != self.direction:
            self.next_direction = (dx, dy)

    def spawn_food(self):
        while True:
            pos = (random.randint(2, self.grid_w - 3), random.randint(5, self.grid_h - 3))
            if pos not in self.body and pos not in self.obstacles:
                self.food_pos = pos
                self.food_type = "golden" if random.random() < 0.15 else "normal"
                break

    def step(self) -> Tuple[bool, Optional[str]]:
        if not self.is_alive:
            return False, None

        self.direction = self.next_direction
        hx, hy = self.body[0]
        dx, dy = self.direction
        new_head = (hx + dx, hy + dy)

        if not (0 <= new_head[0] < self.grid_w and 0 <= new_head[1] < self.grid_h):
            self.is_alive = False
            return False, "death"

        if new_head in self.body[:-1] or new_head in self.obstacles:
            self.is_alive = False
            return False, "death"

        self.body.insert(0, new_head)

        if new_head == self.food_pos:
            consumed = self.food_type
            if consumed == "golden":
                self.score += 50
                storage.data["coins"] += 5
            else:
                self.score += 10
                storage.data["coins"] += 1
            self.spawn_food()
            return True, consumed
        else:
            self.body.pop()
            return True, None

# ==========================================
# ADVANCED RENDERING CANVAS INTERFACE
# ==========================================
class SnakePassApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("SNAKE PASS: JUNGLE WORLD")
        self.root.resizable(False, False)
        
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        pos_x = (screen_w // 2) - (WINDOW_WIDTH // 2)
        pos_y = (screen_h // 2) - (WINDOW_HEIGHT // 2)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{pos_x}+{pos_y}")

        self.canvas = tk.Canvas(
            self.root, width=WINDOW_WIDTH, height=WINDOW_HEIGHT,
            highlightthickness=0
        )
        self.canvas.pack()

        self.grid_w = WINDOW_WIDTH // GRID_SIZE
        self.grid_h = WINDOW_HEIGHT // GRID_SIZE

        self.engine = LogicEngine(self.grid_w, self.grid_h)
        self.state = "MENU"
        self.current_level = 1
        self.leaves = []
        self.time_elapsed = 0.0
        
        # Pre-populate backdrop drifting visual elements
        for _ in range(12):
            self.leaves.append({
                'x': random.randint(0, WINDOW_WIDTH),
                'y': random.randint(0, WINDOW_HEIGHT),
                'speed': random.uniform(0.5, 1.8),
                'size': random.randint(10, 22),
                'sway': random.uniform(0.02, 0.05),
                'phase': random.uniform(0, 10)
            })

        self.root.bind("<KeyPress>", self.handle_input)
        self.canvas.bind("<Button-1>", self.handle_mouse)
        
        self.game_loop()
        self.graphics_loop()

    def run(self):
        self.root.mainloop()

    def start_game(self):
        self.current_level = 1
        self.engine.reset()
        self.engine.generate_obstacles(self.current_level)
        self.state = "PLAYING"
        self.tick_rate = 150

    def handle_input(self, event: tk.Event):
        key = event.keysym.lower()
        if self.state == "MENU" and key == "return":
            self.start_game()
        elif self.state == "GAME_OVER" and key == "return":
            self.state = "MENU"
        elif self.state == "PLAYING":
            if key in ["up", "w"]:    self.engine.set_direction(0, -1)
            elif key in ["down", "s"]:  self.engine.set_direction(0, 1)
            elif key in ["left", "a"]:  self.engine.set_direction(-1, 0)
            elif key in ["right", "d"]: self.engine.set_direction(1, 0)

    def handle_mouse(self, event: tk.Event):
        if self.state == "MENU":
            # Check if start button bounds clicked safely
            if WINDOW_WIDTH//2 - 120 <= event.x <= WINDOW_WIDTH//2 + 120 and 420 <= event.y <= 480:
                self.start_game()
        elif self.state == "GAME_OVER":
            self.state = "MENU"
        elif self.state == "PLAYING":
            dx = event.x - (WINDOW_WIDTH / 2)
            dy = event.y - (WINDOW_HEIGHT / 2)
            if abs(dx) > abs(dy):
                self.engine.set_direction(1 if dx > 0 else -1, 0)
            else:
                self.engine.set_direction(0, 1 if dy > 0 else -1)

    def game_loop(self) -> None:
        if self.state == "PLAYING":
            alive, event = self.engine.step()
            if event in ["normal", "golden"]:
                next_lvl = (self.engine.score // 100) + 1
                if next_lvl != self.current_level:
                    self.current_level = next_lvl
                    self.engine.generate_obstacles(self.current_level)
                    self.tick_rate = max(60, 150 - (self.current_level * 10))
            elif event == "death":
                self.state = "GAME_OVER"
                if self.engine.score > storage.data["high_score"]:
                    storage.data["high_score"] = self.engine.score
                storage.data["games_played"] += 1
                storage.save()

        self.root.after(self.tick_rate if self.state == "PLAYING" else 150, self.game_loop)

    def graphics_loop(self) -> None:
        self.time_elapsed += 0.05
        self.render_jungle()
        self.root.after(1000 // TARGET_FPS, self.graphics_loop)

    def render_jungle(self):
        self.canvas.delete("all")
        t = JUNGLE_THEME

        # 1. Background Sky-to-Forest Horizon Gradient Simulation
        for i in range(0, WINDOW_HEIGHT, 8):
            ratio = i / WINDOW_HEIGHT
            r = int(int(t["sky_top"][1:3], 16) * (1 - ratio) + int(t["sky_bottom"][1:3], 16) * ratio)
            g = int(int(t["sky_top"][3:5], 16) * (1 - ratio) + int(t["sky_bottom"][3:5], 16) * ratio)
            b = int(int(t["sky_top"][5:7], 16) * (1 - ratio) + int(t["sky_bottom"][5:7], 16) * ratio)
            hex_color = f"#{r:02x}{g:02x}{b:02x}"
            self.canvas.create_rectangle(0, i, WINDOW_WIDTH, i + 8, fill=hex_color, outline="")

        # 2. Draw Dynamic Floating Tropical Leaf Sprites
        for leaf in self.leaves:
            leaf['y'] += leaf['speed']
            leaf['phase'] += leaf['sway']
            cx = leaf['x'] + math.sin(leaf['phase']) * 15
            if leaf['y'] > WINDOW_HEIGHT:
                leaf['y'] = -20
                leaf['x'] = random.randint(0, WINDOW_WIDTH)
            
            # Vector drawing stylized teardrop foliage outline
            self.canvas.create_oval(
                cx, leaf['y'], cx + leaf['size'], leaf['y'] + leaf['size'] * 1.4,
                fill=t["grass_dark"], outline=t["grass_light"], width=1
            )

        # 3. Dynamic Screen State Viewport Allocation
        if self.state == "MENU":
            # Playful structural cartoon title headers
            bounce = math.sin(self.time_elapsed) * 5
            self.canvas.create_text(
                WINDOW_WIDTH // 2 + 3, 230 + bounce + 3,
                text="Snake Pass", fill=t["wood_dark"], font=("Impact", 50)
            )
            self.canvas.create_text(
                WINDOW_WIDTH // 2, 230 + bounce,
                text="Snake Pass", fill=t["text_title"], font=("Impact", 50)
            )
            
            # Textured Wooden Signpost Button
            self.canvas.create_rectangle(
                WINDOW_WIDTH//2 - 120, 420, WINDOW_WIDTH//2 + 120, 480,
                fill=t["wood_light"], outline=t["wood_dark"], width=4
            )
            self.canvas.create_text(
                WINDOW_WIDTH // 2, 450,
                text="PLAY ADVENTURE", fill=t["text_body"], font=("Arial", 16, "bold")
            )
            
            # Global Player Milestones Stats Banner
            self.canvas.create_text(
                WINDOW_WIDTH // 2, 560,
                text=f"BEST RECORD: {storage.data['high_score']} PTS",
                fill=t["grass_dark"], font=("Arial", 14, "bold")
            )

        elif self.state in ["PLAYING", "GAME_OVER"]:
            # Draw Ancient Mossy Temple Pillars (Obstacles)
            for ox, oy in self.engine.obstacles:
                rx, ry = ox * GRID_SIZE, oy * GRID_SIZE
                self.canvas.create_rectangle(
                    rx, ry, rx + GRID_SIZE, ry + GRID_SIZE,
                    fill="#6e7f80", outline="#4d5d5e", width=2
                )
                self.canvas.create_rectangle(rx + 4, ry + 4, rx + GRID_SIZE - 4, ry + GRID_SIZE - 4, fill=t["grass_dark"], outline="")

            # Draw Glossy Fruit Targets (Berry Entities)
            fx, fy = self.engine.food_pos
            cx, cy = fx * GRID_SIZE + GRID_SIZE // 2, fy * GRID_SIZE + GRID_SIZE // 2
            f_color = t["berry_gold"] if self.engine.food_type == "golden" else t["berry_red"]
            
            # Berry Body & Leaf Vectors
            self.canvas.create_oval(cx - 3, cy - 12, cx + 5, cy - 7, fill=t["grass_light"], outline="")
            self.canvas.create_oval(cx - 10, cy - 8, cx + 10, cy + 10, fill=f_color, outline="#800020", width=1)
            # Gloss highlight mark
            self.canvas.create_oval(cx - 5, cy - 4, cx - 1, cy, fill="#ffffff", outline="")

            # Draw Layered Coral Snake Body Model Frame
            for idx, (bx, by) in enumerate(reversed(self.engine.body)):
                # Flip calculations index to evaluate tail positions gracefully
                true_idx = len(self.engine.body) - 1 - idx
                rx, ry = bx * GRID_SIZE + GRID_SIZE // 2, by * GRID_SIZE + GRID_SIZE // 2
                rad = (GRID_SIZE // 2) + 2
                
                if true_idx == 0:
                    # Head Node Container Layer
                    self.canvas.create_oval(rx - rad, ry - rad, rx + rad, ry + rad, fill=t["snake_orange"], outline=t["snake_black"], width=2)
                    
                    # Expressive Cartoon Googly Eyes tracking movement orientation
                    eye_size = 7
                    pupil_size = 3
                    dx, dy = self.engine.direction
                    
                    # Left Eye & Pupil placement vectors
                    lex, ley = rx - 5 + dx * 2, ry - 5 + dy * 2
                    self.canvas.create_oval(rx - 9, ry - 9, rx - 2, ry - 2, fill="#ffffff", outline="#000000")
                    self.canvas.create_oval(lex - pupil_size, ley - pupil_size, lex + pupil_size, ley + pupil_size, fill="#000000")
                    
                    # Right Eye & Pupil placement vectors
                    rex, rey = rx + 5 + dx * 2, ry - 5 + dy * 2
                    self.canvas.create_oval(rx + 2, ry - 9, rx + 9, ry - 2, fill="#ffffff", outline="#000000")
                    self.canvas.create_oval(rex - pupil_size, rey - pupil_size, rex + pupil_size, rey + pupil_size, fill="#000000")
                else:
                    # Alternating Coral Snake Color Stripe Patterns (Orange, Yellow, Black)
                    if true_idx % 3 == 0:
                        seg_color = t["snake_yellow"]
                    elif true_idx % 3 == 1:
                        seg_color = t["snake_black"]
                    else:
                        seg_color = t["snake_orange"]
                    
                    # Scale body down smoothly down to tail tip coordinates
                    size_mod = max(4, rad - (true_idx // 4))
                    self.canvas.create_oval(rx - size_mod, ry - size_mod, rx + size_mod, ry + size_mod, fill=seg_color, outline=t["snake_black"], width=1)

            # 4. Upper Wood Hud Interface Panel
            self.canvas.create_rectangle(0, 0, WINDOW_WIDTH, 65, fill=t["wood_dark"], outline="")
            self.canvas.create_text(70, 32, text=f"SCORE: {self.engine.score}", fill=t["text_body"], font=("Arial", 14, "bold"))
            self.canvas.create_text(WINDOW_WIDTH - 80, 32, text=f"LEVEL: {self.current_level}", fill=t["text_title"], font=("Arial", 14, "bold"))

            if self.state == "GAME_OVER":
                # Semitransparent darkened veil layer overlay
                self.canvas.create_rectangle(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT, fill="#000000", stipple="gray50")
                self.canvas.create_text(WINDOW_WIDTH // 2, 360, text="GAME OVER", fill="#ff2244", font=("Impact", 44))
                self.canvas.create_text(WINDOW_WIDTH // 2, 420, text="TAP TO RETRY ADVENTURE", fill=t["text_body"], font=("Arial", 12, "bold"))

if __name__ == "__main__":
    app = SnakePassApp()
    app.run()