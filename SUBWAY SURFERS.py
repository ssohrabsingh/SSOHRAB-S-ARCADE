from ursina import *
import random
import os

# Initialize 3D Engine
app = Ursina()

# Window Setup
window.title = "Ultimate 3D Subway Surfers Clone"
window.borderless = False
window.fullscreen = False
window.exit_button.visible = False
window.fps_counter.enabled = False

# --- CONFIGURATIONS & PERSISTENT STORAGE ---
LANE_WIDTH = 3
LANES = [-LANE_WIDTH, 0, LANE_WIDTH]
SAVE_FILE = "subway_save.txt"

def load_data():
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r") as f:
                lines = f.read().splitlines()
                return int(lines[0]), int(lines[1])
        except:
            return 0, 0
    return 0, 0

def save_data(hi_score, wallet):
    with open(SAVE_FILE, "w") as f:
        f.write(f"{hi_score}\n{wallet}")

high_score, total_coins = load_data()

# --- INITIAL GAME VARIABLES ---
game_speed = 18.0
score = 0
session_coins = 0
game_over = False
spawn_timer = 0.0

# Arrays to keep track of active game elements
tracks = []
scenery = []
obstacles = []
coins = []

# --- AUDIO TRIGGERS ---
# Uses built-in engine generic sound synthesizers to remove external asset dependencies
jump_sound = Audio('bounce', autoplay=False, loop=False, volume=0.5)
coin_sound = Audio('coin', autoplay=False, loop=False, volume=0.4)
crash_sound = Audio('laser', autoplay=False, loop=False, volume=0.6)

# --- CAMERA CONFIGURATION ---
camera.position = (0, 5.5, -12.5)
camera.rotation_x = 16

# --- ENVIRONMENT SCENERY BUILDER ---
# Track floor panels
for i in range(4):
    t = Entity(model='cube', color=color.dark_gray, scale=(10, 0.1, 40), position=(0, 0, i * 40), texture='white_cube')
    tracks.append(t)

# Decorative side-scrolling buildings/walls to enhance the perception of speed
for i in range(8):
    # Left Side Buildings
    b_left = Entity(model='cube', color=color.hsv(random.randint(0,360), 0.5, 0.4), scale=(5, random.randint(10, 25), 15), position=(-10, 0, i * 20))
    # Right Side Buildings
    b_right = Entity(model='cube', color=color.hsv(random.randint(0,360), 0.5, 0.4), scale=(5, random.randint(10, 25), 15), position=(10, 0, i * 20))
    scenery.extend([b_left, b_right])

# --- PLAYER CLASS (WITH JUMP & SLIDE MECHANICS) ---
class Player(Entity):
    def __init__(self):
        super().__init__(
            model='cube',
            color=color.cyan,
            scale=(1.2, 2.0, 1.2),
            position=(0, 1.0, -5),
            collider='box'
        )
        self.lane_index = 1
        self.is_jumping = False
        self.is_sliding = False
        self.jump_velocity = 0.0
        self.gravity = -28.0
        self.slide_timer = 0.0

    def input(self, key):
        global game_over
        if game_over:
            return

        # Lateral Lane Controls
        if key in ['left arrow', 'a'] and self.lane_index > 0:
            self.lane_index -= 1
            self.create_dust_puff()
        if key in ['right arrow', 'd'] and self.lane_index < 2:
            self.lane_index += 1
            self.create_dust_puff()

        # Vertical Mechanics (Jump vs Slide)
        if key in ['space', 'up arrow', 'w'] and not self.is_jumping and not self.is_sliding:
            self.is_jumping = True
            self.jump_velocity = 11.5
            jump_sound.play()
            
        if key in ['down arrow', 's'] and not self.is_jumping and not self.is_sliding:
            self.is_sliding = True
            self.slide_timer = 0.45
            self.scale_y = 0.8  # Compress hitbox dynamically
            self.y = 0.4
            jump_sound.play()

    def update(self):
        # Smoothly move sideways toward active target lane
        self.x = lerp(self.x, LANES[self.lane_index], time.dt * 16)

        # Process Active Jumping
        if self.is_jumping:
            self.y += self.jump_velocity * time.dt
            self.jump_velocity += self.gravity * time.dt
            if self.y <= 1.0:
                self.y = 1.0
                self.is_jumping = False
                self.jump_velocity = 0

        # Process Active Sliding
        if self.is_sliding:
            self.slide_timer -= time.dt
            if self.slide_timer <= 0:
                self.is_sliding = False
                self.scale_y = 2.0  # Restore original vertical hitbox dimensions
                self.y = 1.0

    def create_dust_puff(self):
        # Creates a quick cosmetic lane dash visual effect particle
        p = Entity(model='sphere', color=color.light_gray, scale=0.4, position=(self.x, 0.2, self.z))
        p.animate_scale(0, duration=0.2, curve=curve.linear)
        destroy(p, delay=0.2)

player = Player()

