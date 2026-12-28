import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Game Constants
SCREEN_WIDTH = 500
SCREEN_HEIGHT = 700
FPS = 60

# Colors (R, G, B)
GRAY = (60, 60, 60)
GREEN = (34, 139, 34)
WHITE = (255, 255, 255)
YELLOW = (255, 215, 0)
RED = (220, 20, 60)
BLUE = (0, 0, 205)

# Setup Window
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Endless Highway Racer")
clock = pygame.time.Clock()

# Road properties
ROAD_WIDTH = 300
ROAD_X = (SCREEN_WIDTH - ROAD_WIDTH) // 2
LANE_WIDTH = ROAD_WIDTH // 3

class PlayerCar(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.width = 45
        self.height = 80
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Draw player car body (Red sports car look)
        pygame.draw.rect(self.image, RED, (5, 10, self.width - 10, self.height - 20), border_radius=8)
        # Wheels
        pygame.draw.rect(self.image, (0, 0, 0), (0, 15, 6, 15))
        pygame.draw.rect(self.image, (0, 0, 0), (self.width - 6, 15, 6, 15))
        pygame.draw.rect(self.image, (0, 0, 0), (0, 55, 6, 15))
        pygame.draw.rect(self.image, (0, 0, 0), (self.width - 6, 55, 6, 15))
        # Windshield
        pygame.draw.rect(self.image, (173, 216, 230), (8, 25, self.width - 16, 15), border_radius=3)
        
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 50
        self.speed = 7

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed
            
        # Clamp movement to asphalt edges so you don't drive off the road completely
        if self.rect.left < ROAD_X:
            self.rect.left = ROAD_X
        if self.rect.right > ROAD_X + ROAD_WIDTH:
            self.rect.right = ROAD_X + ROAD_WIDTH

class EnemyCar(pygame.sprite.Sprite):
    def __init__(self, lane, speed):
        super().__init__()
        self.width = 45
        self.height = 80
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Draw enemy car body (Blue)
        pygame.draw.rect(self.image, BLUE, (5, 10, self.width - 10, self.height - 20), border_radius=8)
        # Wheels
        pygame.draw.rect(self.image, (0, 0, 0), (0, 15, 6, 15))
        pygame.draw.rect(self.image, (0, 0, 0), (self.width - 6, 15, 6, 15))
        pygame.draw.rect(self.image, (0, 0, 0), (0, 55, 6, 15))
        pygame.draw.rect(self.image, (0, 0, 0), (self.width - 6, 55, 6, 15))
        # Windshield
        pygame.draw.rect(self.image, (173, 216, 230), (8, 40, self.width - 16, 15), border_radius=3)
        
        self.rect = self.image.get_rect()
        # Position car exactly in the center of the chosen lane (0, 1, or 2)
        self.rect.centerx = ROAD_X + (lane * LANE_WIDTH) + (LANE_WIDTH // 2)
        self.rect.bottom = random.randint(-200, -100)
        self.speed = speed

    def update(self):
        self.rect.y += self.speed
        # Remove the car if it goes completely off-screen
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()

def draw_background(lane_offset):
    # Draw Grass (background layer)
    screen.fill(GREEN)
    
    # Draw Road (Asphalt)
    pygame.draw.rect(screen, GRAY, (ROAD_X, 0, ROAD_WIDTH, SCREEN_HEIGHT))
    
    # Draw Road Outer Borders (Solid white lines)
    pygame.draw.line(screen, WHITE, (ROAD_X, 0), (ROAD_X, SCREEN_HEIGHT), 5)
    pygame.draw.line(screen, WHITE, (ROAD_X + ROAD_WIDTH, 0), (ROAD_X + ROAD_WIDTH, SCREEN_HEIGHT), 5)
    
    # Draw Moving Lane Markings (Dashed lines separating the 3 lanes)
    num_dashes = 15
    dash_length = 30
    gap_length = 20
    total_dash_block = dash_length + gap_length
    
    # Apply offset loop for scrolling illusion
    start_y = (lane_offset % total_dash_block) - total_dash_block
    
    for y in range(int(start_y), SCREEN_HEIGHT, total_dash_block):
        # Lane divider 1
        pygame.draw.rect(screen, WHITE, (ROAD_X + LANE_WIDTH - 2, y, 4, dash_length))
        # Lane divider 2
        pygame.draw.rect(screen, WHITE, (ROAD_X + (2 * LANE_WIDTH) - 2, y, 4, dash_length))

def show_text(text, size, color, x, y):
    font = pygame.font.SysFont("arial", size, bold=True)
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect()
    text_rect.center = (x, y)
    screen.blit(text_surface, text_rect)

def main():
    # Sprite Setup
    all_sprites = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    
    player = PlayerCar()
    all_sprites.add(player)
    
    # Mechanics variables
    score = 0
    base_enemy_speed = 5
    spawn_timer = 0
    lane_offset = 0
    game_over = False
    
    running = True
    while running:
        clock.tick(FPS)
        
        # --- Event Handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if game_over and event.key == pygame.K_SPACE:
                    # Restart Game State reset
                    all_sprites.empty()
                    enemies.empty()
                    player = PlayerCar()
                    all_sprites.add(player)
                    score = 0
                    base_enemy_speed = 5
                    spawn_timer = 0
                    game_over = False

        if not game_over:
            # --- Update Phase ---
            lane_offset += base_enemy_speed  # Scroll landscape relative to game speed
            score += 1
            
            # Scale difficulty (speed up traffic dynamically over time)
            if score % 500 == 0:
                base_enemy_speed += 0.5
            
            # Spawn incoming traffic obstacles 
            spawn_timer += 1
            if spawn_timer > max(35, 80 - int(base_enemy_speed * 2)):
                spawn_timer = 0
                lane = random.choice([0, 1, 2])
                # Give enemies a variance in traffic speed
                speed = base_enemy_speed + random.randint(-1, 2)
                enemy = EnemyCar(lane, speed)
                all_sprites.add(enemy)
                enemies.add(enemy)
            
            all_sprites.update()
            
            # Collision Check
            if pygame.sprite.spritecollide(player, enemies, False, pygame.sprite.collide_mask):
                game_over = True

        # --- Render Phase ---
        draw_background(lane_offset)
        all_sprites.draw(screen)
        
        # Draw dynamic UI heads-up display
        show_text(f"SCORE: {score // 10}", 24, YELLOW, 70, 30)
        show_text(f"SPEED: {int(base_enemy_speed * 15)} km/h", 20, WHITE, 420, 30)
        
        if game_over:
            # Dim the screen layout overlay
            dim_overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            dim_overlay.fill((0, 0, 0, 180))
            screen.blit(dim_overlay, (0, 0))
            
            show_text("CRASHED!", 50, RED, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50)
            show_text(f"Final Score: {score // 10}", 30, WHITE, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10)
            show_text("Press SPACE to Race Again", 20, YELLOW, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70)

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
