import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Game Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)

# Set up the display
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Space Shooter - Relaxed First Level")
clock = pygame.time.Clock()

# --- Global Game State Elements ---
current_level = 1
score = 0

# --- Game Classes ---

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((50, 40), pygame.SRCALPHA)
        pygame.draw.polygon(self.image, GREEN, [(25, 0), (0, 40), (50, 40)])
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 20
        self.speed = 7

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += self.speed

        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH

    def shoot(self):
        bullet = Bullet(self.rect.centerx, self.rect.top)
        all_sprites.add(bullet)
        bullets.add(bullet)


class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((30, 30))
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, SCREEN_WIDTH - self.rect.width)
        self.rect.y = random.randint(-100, -40)
        self.set_speed()

    def set_speed(self):
        # LEVEL 1 DECREASED SPEED: Level 1 starts slow at (1, 2)
        # Dynamic modifier adds 0.75 speed per level increase
        speed_modifier = (current_level - 1) * 0.75
        min_speed = int(1 + speed_modifier)
        max_speed = int(2 + speed_modifier)
        
        # Guard against random.randint error if min equals max
        if min_speed == max_speed:
            max_speed += 1
            
        self.speed = random.randint(min_speed, max_speed)

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT:
            self.rect.x = random.randint(0, SCREEN_WIDTH - self.rect.width)
            self.rect.y = random.randint(-100, -40)
            self.set_speed()


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((4, 10))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speed = -10

    def update(self):
        self.rect.y += self.speed
        if self.rect.bottom < 0:
            self.kill()


# --- Text Rendering Helper ---
font_name = pygame.font.match_font('arial')
def draw_text(surf, text, size, x, y):
    font = pygame.font.Font(font_name, size)
    text_surface = font.render(text, True, WHITE)
    text_rect = text_surface.get_rect()
    text_rect.midtop = (x, y)
    surf.blit(text_surface, text_rect)


# --- Game Setup Helper ---
def start_game():
    global all_sprites, enemies, bullets, player, score, current_level, game_over
    score = 0
    current_level = 1
    game_over = False
    
    all_sprites = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    bullets = pygame.sprite.Group()

    player = Player()
    all_sprites.add(player)

    # Maintain the reduced count of 3 initial ships
    for i in range(3):
        enemy = Enemy()
        all_sprites.add(enemy)
        enemies.add(enemy)

# Initialize game objects
start_game()

# --- Main Game Loop ---
running = True
while running:
    clock.tick(FPS)

    # 1. Event Handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not game_over:
                player.shoot()
            if event.key == pygame.K_r and game_over:
                start_game()

    # 2. Update Logic
    if not game_over:
        all_sprites.update()

        # Check for Bullet -> Enemy collisions
        hits = pygame.sprite.groupcollide(enemies, bullets, True, True)
        for hit in hits:
            score += 10
            
            # Level transitions every 50 points
            if score % 50 == 0:
                current_level += 1
            
            new_enemy = Enemy()
            all_sprites.add(new_enemy)
            enemies.add(new_enemy)

        # Check for Enemy -> Player collisions
        player_hit = pygame.sprite.spritecollideany(player, enemies)
        
        # Check if an enemy breaks past the screen threshold
        for enemy in enemies:
            if enemy.rect.bottom >= SCREEN_HEIGHT:
                game_over = True

        if player_hit:
            game_over = True

    # 3. Rendering / Drawing
    screen.fill(BLACK)
    all_sprites.draw(screen)
    
    # Render HUD
    draw_text(screen, f"SCORE: {score}", 24, SCREEN_WIDTH // 4, 10)
    draw_text(screen, f"LEVEL: {current_level}", 24, (SCREEN_WIDTH // 4) * 3, 10)

    if game_over:
        draw_text(screen, "GAME OVER", 64, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3)
        draw_text(screen, "Press [R] to Restart", 24, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

    pygame.display.flip()

pygame.quit()
sys.exit()


