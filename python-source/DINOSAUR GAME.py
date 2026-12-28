import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Game Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 400
FPS = 60

# Color Palette
WHITE = (255, 255, 255)
GRAY = (200, 200, 200)
TEXT_COLOR = (50, 50, 50)
DINO_BLUE = (30, 144, 255)     # Dino Color
CACTUS_GREEN = (46, 139, 87)    # Cactus Color

# Setup Screen and Clock
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Dino Game - Real Dino Silhouette")
clock = pygame.time.Clock()

# Player (Dino) Class - Modeled as a Dinosaur Silhouette
class Dino:
    def __init__(self):
        self.width = 44
        self.height = 60
        self.x = 50
        self.y = SCREEN_HEIGHT - self.height - 50
        self.gravity = 1
        self.jump_speed = -16
        self.velocity_y = 0
        self.is_jumping = False

    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE] and not self.is_jumping:
            self.velocity_y = self.jump_speed
            self.is_jumping = True

    def update(self):
        # Apply Gravity
        self.velocity_y += self.gravity
        self.y += self.velocity_y
        
        # Ground Collision Check
        ground_y = SCREEN_HEIGHT - self.height - 50
        if self.y >= ground_y:
            self.y = ground_y
            self.velocity_y = 0
            self.is_jumping = False

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def draw(self, surface):
        # Coordinates mapped relative to self.x and self.y to form a T-Rex silhouette
        points = [
            (self.x + 20, self.y + 0),   # Head top back
            (self.x + 44, self.y + 0),   # Snout top front
            (self.x + 44, self.y + 16),  # Snout bottom front
            (self.x + 28, self.y + 16),  # Jaw line
            (self.x + 28, self.y + 24),  # Neck front
            (self.x + 36, self.y + 24),  # Arm extension
            (self.x + 36, self.y + 28),  # Arm drop
            (self.x + 24, self.y + 28),  # Arm under
            (self.x + 24, self.y + 40),  # Belly line
            (self.x + 28, self.y + 40),  # Right leg front
            (self.x + 28, self.y + 60),  # Right foot down
            (self.x + 20, self.y + 60),  # Right foot back
            (self.x + 20, self.y + 44),  # Inner thigh right
            (self.x + 12, self.y + 44),  # Left leg front
            (self.x + 12, self.y + 60),  # Left foot down
            (self.x + 4,  self.y + 60),  # Left foot back
            (self.x + 8,  self.y + 36),  # Hips
            (self.x + 0,  self.y + 36),  # Tail tip
            (self.x + 4,  self.y + 24),  # Tail upper curve
            (self.x + 16, self.y + 12),  # Lower back
            (self.x + 16, self.y + 4)    # Back of neck
        ]
        
        # Draw the custom structural dinosaur polygon
        pygame.draw.polygon(surface, DINO_BLUE, points)

# Obstacle (Cactus) Class
class Obstacle:
    def __init__(self, x):
        obstacle_type = random.choice(["short", "tall", "wide"])
        
        if obstacle_type == "short":
            self.width = 20
            self.height = 40
        elif obstacle_type == "tall":
            self.width = 20
            self.height = 70
        else: # wide
            self.width = 50
            self.height = 35
            
        self.x = x
        self.y = SCREEN_HEIGHT - self.height - 50
        self.speed = 7

    def update(self):
        self.x -= self.speed

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def draw(self, surface):
        pygame.draw.rect(surface, CACTUS_GREEN, (self.x, self.y, self.width, self.height))

def main():
    dino = Dino()
    obstacles = []
    
    next_spawn_distance = random.randint(400, 800)
    distance_traveled = 0

    score = 0
    font = pygame.font.SysFont(None, 36)
    game_over = False

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and game_over:
                if event.key == pygame.K_SPACE:
                    main()

        if not game_over:
            dino.handle_input()
            dino.update()

            distance_traveled += 7 
            if distance_traveled >= next_spawn_distance:
                obstacles.append(Obstacle(SCREEN_WIDTH))
                distance_traveled = 0
                next_spawn_distance = random.randint(300, 650)

            for obstacle in obstacles[:]:
                obstacle.update()
                
                if dino.get_rect().colliderect(obstacle.get_rect()):
                    game_over = True
                
                if obstacle.x + obstacle.width < 0:
                    obstacles.remove(obstacle)
                    score += 1

        screen.fill(WHITE)
        pygame.draw.line(screen, GRAY, (0, SCREEN_HEIGHT - 50), (SCREEN_WIDTH, SCREEN_HEIGHT - 50), 2)
        
        dino.draw(screen)
        for obstacle in obstacles:
            obstacle.draw(screen)

        score_text = font.render(f"Score: {score}", True, TEXT_COLOR)
        screen.blit(score_text, (10, 10))

        if game_over:
            over_text = font.render("GAME OVER - Press SPACE to Restart", True, TEXT_COLOR)
            text_rect = over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            screen.blit(over_text, text_rect)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
