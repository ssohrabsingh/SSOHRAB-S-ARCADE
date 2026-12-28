import pygame
import random
import sys

# 1. Initialize Pygame
pygame.init()

# 2. Game Constants
SCREEN_WIDTH = 600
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

BLUE = (0, 162, 232)
DARK_BLUE = (0, 80, 150)

# 3. Set Up the Screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("2D Bike Rider - Multiplayer Mode")
clock = pygame.time.Clock()

# 4. Game Entities
class PlayerBike:
    def __init__(self, start_x, body_color, accent_color, controls):
        self.width = 30
        self.height = 75
        self.x = start_x
        self.y = SCREEN_HEIGHT - self.height - 30
        self.speed = 6
        self.body_color = body_color
        self.accent_color = accent_color
        self.left_key, self.right_key = controls
        self.is_alive = True

    def draw(self, surface):
        if not self.is_alive:
            return
        cx = self.x + self.width // 2
        
        # 1. Front Wheel
        pygame.draw.rect(surface, BLACK, (cx - 4, self.y, 8, 18), border_radius=3)
        # 2. Handlebars - Fixed tuple arguments
        pygame.draw.line(surface, BLACK, (cx - 15, self.y + 16), (cx + 15, self.y + 16), 4)
        pygame.draw.circle(surface, self.body_color, (cx - 15, self.y + 16), 3)
        pygame.draw.circle(surface, self.body_color, (cx + 15, self.y + 16), 3)
        # 3. Main Chassis / Gas Tank
        pygame.draw.ellipse(surface, self.body_color, (cx - 10, self.y + 14, 20, 30))
        pygame.draw.ellipse(surface, self.accent_color, (cx - 6, self.y + 18, 12, 20))
        # 4. Seat
        pygame.draw.rect(surface, BLACK, (cx - 7, self.y + 42, 14, 16), border_radius=4)
        # 5. Rear Wheel & Tail
        pygame.draw.rect(surface, BLACK, (cx - 5, self.y + 56, 10, 19), border_radius=3)
        pygame.draw.polygon(surface, self.body_color, [(cx - 8, self.y + 56), (cx + 8, self.y + 56), (cx, self.y + 68)])

    def move(self, keys):
        if not self.is_alive:
            return
        # Confined to entire asphalt road surface boundaries
        if keys[self.left_key] and self.x > 60:
            self.x -= self.speed
        if keys[self.right_key] and self.x < SCREEN_WIDTH - 60 - self.width:
            self.x += self.speed

