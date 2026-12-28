import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Game Constants
SCREEN_WIDTH = 800  # Widened to support two tracks side-by-side
SCREEN_HEIGHT = 700
FPS = 60

# Colors (R, G, B)
GRAY = (60, 60, 60)
GREEN = (34, 139, 34)
WHITE = (255, 255, 255)
YELLOW = (255, 215, 0)
RED = (220, 20, 60)
BLUE = (30, 144, 255)
ORANGE = (255, 140, 0)

# Setup Window
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("2-Player Endless Highway Racer")
clock = pygame.time.Clock()

# Road Design Constraints
ROAD_WIDTH = 300
LANE_WIDTH = ROAD_WIDTH // 3

# Define individual tracks for Player 1 (Left side) and Player 2 (Right side)
P1_ROAD_X = 70
P2_ROAD_X = 430

class PlayerCar(pygame.sprite.Sprite):
    def __init__(self, player_num, start_x, road_limit_x, color):
        super().__init__()
        self.player_num = player_num
        self.road_limit_x = road_limit_x
        self.width = 45
        self.height = 80
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Draw dynamic vehicle shell
        pygame.draw.rect(self.image, color, (5, 10, self.width - 10, self.height - 20), border_radius=8)
        # Wheels
        pygame.draw.rect(self.image, (0, 0, 0), (0, 15, 6, 15))
        pygame.draw.rect(self.image, (0, 0, 0), (self.width - 6, 15, 6, 15))
        pygame.draw.rect(self.image, (0, 0, 0), (0, 55, 6, 15))
        pygame.draw.rect(self.image, (0, 0, 0), (self.width - 6, 55, 6, 15))
        # Windshield
        pygame.draw.rect(self.image, (173, 216, 230), (8, 25, self.width - 16, 15), border_radius=3)
        
        self.rect = self.image.get_rect()
        self.rect.centerx = start_x + (ROAD_WIDTH // 2)
        self.rect.bottom = SCREEN_HEIGHT - 50
        self.speed = 7
        self.is_alive = True

    def update(self):
        if not self.is_alive:
            return
            
        keys = pygame.key.get_pressed()
        
        # Unique Controls Distribution
        if self.player_num == 1:
            if keys[pygame.K_a]:
                self.rect.x -= self.speed
            if keys[pygame.K_d]:
                self.rect.x += self.speed
        elif self.player_num == 2:
            if keys[pygame.K_LEFT]:
                self.rect.x -= self.speed
            if keys[pygame.K_RIGHT]:
                self.rect.x += self.speed
                
        # Clamp handling to respective track lanes
        if self.rect.left < self.road_limit_x:
            self.rect.left = self.road_limit_x
        if self.rect.right > self.road_limit_x + ROAD_WIDTH:
            self.rect.right = self.road_limit_x + ROAD_WIDTH

class EnemyCar(pygame.sprite.Sprite):
    def __init__(self, road_x, lane, speed):
        super().__init__()
        self.width = 45
        self.height = 80
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Traffic color placeholder (Gray-Blue)
        pygame.draw.rect(self.image, (95, 158, 160), (5, 10, self.width - 10, self.height - 20), border_radius=8)
        # Wheels
        pygame.draw.rect(self.image, (0, 0, 0), (0, 15, 6, 15))
        pygame.draw.rect(self.image, (0, 0, 0), (self.width - 6, 15, 6, 15))
        pygame.draw.rect(self.image, (0, 0, 0), (0, 55, 6, 15))
        pygame.draw.rect(self.image, (0, 0, 0), (self.width - 6, 55, 6, 15))
        # Windshield facing forward
        pygame.draw.rect(self.image, (173, 216, 230), (8, 40, self.width - 16, 15), border_radius=3)
        
        self.rect = self.image.get_rect()
        self.rect.centerx = road_x + (lane * LANE_WIDTH) + (LANE_WIDTH // 2)
        self.rect.bottom = random.randint(-200, -100)
        self.speed = speed

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

def draw_single_highway(road_x, lane_offset):
    # Base asphalt foundation
    pygame.draw.rect(screen, GRAY, (road_x, 0, ROAD_WIDTH, SCREEN_HEIGHT))
    # Solid exterior lines
    pygame.draw.line(screen, WHITE, (road_x, 0), (road_x, SCREEN_HEIGHT), 5)
    pygame.draw.line(screen, WHITE, (road_x + ROAD_WIDTH, 0), (road_x + ROAD_WIDTH, SCREEN_HEIGHT), 5)
    
    # Render tracking layout dashes
    total_dash_block = 50
    start_y = (lane_offset % total_dash_block) - total_dash_block
    
    for y in range(int(start_y), SCREEN_HEIGHT, total_dash_block):
        pygame.draw.rect(screen, WHITE, (road_x + LANE_WIDTH - 2, y, 4, 30))
        pygame.draw.rect(screen, WHITE, (road_x + (2 * LANE_WIDTH) - 2, y, 4, 30))

def show_text(text, size, color, x, y):
    font = pygame.font.SysFont("arial", size, bold=True)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    text_rect.center = (x, y)
    screen.blit(text_surface, text_rect)

def main():
    all_sprites = pygame.sprite.Group()
    p1_enemies = pygame.sprite.Group()
    p2_enemies = pygame.sprite.Group()
    
    # Initialize P1 (Red) and P2 (Orange)
    p1 = PlayerCar(1, P1_ROAD_X, P1_ROAD_X, RED)
    p2 = PlayerCar(2, P2_ROAD_X, P2_ROAD_X, ORANGE)
    all_sprites.add(p1, p2)
    
    score = 0
    base_enemy_speed = 5
    p1_spawn_timer = 0
    p2_spawn_timer = 0
    lane_offset = 0
    game_over = False
    
    running = True
    while running:
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if game_over and event.key == pygame.K_SPACE:
                    all_sprites.empty()
                    p1_enemies.empty()
                    p2_enemies.empty()
                    p1 = PlayerCar(1, P1_ROAD_X, P1_ROAD_X, RED)
                    p2 = PlayerCar(2, P2_ROAD_X, P2_ROAD_X, ORANGE)
                    all_sprites.add(p1, p2)
                    score = 0
                    base_enemy_speed = 5
                    p1_spawn_timer = 0
                    p2_spawn_timer = 0
                    game_over = False

        if not game_over:
            lane_offset += base_enemy_speed
            score += 1
            
            if score % 500 == 0:
                base_enemy_speed += 0.5
                
            # Spawn calculation thresholds
            spawn_interval = max(35, 80 - int(base_enemy_speed * 2))
            
            # --- Track 1 Generation ---
            if p1.is_alive:
                p1_spawn_timer += 1
                if p1_spawn_timer > spawn_interval:
                    p1_spawn_timer = 0
                    enemy = EnemyCar(P1_ROAD_X, random.randint(0, 2), base_enemy_speed + random.randint(-1, 2))
                    all_sprites.add(enemy)
                    p1_enemies.add(enemy)
                    
            # --- Track 2 Generation ---
            if p2.is_alive:
                p2_spawn_timer += 1
                if p2_spawn_timer > spawn_interval:
                    p2_spawn_timer = 0
                    enemy = EnemyCar(P2_ROAD_X, random.randint(0, 2), base_enemy_speed + random.randint(-1, 2))
                    all_sprites.add(enemy)
                    p2_enemies.add(enemy)

            all_sprites.update()
            
            # Independent Collision Testing
            if p1.is_alive and pygame.sprite.spritecollide(p1, p1_enemies, False, pygame.sprite.collide_mask):
                p1.is_alive = False
                p1.kill()
                
            if p2.is_alive and pygame.sprite.spritecollide(p2, p2_enemies, False, pygame.sprite.collide_mask):
                p2.is_alive = False
                p2.kill()
                
            # End game state if both players have crashed
            if not p1.is_alive and not p2.is_alive:
                game_over = True

        # --- Visual Rendering ---
        screen.fill(GREEN) # Central landscape divide
        
        # Render isolated tracks
        draw_single_highway(P1_ROAD_X, lane_offset if p1.is_alive else 0)
        draw_single_highway(P2_ROAD_X, lane_offset if p2.is_alive else 0)
        
        all_sprites.draw(screen)
        
        # Dynamic HUD setup
        show_text(f"DISTANCE: {score // 10}m", 22, YELLOW, SCREEN_WIDTH // 2, 30)
        
        # Player Status Readouts
        p1_status = f"P1 (A/D): {'CRASHED' if not p1.is_alive else 'RACING'}"
        p2_status = f"P2 (Arrows): {'CRASHED' if not p2.is_alive else 'RACING'}"
        show_text(p1_status, 18, RED if not p1.is_alive else WHITE, P1_ROAD_X + 150, SCREEN_HEIGHT - 25)
        show_text(p2_status, 18, ORANGE if not p2.is_alive else WHITE, P2_ROAD_X + 150, SCREEN_HEIGHT - 25)
        
        if game_over:
            dim_overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            dim_overlay.fill((0, 0, 0, 200))
            screen.blit(dim_overlay, (0, 0))
            
            show_text("ALL PLAYERS CRASHED!", 45, RED, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50)
            show_text(f"Final Distance: {score // 10} meters", 28, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10)
            show_text("Press SPACE to Rematch", 20, YELLOW, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70)

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
