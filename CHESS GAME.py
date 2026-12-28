import pygame
import sys
import copy

# Initialize Pygame
pygame.init()

# Game Layout Configuration
WIDTH, HEIGHT = 600, 600
ROWS, COLS = 8, 8
SQUARE_SIZE = WIDTH // COLS

# Palette Layout
LIGHT_SQUARE = (240, 217, 181)
DARK_SQUARE = (181, 136, 99)
HIGHLIGHT_COLOR = (130, 151, 105)
VALID_MOVE_COLOR = (180, 200, 160)
CHECK_COLOR = (230, 100, 100)
TEXT_WHITE = (245, 245, 245)
TEXT_BLACK = (25, 25, 25)

WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Python Master Chess")
FONT = pygame.font.SysFont("Segoe UI Symbol", 50, bold=True)
UI_FONT = pygame.font.SysFont("Arial", 40, bold=True)

# Original standard shapes mapped to clean Unicode vector glyphs
PIECE_SYMBOLS = {
    'R': '♜', 'N': '♞', 'B': '♝', 'Q': '♛', 'K': '♚', 'P': '♟',
    'r': '♜', 'n': '♞', 'b': '♝', 'q': '♛', 'k': '♚', 'p': '♟'
}

class ChessGame:
    def __init__(self):
        self.board = [
            ['r', 'n', 'b', 'q', 'k', 'b', 'n', 'r'],
            ['p', 'p', 'p', 'p', 'p', 'p', 'p', 'p'],
            [' ', ' ', ' ', ' ', ' ', ' ', ' ', ' '],
            [' ', ' ', ' ', ' ', ' ', ' ', ' ', ' '],
            [' ', ' ', ' ', ' ', ' ', ' ', ' ', ' '],
            [' ', ' ', ' ', ' ', ' ', ' ', ' ', ' '],
            ['P', 'P', 'P', 'P', 'P', 'P', 'P', 'P'],
            ['R', 'N', 'B', 'Q', 'K', 'B', 'N', 'R']
        ]
        self.turn = 'W'
        self.selected_square = None
        self.valid_moves = []
        self.game_over = False
        self.status_text = ""
        
        self.moved_pieces = set()
        self.en_passant_target = None

    def is_white(self, piece):
        return piece.isupper()

    def find_king(self, board, side):
        target_king = 'K' if side == 'W' else 'k'
        for r in range(ROWS):
            for c in range(COLS):
                if board[r][c] == target_king:
                    return r, c
        return None

    def get_pseudo_moves(self, r, c, board):
        piece = board[r][c]
        moves = []
        if piece == ' ': return moves
        white = piece.isupper()
        in_bounds = lambda row, col: 0 <= row < 8 and 0 <= col < 8

        if piece.upper() == 'P':
            direction = -1 if white else 1
            start_row = 6 if white else 1
            if in_bounds(r + direction, c) and board[r + direction][c] == ' ':
                moves.append((r + direction, c))
                if r == start_row and board[r + 2 * direction][c] == ' ':
                    moves.append((r + 2 * direction, c))
            for dc in [-1, 1]:
                if in_bounds(r + direction, c + dc):
                    target = board[r + direction][c + dc]
                    if target != ' ' and target.isupper() != white:
                        moves.append((r + direction, c + dc))
                    if (r + direction, c + dc) == self.en_passant_target:
                        moves.append((r + direction, c + dc))

        elif piece.upper() == 'N':
            for dr, dc in [(-2,-1), (-2,1), (-1,-2), (-1,2), (1,-2), (1,2), (2,-1), (2,1)]:
                nr, nc = r + dr, c + dc
                if in_bounds(nr, nc) and (board[nr][nc] == ' ' or board[nr][nc].isupper() != white):
                    moves.append((nr, nc))

        elif piece.upper() == 'K':
            for dr, dc in [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1)]:
                nr, nc = r + dr, c + dc
                if in_bounds(nr, nc) and (board[nr][nc] == ' ' or board[nr][nc].isupper() != white):
                    moves.append((nr, nc))

        else:
            directions = []
            if piece.upper() in ('R', 'Q'): directions.extend([(-1,0), (1,0), (0,-1), (0,1)])
            if piece.upper() in ('B', 'Q'): directions.extend([(-1,-1), (-1,1), (1,-1), (1,1)])
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                while in_bounds(nr, nc):
                    target = board[nr][nc]
                    if target == ' ': moves.append((nr, nc))
                    elif target.isupper() != white:
                        moves.append((nr, nc))
                        break
                    else: break
                    nr += dr
                    nc += dc
        return moves

    def is_square_attacked(self, r, c, attacker_side, board):
        for row in range(ROWS):
            for col in range(COLS):
                piece = board[row][col]
                if piece != ' ' and ((attacker_side == 'W' and piece.isupper()) or (attacker_side == 'B' and piece.islower())):
                    if (r, c) in self.get_pseudo_moves(row, col, board):
                        return True
        return False

    def in_check(self, side, board):
        king_pos = self.find_king(board, side)
        if not king_pos: return False
        enemy_side = 'B' if side == 'W' else 'W'
        return self.is_square_attacked(king_pos[0], king_pos[1], enemy_side, board)

    def get_legal_moves(self, r, c):
        piece = self.board[r][c]
        if piece == ' ': return []
        white = piece.isupper()
        side = 'W' if white else 'B'
        
        raw_moves = self.get_pseudo_moves(r, c, self.board)
        legal_moves = []
        
        for move in raw_moves:
            temp_board = copy.deepcopy(self.board)
            temp_board[move[0]][move[1]] = temp_board[r][c]
            temp_board[r][c] = ' '
            if piece.upper() == 'P' and move == self.en_passant_target:
                temp_board[r][move[1]] = ' '
                
            if not self.in_check(side, temp_board):
                legal_moves.append(move)

        if piece.upper() == 'K' and not self.in_check(side, self.board) and (r, c) not in self.moved_pieces:
            enemy = 'B' if white else 'W'
            if (r, 7) not in self.moved_pieces and self.board[r][5] == ' ' and self.board[r][6] == ' ':
                if not self.is_square_attacked(r, 5, enemy, self.board) and not self.is_square_attacked(r, 6, enemy, self.board):
                    legal_moves.append((r, 6))
            if (r, 0) not in self.moved_pieces and self.board[r][1] == ' ' and self.board[r][2] == ' ' and self.board[r][3] == ' ':
                if not self.is_square_attacked(r, 3, enemy, self.board) and not self.is_square_attacked(r, 2, enemy, self.board):
                    legal_moves.append((r, 2))

        return legal_moves

    def verify_game_state(self):
        current_side = self.turn
        has_legal_moves = False
        for r in range(ROWS):
            for c in range(COLS):
                piece = self.board[r][c]
                if piece != ' ' and ((current_side == 'W' and piece.isupper()) or (current_side == 'B' and piece.islower())):
                    if len(self.get_legal_moves(r, c)) > 0:
                        has_legal_moves = True
                        break
        
        if not has_legal_moves:
            self.game_over = True
            if self.in_check(current_side, self.board):
                winner = "Black" if current_side == 'W' else "White"
                self.status_text = f"Checkmate! {winner} Wins!"
            else:
                self.status_text = "Stalemate! Game Draw."

    def execute_move(self, start, end):
        sr, sc = start
        er, ec = end
        piece = self.board[sr][sc]
        
        self.moved_pieces.add((sr, sc))

        if piece.upper() == 'P' and (er, ec) == self.en_passant_target:
            self.board[sr][ec] = ' '

        self.board[er][ec] = piece
        self.board[sr][sc] = ' '

        if piece.upper() == 'K' and abs(sc - ec) == 2:
            if ec == 6:
                self.board[er][5] = self.board[er][7]
                self.board[er][7] = ' '
                self.moved_pieces.add((er, 7))
            elif ec == 2:
                self.board[er][3] = self.board[er][0]
                self.board[er][0] = ' '
                self.moved_pieces.add((er, 0))

        if piece.upper() == 'P' and abs(sr - er) == 2:
            self.en_passant_target = ((sr + er) // 2, sc)
        else:
            self.en_passant_target = None

        if piece.upper() == 'P' and (er == 0 or er == 7):
            self.board[er][ec] = 'Q' if piece.isupper() else 'q'

        self.turn = 'B' if self.turn == 'W' else 'W'
        self.verify_game_state()

    def draw_board(self):
        king_in_check_pos = self.find_king(self.board, self.turn) if self.in_check(self.turn, self.board) else None
        
        for row in range(ROWS):
            for col in range(COLS):
                color = LIGHT_SQUARE if (row + col) % 2 == 0 else DARK_SQUARE
                
                if (row, col) == king_in_check_pos:
                    color = CHECK_COLOR
                elif self.selected_square == (row, col):
                    color = HIGHLIGHT_COLOR
                elif (row, col) in self.valid_moves:
                    color = VALID_MOVE_COLOR
                    
                pygame.draw.rect(WIN, color, (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))
                
                if (row, col) in self.valid_moves:
                    pygame.draw.circle(WIN, (100, 120, 80), (col * SQUARE_SIZE + SQUARE_SIZE//2, row * SQUARE_SIZE + SQUARE_SIZE//2), 6)

                piece = self.board[row][col]
                if piece != ' ':
                    symbol = PIECE_SYMBOLS[piece]
                    text_color = TEXT_WHITE if piece.isupper() else TEXT_BLACK
                    
                    # Highlight shape boundaries for visibility
                    text_surface = FONT.render(symbol, True, text_color)
                    text_rect = text_surface.get_rect(center=(col * SQUARE_SIZE + SQUARE_SIZE//2, row * SQUARE_SIZE + SQUARE_SIZE//2))
                    WIN.blit(text_surface, text_rect)
                    
        if self.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 190))
            WIN.blit(overlay, (0,0))
        # This belongs inside the draw_board(self) method under the game_over condition:
        if self.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 190))
            WIN.blit(overlay, (0, 0))
            text_surface = UI_FONT.render(self.status_text, True, (255, 255, 255))
            text_rect = text_surface.get_rect(center=(WIDTH // 2, HEIGHT // 2))
            WIN.blit(text_surface, text_rect)

    def handle_click(self):
        if self.game_over:
            return
            
        mouse_pos = pygame.mouse.get_pos()
        col, row = mouse_pos[0] // SQUARE_SIZE, mouse_pos[1] // SQUARE_SIZE
        piece = self.board[row][col]

        if (row, col) in self.valid_moves and self.selected_square:
            self.execute_move(self.selected_square, (row, col))
            self.selected_square = None
            self.valid_moves = []
        elif piece != ' ' and ((self.turn == 'W' and piece.isupper()) or (self.turn == 'B' and piece.islower())):
            self.selected_square = (row, col)
            self.valid_moves = self.get_legal_moves(row, col)
        else:
            self.selected_square = None
            self.valid_moves = []

def main():
    clock = pygame.time.Clock()
    game = ChessGame()
    running = True
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                game.handle_click()

        game.draw_board()
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