class ObstacleBike:
    def __init__(self, speed):
        self.width = 30
        self.height = 75
        self.x = random.randint(60, SCREEN_WIDTH - 60 - self.width)
        self.y = -self.height
        self.speed = speed

    def move(self):
        self.y += self.speed

    def draw(self, surface):
        cx = self.x + self.width // 2
        
        # 1. Front Wheel (bottom for oncoming traffic)
        pygame.draw.rect(surface, BLACK, (cx - 4, self.y + 57, 8, 18), border_radius=3)
        # 2. Handlebars - Fixed tuple arguments
        pygame.draw.line(surface, BLACK, (cx - 15, self.y + 59), (cx + 15, self.y + 59), 4)
        pygame.draw.circle(surface, RED, (cx - 15, self.y + 59), 3)
        pygame.draw.circle(surface, RED, (cx + 15, self.y + 59), 3)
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
    # Main Road Asphalt
    pygame.draw.rect(surface, GRAY, (50, 0, SCREEN_WIDTH - 100, SCREEN_HEIGHT))
    # Side Shoulders
    pygame.draw.rect(surface, WHITE, (50, 0, 5, SCREEN_HEIGHT))
    pygame.draw.rect(surface, WHITE, (SCREEN_WIDTH - 55, 0, 5, SCREEN_HEIGHT))
    
    # Moving Lane Markings
    for y in range(-100, SCREEN_HEIGHT, 100):
        pygame.draw.rect(surface, YELLOW, (SCREEN_WIDTH // 2 - 2, y + road_y_offset, 5, 50))

# 6. Main Game Loop
def main():
    # Setup P1 (A/D keys) and P2 (Arrow keys)
    p1 = PlayerBike(SCREEN_WIDTH // 4 - 15, GREEN, DARK_GREEN, (pygame.K_a, pygame.K_d))
    p2 = PlayerBike((3 * SCREEN_WIDTH) // 4 - 15, BLUE, DARK_BLUE, (pygame.K_LEFT, pygame.K_RIGHT))
    
    obstacles = []
    score = 0
    obstacle_speed = 4.5
    spawn_timer = 0
    road_y_offset = 0
    
    font = pygame.font.SysFont("Arial", 22, bold=True)
    game_over_font = pygame.font.SysFont("Arial", 44, bold=True)
    
    running = True
    game_state = "PLAYING" # "PLAYING" or "GAMEOVER"
    winner_text = ""

    while running:
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if game_state == "GAMEOVER" and event.key == pygame.K_SPACE:
                    main() # Reset loop
                    return

        if game_state == "PLAYING":
            keys = pygame.key.get_pressed()
            p1.move(keys)
            p2.move(keys)
            
            # Move scenery
            road_y_offset += obstacle_speed
            if road_y_offset >= 100:
                road_y_offset = 0

            # Spawn traffic obstacles
            spawn_timer += 1
            if spawn_timer > 65:
                obstacles.append(ObstacleBike(obstacle_speed))
                spawn_timer = 0

            # Process Obstacles
            for obstacle in obstacles[:]:
                obstacle.move()
                obs_rect = pygame.Rect(obstacle.x, obstacle.y, obstacle.width, obstacle.height)
                
                # Check individual collisions
                if p1.is_alive and obs_rect.colliderect(pygame.Rect(p1.x, p1.y, p1.width, p1.height)):
                    p1.is_alive = False
                if p2.is_alive and obs_rect.colliderect(pygame.Rect(p2.x, p2.y, p2.width, p2.height)):
                    p2.is_alive = False

                # Handle clean pass score updates
                if obstacle.y > SCREEN_HEIGHT:
                    obstacles.remove(obstacle)
                    if p1.is_alive or p2.is_alive:
                        score += 1
                    if score % 6 == 0:
                        obstacle_speed += 0.4

            # Evaluate end-game rules
            if not p1.is_alive or not p2.is_alive:
                if not p1.is_alive and not p2.is_alive:
                    winner_text = "IT'S A DRAW!"
                    game_state = "GAMEOVER"
                elif not p1.is_alive:
                    winner_text = "BLUE PLAYER WINS!"
                    game_state = "GAMEOVER"
                elif not p2.is_alive:
                    winner_text = "GREEN PLAYER WINS!"
                    game_state = "GAMEOVER"

        # --- DRAWING ---
        screen.fill(BLACK)
        draw_road(screen, road_y_offset)
        
        p1.draw(screen)
        p2.draw(screen)
        
        for obstacle in obstacles:
            obstacle.draw(screen)

        # Show status and controls layout
        p1_label = font.render("P1 (A/D): " + ("ALIVE" if p1.is_alive else "CRASHED"), True, GREEN)
        p2_label = font.render("P2 (arrows): " + ("ALIVE" if p2.is_alive else "CRASHED"), True, BLUE)
        score_label = font.render(f"Distance: {score}m", True, WHITE)
        
        screen.blit(p1_label, (15, 15))
        screen.blit(p2_label, (SCREEN_WIDTH - p2_label.get_width() - 15, 15))
        screen.blit(score_label, (SCREEN_WIDTH // 2 - score_label.get_width() // 2, 15))
        
        if game_state == "GAMEOVER":
            go_surf = game_over_font.render(winner_text, True, YELLOW)
            sub_surf = font.render("Press SPACE to Rematch", True, WHITE)
            
            # Dark transparent overlay for end screen readability
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0, 0))
            
            screen.blit(go_surf, (SCREEN_WIDTH // 2 - go_surf.get_width() // 2, SCREEN_HEIGHT // 3))
            screen.blit(sub_surf, (SCREEN_WIDTH // 2 - sub_surf.get_width() // 2, SCREEN_HEIGHT // 2))

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