# --- HAZARD & CURRENCY SPANWERS ---
class Obstacle(Entity):
    def __init__(self, type_id, z_pos):
        # Type 0: Low Hurdle (Jump over)
        # Type 1: High Overhang Barrier (Slide under)
        # Type 2: Solid Tall Train Blockade (Must switch lanes)
        self.type = type_id
        lane_target = random.choice(LANES)
        
        if self.type == 0:
            super().__init__(model='cube', color=color.yellow, scale=(2.2, 0.9, 1.5), position=(lane_target, 0.45, z_pos), collider='box')
        elif self.type == 1:
            super().__init__(model='cube', color=color.orange, scale=(2.5, 1.2, 1.5), position=(lane_target, 2.4, z_pos), collider='box')
        else:
            super().__init__(model='cube', color=color.red, scale=(2.0, 4.5, 3.5), position=(lane_target, 2.25, z_pos), collider='box')

class Coin(Entity):
    def __init__(self, lane, z_pos, elevated=False):
        super().__init__(
            model='sphere',
            color=color.gold,
            scale=(0.6, 0.6, 0.2),
            position=(lane, 2.8 if elevated else 0.8, z_pos),
            rotation_y=45,
            collider='box'
        )
    def update(self):
        self.rotation_y += time.dt * 90  # Spin coin representation

# --- USER INTERFACE (HUD OVERLAY) ---
score_text = Text(text="Score: 0", position=(-0.8, 0.45), scale=2, color=color.white)
coin_text = Text(text="Coins: 0", position=(-0.8, 0.39), scale=1.8, color=color.gold)
stats_text = Text(text=f"HI-SCORE: {high_score}  |  TOTAL WALLET: {total_coins}", position=(0.2, 0.45), scale=1.3, color=color.light_gray)

# Game Over Screen Group
go_panel = Entity(parent=camera.ui, model='quad', color=color.black90, scale=(0.9, 0.5), enabled=False)
go_title = Text(parent=go_panel, text="CRASHED!", origin=(0, 1.5), scale=3, color=color.red)
go_desc = Text(parent=go_panel, text="Press 'R' to Run Again\nPress 'ESC' to Quit", origin=(0, -1), scale=1.8, color=color.white)

# --- CORE GAME LOOP HANDLING ---
def update():
    global game_speed, score, session_coins, game_over, spawn_timer, high_score, total_coins

    if game_over:
        if held_keys['r']:
            restart_game()
        return

    # Progress Score metrics and scale game difficulty speed over time
    score += time.dt * 12
    game_speed += time.dt * 0.12
    score_text.text = f"Score: {int(score)}"
    coin_text.text = f"Coins: {session_coins}"

    # Infinite Environmental Environment Loop
    for track in tracks:
        track.z -= game_speed * time.dt
        if track.z <= -40:
            track.z += 160

    for item in scenery:
        item.z -= game_speed * time.dt
        if item.z <= -20:
            item.z += 160
            item.scale_y = random.randint(10, 26)  # Mutate heights dynamically

    # Dynamic Entity Spawn Matrix
    spawn_timer += time.dt
    if spawn_timer > max(0.45, 1.8 - (game_speed * 0.035)):
        spawn_timer = 0
        rand_type = random.choice([0, 1, 2])
        obstacles.append(Obstacle(type_id=rand_type, z_pos=80))
        
        # Procedurally spawn an array stream of coins behind elements
        coin_lane = random.choice(LANES)
        is_elevated = (rand_type == 0) # Align coins high if a jump hurdle spawns
        for step in range(3):
            coins.append(Coin(lane=coin_lane, z_pos=90 + (step * 4), elevated=is_elevated))

    # Clean and Process Obstacles
    for obs in obstacles[:]:
        obs.z -= game_speed * time.dt
        
        # Real-time Hitbox Intersection verification
        if player.intersects(obs).hit:
            trigger_game_over()

        if obs.z < -15:
            obstacles.remove(obs)
            destroy(obs)

    # Clean and Process Coin pickups
    for c in coins[:]:
        c.z -= game_speed * time.dt
        
        if player.intersects(c).hit:
            session_coins += 1
            coin_sound.play()
            
            # Particle Flash upon validation
            flash = Entity(model='spark', color=color.yellow, position=c.position, scale=0.5)
            flash.animate_scale(0, duration=0.1)
            destroy(flash, delay=0.1)
            
            coins.remove(c)
            destroy(c)
            continue

        if c.z < -15:
            coins.remove(c)
            destroy(c)

def trigger_game_over():
    global game_over, score, session_coins, high_score, total_coins
    game_over = True
    crash_sound.play()
    
    # Process account files updates
    total_coins += session_coins
    int_score = int(score)
    if int_score > high_score:
        high_score = int_score
        
    save_data(high_score, total_coins)
    
    # Render Overlay details
    stats_text.text = f"HI-SCORE: {high_score}  |  TOTAL WALLET: {total_coins}"
    go_panel.enabled = True

def restart_game():
    global score, session_coins, game_speed, game_over, obstacles, coins
    score = 0
    session_coins = 0
    game_speed = 18.0
    game_over = False
    go_panel.enabled = False

    # Flush live objects from logic buffers
    for obs in obstacles:
        destroy(obs)
    for c in coins:
        destroy(c)
    obstacles.clear()
    coins.clear()

    # Restore default player settings
    player.lane_index = 1
    player.x = 0
    player.y = 1.0
    player.scale_y = 2.0
    player.is_jumping = False
    player.is_sliding = False

# Kickstart Game loop iteration
app.run()
