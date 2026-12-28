import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Screen settings
WIDTH, HEIGHT = 600, 480
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Rock, Paper, Scissors")

# Colors
WHITE = (255, 255, 255)
BLACK = (30, 30, 30)
GRAY = (210, 210, 210)
BLUE = (70, 130, 180)
DARK_BLUE = (40, 90, 140)
GREEN = (46, 139, 87)
RED = (205, 92, 92)

# Fonts
font_large = pygame.font.SysFont("arial", 34, bold=True)
font_medium = pygame.font.SysFont("arial", 22)
font_small = pygame.font.SysFont("arial", 18)

# Game variables
choices = ["Rock", "Paper", "Scissors"]
mode = "CPU"  # Options: "CPU" or "2P"
p1_score = 0
p2_score = 0
p1_choice = None

result_text = "Click a button below to start!"
choice_text = ""
result_color = BLACK

# Mode toggle buttons (top)
mode_buttons = {
    "CPU": pygame.Rect(160, 20, 130, 40),
    "2P": pygame.Rect(310, 20, 130, 40)
}

# Choice buttons (bottom)
choice_buttons = {
    "Rock": pygame.Rect(65, 360, 130, 60),
    "Paper": pygame.Rect(235, 360, 130, 60),
    "Scissors": pygame.Rect(405, 360, 130, 60)
}

def reset_game():
    global p1_score, p2_score, p1_choice, result_text, choice_text, result_color
    p1_score = 0
    p2_score = 0
    p1_choice = None
    choice_text = ""
    result_color = BLACK
    if mode == "CPU":
        result_text = "Your turn! Pick a move."
    else:
        result_text = "Player 1's turn! (Player 2 look away)"

def determine_winner(p1, p2):
    global p1_score, p2_score, result_text, result_color
    p2_label = "Computer" if mode == "CPU" else "Player 2"
    
    if p1 == p2:
        result_text = "It's a Tie!"
        result_color = BLACK
    elif (p1 == "Rock" and p2 == "Scissors") or \
         (p1 == "Paper" and p2 == "Rock") or \
         (p1 == "Scissors" and p2 == "Paper"):
        result_text = "Player 1 Wins!" if mode == "2P" else "You Win!"
        result_color = GREEN
        p1_score += 1
    else:
        result_text = f"{p2_label} Wins!"
        result_color = RED
        p2_score += 1

# Initialize starting text
reset_game()

# Main game loop
clock = pygame.time.Clock()
while True:
    screen.fill(WHITE)
    mouse_pos = pygame.mouse.get_pos()

    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Check mode buttons
            for m_key, rect in mode_buttons.items():
                if rect.collidepoint(mouse_pos) and mode != m_key:
                    mode = m_key
                    reset_game()

            # Check choice buttons
            for choice, rect in choice_buttons.items():
                if rect.collidepoint(mouse_pos):
                    if mode == "CPU":
                        cpu_choice = random.choice(choices)
                        choice_text = f"You chose {choice}  |  CPU chose {cpu_choice}"
                        determine_winner(choice, cpu_choice)
                    
                    elif mode == "2P":
                        if p1_choice is None:
                            # Record Player 1's move secretly
                            p1_choice = choice
                            choice_text = "Player 1 has locked in their move!"
                            result_text = "Player 2's turn! Pick a move."
                            result_color = BLUE
                        else:
                            # Record Player 2's move and resolve round
                            choice_text = f"Player 1: {p1_choice}  |  Player 2: {choice}"
                            determine_winner(p1_choice, choice)
                            p1_choice = None  # Reset for next round

    # Draw Mode Buttons
    for m_key, rect in mode_buttons.items():
        label = "vs CPU" if m_key == "CPU" else "2 Players"
        is_active = (mode == m_key)
        color = DARK_BLUE if is_active else (BLUE if rect.collidepoint(mouse_pos) else GRAY)
        text_color = WHITE if (is_active or rect.collidepoint(mouse_pos)) else BLACK
        
        pygame.draw.rect(screen, color, rect, border_radius=8)
        m_text = font_small.render(label, True, text_color)
        screen.blit(m_text, (rect.centerx - m_text.get_width() // 2, rect.centery - m_text.get_height() // 2))

    # Draw Scoreboard
    p2_name = "CPU" if mode == "CPU" else "Player 2"
    score_surf = font_medium.render(f"Player 1: {p1_score}    {p2_name}: {p2_score}", True, BLACK)
    screen.blit(score_surf, (WIDTH // 2 - score_surf.get_width() // 2, 95))

    # Draw Status & Result
    choice_surf = font_small.render(choice_text, True, BLACK)
    screen.blit(choice_surf, (WIDTH // 2 - choice_surf.get_width() // 2, 175))

    result_surf = font_large.render(result_text, True, result_color)
    screen.blit(result_surf, (WIDTH // 2 - result_surf.get_width() // 2, 225))

    # Draw Choice Buttons
    for choice, rect in choice_buttons.items():
        color = BLUE if rect.collidepoint(mouse_pos) else GRAY
        text_color = WHITE if rect.collidepoint(mouse_pos) else BLACK
        
        pygame.draw.rect(screen, color, rect, border_radius=10)
        btn_text = font_medium.render(choice, True, text_color)
        screen.blit(btn_text, (rect.centerx - btn_text.get_width() // 2, rect.centery - btn_text.get_height() // 2))

    pygame.display.flip()
    clock.tick(60)
