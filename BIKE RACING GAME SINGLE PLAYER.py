import pygame
import random
import sys

# 1. Initialize Pygame
pygame.init()

# 2. Game Constants
SCREEN_WIDTH = 500
SCREEN_HEIGHT = 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (50, 50, 50)
YELLOW = (255, 255, 0)
RED = (237, 28, 36)
DARK_RED = (150, 0, 0)
GREEN = (34, 177, 76)
DARK_GREEN = (0, 100, 0)
ORANGE = (255, 127, 39)

# 3. Set Up the Screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("2D Bike Rider - Single Player Mode")
clock = pygame.time.Clock()

# 4. Game Entities
class PlayerBike:
    def __init__(self):
        self.width = 30
        self.height = 75
        self.x = SCREEN_WIDTH // 2 - self.width // 2
        self.y = SCREEN_HEIGHT - self.height - 30
        self.speed = 7

    def draw(self, surface):
        cx = self.x + self.width // 2
        
        # 1. Front Wheel
        pygame.draw.rect(surface, BLACK, (cx - 4, self.y, 8, 18), border_radius=3)
        # 2. Handlebars - Wrapped inside pairs/tuples to avoid TypeErrors
        pygame.draw.line(surface, BLACK, (cx - 15, self.y + 16), (cx + 15, self.y + 16), 4)
        pygame.draw.circle(surface, GREEN, (cx - 15, self.y + 16), 3)
        pygame.draw.circle(surface, GREEN, (cx + 15, self.y + 16), 3)
        # 3. Main Chassis / Gas Tank
        pygame.draw.ellipse(surface, GREEN, (cx - 10, self.y + 14, 20, 30))
        pygame.draw.ellipse(surface, DARK_GREEN, (cx - 6, self.y + 18, 12, 20))
        # 4. Seat
        pygame.draw.rect(surface, BLACK, (cx - 7, self.y + 42, 14, 16), border_radius=4)
        # 5. Rear Wheel & Tail
        pygame.draw.rect(surface, BLACK, (cx - 5, self.y + 56, 10, 19), border_radius=3)
        pygame.draw.polygon(surface, GREEN, [(cx - 8, self.y + 56), (cx + 8, self.y + 56), (cx, self.y + 68)])

    def move(self, keys):
        # Supports both Arrow keys and A/D keys for flexibility
        if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and self.x > 80:
            self.x -= self.speed
        if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and self.x < SCREEN_WIDTH - 80 - self.width:
            self.x += self.speed

class ObstacleBike:
    def __init__(self, speed):
        self.width = 30
        self.height = 75
        self.x = random.randint(80, SCREEN_WIDTH - 80 - self.width)
        self.y = -self.height
        self.speed = speed

    def move(self):
        self.y += self.speed

    def draw(self, surface):
        cx = self.x + self.width // 2
        
        # 1. Front Wheel (bottom for oncoming traffic)
        pygame.draw.rect(surface, BLACK, (cx - 4, self.y + 57, 8, 18), border_radius=3)
        # 2. Handlebars - Wrapped inside pairs/tuples to avoid TypeErrors
        pygame.draw.line(surface, BLACK, (cx - 15, self.y + 59), (cx + 15, self.y + 59), 4)
        pygame.draw.circle(surface, ORANGE, (cx - 15, self.y + 59), 3)
        pygame.draw.circle(surface, ORANGE, (cx + 15, self.y + 59), 3)
        # 3. Main Chassis / Gas Tank
        pygame.draw.ellipse(surface, RED, (cx - 10, self.y + 31, 20, 30))
        pygame.draw.ellipse(surface, DARK_RED, (cx - 6, self.y + 37, 12, 20))
        # 4. Seat
        pygame.draw.rect(surface, BLACK, (cx - 7, self.y + 17, 14, 16), border_radius=4)
        # 5. Rear Wheel & Tail
        pygame.draw.rect(surface, BLACK, (cx - 5, self.y, 10, 19), border_radius=3)
        pygame.draw.polygon(surface, RED, [(cx - 8, self.y + 19), (cx + 8, self.y + 19), (cx, self.y + 7)])

# 5. Helper Function to Draw Environment
def draw_road(surface, road_y_offset):
    # Main Road
    pygame.draw.rect(surface, GRAY, (70, 0, SCREEN_WIDTH - 140, SCREEN_HEIGHT))
    # Outer Lines
    pygame.draw.rect(surface, WHITE, (70, 0, 5, SCREEN_HEIGHT))
    pygame.draw.rect(surface, WHITE, (SCREEN_WIDTH - 75, 0, 5, SCREEN_HEIGHT))
    
    # Moving Lane Markings
    for y in range(-100, SCREEN_HEIGHT, 100):
        pygame.draw.rect(surface, YELLOW, (SCREEN_WIDTH // 2 - 2, y + road_y_offset, 5, 50))

# 6. Main Game Loop
def main():
    player = PlayerBike()
    obstacles = []
    
    score = 0
    obstacle_speed = 5
    spawn_timer = 0
    road_y_offset = 0
    
    font = pygame.font.SysFont("Arial", 24, bold=True)
    game_over_font = pygame.font.SysFont("Arial", 48, bold=True)
    
    running = True
    game_over = False

    while running:
        clock.tick(FPS)
        
        # Handle Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if game_over and event.key == pygame.K_SPACE:
                    main() # Restart the game loop
                    return

        if not game_over:
            # Control Inputs
            keys = pygame.key.get_pressed()
            player.move(keys)
            
            # Animate Road Lanes
            road_y_offset += obstacle_speed
            if road_y_offset >= 100:
                road_y_offset = 0

            # Spawn Obstacles
            spawn_timer += 1
            if spawn_timer > 75:  
                obstacles.append(ObstacleBike(obstacle_speed))
                spawn_timer = 0

            # Move and Manage Obstacles
            for obstacle in obstacles[:]:
                obstacle.move()
                
                # Check for Collision
                player_rect = pygame.Rect(player.x, player.y, player.width, player.height)
                obs_rect = pygame.Rect(obstacle.x, obstacle.y, obstacle.width, obstacle.height)
                
                if player_rect.colliderect(obs_rect):
                    game_over = True

                # Remove off-screen obstacles and update score
                if obstacle.y > SCREEN_HEIGHT:
                    obstacles.remove(obstacle)
                    score += 1
                    if score % 5 == 0:
                        obstacle_speed += 0.5

            # Render Objects
            screen.fill(BLACK) 
            draw_road(screen, road_y_offset)
            player.draw(screen)
            for obstacle in obstacles:
                obstacle.draw(screen)

            # Draw Score
            score_text = font.render(f"Score: {score}", True, WHITE)
            screen.blit(score_text, (15, 15))
            
        else:
            # Dark transparent overlay for the game over screen
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0, 0))

            go_text = game_over_font.render("GAME OVER", True, RED)
            restart_text = font.render("Press SPACE to Play Again", True, WHITE)
            
            screen.blit(go_text, (SCREEN_WIDTH // 2 - go_text.get_width() // 2, SCREEN_HEIGHT // 3))
            screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2))

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
