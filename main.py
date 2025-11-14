import numpy as np
import pygame
import sys
import math
import random

# Colors
BLUE = (0, 0, 128)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
YELLOW = (255, 255, 100)
WHITE = (255, 255, 255)
GRAY = (200, 200, 200)
DARK_GRAY = (100, 100, 100)

# Constants
ROW_COUNT = 6
COLUMN_COUNT = 7
PLAYER = 0
AI = 1
EMPTY = 0
PLAYER_PIECE = 1
AI_PIECE = 2
WINDOW_LENGTH = 4
SQUARESIZE = 100
width = COLUMN_COUNT * SQUARESIZE
height = (ROW_COUNT + 1) * SQUARESIZE
size = (width, height)
RADIUS = int(SQUARESIZE / 2 - 5)

# Initialize Pygame
pygame.init()
screen = pygame.display.set_mode(size)
pygame.display.set_caption("Connect 4")
font = pygame.font.SysFont("arial", 50)

# Create game board
def create_board():
    return np.zeros((ROW_COUNT, COLUMN_COUNT))

# Drop a piece in the board
def drop_piece(board, row, col, piece):
    board[row][col] = piece

# Check if column has space
def is_valid_location(board, col):
    return board[ROW_COUNT-1][col] == 0

# Get next available row in column
def get_next_open_row(board, col):
    for r in range(ROW_COUNT):
        if board[r][col] == 0:
            return r

# Check win condition
def winning_move(board, piece):
    # Horizontal
    for c in range(COLUMN_COUNT-3):
        for r in range(ROW_COUNT):
            if all(board[r][c+i] == piece for i in range(4)):
                return True
    # Vertical
    for c in range(COLUMN_COUNT):
        for r in range(ROW_COUNT-3):
            if all(board[r+i][c] == piece for i in range(4)):
                return True
    # Positive Diagonal
    for c in range(COLUMN_COUNT-3):
        for r in range(ROW_COUNT-3):
            if all(board[r+i][c+i] == piece for i in range(4)):
                return True
    # Negative Diagonal
    for c in range(COLUMN_COUNT-3):
        for r in range(3, ROW_COUNT):
            if all(board[r-i][c+i] == piece for i in range(4)):
                return True
    return False

# Draw the game board
def draw_board(board):
    for c in range(COLUMN_COUNT):
        for r in range(ROW_COUNT):
            pygame.draw.rect(screen, BLUE, (c*SQUARESIZE, r*SQUARESIZE+SQUARESIZE, SQUARESIZE, SQUARESIZE))
            pygame.draw.circle(screen, BLACK, (c*SQUARESIZE+SQUARESIZE//2, r*SQUARESIZE+SQUARESIZE+SQUARESIZE//2), RADIUS)

    for c in range(COLUMN_COUNT):
        for r in range(ROW_COUNT):
            if board[r][c] == PLAYER_PIECE:
                pygame.draw.circle(screen, RED, (c*SQUARESIZE+SQUARESIZE//2, height-(r*SQUARESIZE+SQUARESIZE//2)), RADIUS)
            elif board[r][c] == AI_PIECE:
                pygame.draw.circle(screen, YELLOW, (c*SQUARESIZE+SQUARESIZE//2, height-(r*SQUARESIZE+SQUARESIZE//2)), RADIUS)
    pygame.display.update()

# Display text on screen
def draw_text(text, y, color=WHITE, center=True, size=50):
    font = pygame.font.SysFont("arial", size)
    label = font.render(text, True, color)
    rect = label.get_rect(center=(width//2, y)) if center else label.get_rect(topleft=(10, y))
    screen.blit(label, rect)

# Create fancy button
def draw_button(rect, text, hover):
    color = DARK_GRAY if hover else GRAY
    pygame.draw.rect(screen, color, rect, border_radius=15)
    draw_text(text, rect.centery, center=True, size=30)

# Evaluate board window
def evaluate_window(window, piece):
    score = 0
    opp_piece = PLAYER_PIECE if piece == AI_PIECE else AI_PIECE

    if window.count(piece) == 4:
        score += 100
    elif window.count(piece) == 3 and window.count(EMPTY) == 1:
        score += 5
    elif window.count(piece) == 2 and window.count(EMPTY) == 2:
        score += 2
    if window.count(opp_piece) == 3 and window.count(EMPTY) == 1:
        score -= 4

    return score

# Score full board
def score_position(board, piece):
    score = 0
    center_array = [int(i) for i in list(board[:, COLUMN_COUNT // 2])]
    score += center_array.count(piece) * 3

    # Horizontal
    for r in range(ROW_COUNT):
        row_array = [int(i) for i in list(board[r, :])]
        for c in range(COLUMN_COUNT - 3):
            window = row_array[c:c + WINDOW_LENGTH]
            score += evaluate_window(window, piece)

    # Vertical
    for c in range(COLUMN_COUNT):
        col_array = [int(i) for i in list(board[:, c])]
        for r in range(ROW_COUNT - 3):
            window = col_array[r:r + WINDOW_LENGTH]
            score += evaluate_window(window, piece)

    # Diagonals
    for r in range(ROW_COUNT - 3):
        for c in range(COLUMN_COUNT - 3):
            window = [board[r + i][c + i] for i in range(WINDOW_LENGTH)]
            score += evaluate_window(window, piece)
            window = [board[r + 3 - i][c + i] for i in range(WINDOW_LENGTH)]
            score += evaluate_window(window, piece)
    return score

# Get all valid columns
def get_valid_locations(board):
    return [col for col in range(COLUMN_COUNT) if is_valid_location(board, col)]

# Check if board is terminal
def is_terminal_node(board):
    return winning_move(board, PLAYER_PIECE) or winning_move(board, AI_PIECE) or len(get_valid_locations(board)) == 0

# Minimax algorithm with alpha-beta pruning
def minimax(board, depth, alpha, beta, maximizingPlayer):
    valid_locations = get_valid_locations(board)
    terminal = is_terminal_node(board)
    if depth == 0 or terminal:
        if terminal:
            if winning_move(board, AI_PIECE):
                return (None, float('inf'))
            elif winning_move(board, PLAYER_PIECE):
                return (None, float('-inf'))
            else:
                return (None, 0)
        else:
            return (None, score_position(board, AI_PIECE))

    if maximizingPlayer:
        value = float('-inf')
        best_col = random.choice(valid_locations)
        for col in valid_locations:
            row = get_next_open_row(board, col)
            temp_board = board.copy()
            drop_piece(temp_board, row, col, AI_PIECE)
            new_score = minimax(temp_board, depth - 1, alpha, beta, False)[1]
            if new_score > value:
                value = new_score
                best_col = col
            alpha = max(alpha, value)
            if alpha >= beta:
                break
        return best_col, value
    else:
        value = float('inf')
        best_col = random.choice(valid_locations)
        for col in valid_locations:
            row = get_next_open_row(board, col)
            temp_board = board.copy()
            drop_piece(temp_board, row, col, PLAYER_PIECE)
            new_score = minimax(temp_board, depth - 1, alpha, beta, True)[1]
            if new_score < value:
                value = new_score
                best_col = col
            beta = min(beta, value)
            if alpha >= beta:
                break
        return best_col, value

# Show start menu
def show_menu():
    button_ai = pygame.Rect(width//2 - 120, height//2 - 60, 240, 60)
    button_user = pygame.Rect(width//2 - 120, height//2 + 20, 240, 60)

    while True:
        screen.fill(BLACK)
        draw_text("Connect 4", 100, WHITE)
        mouse = pygame.mouse.get_pos()
        click = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                click = True

        draw_button(button_ai, "Play vs AI", button_ai.collidepoint(mouse))
        draw_button(button_user, "Play vs Human", button_user.collidepoint(mouse))

        if button_ai.collidepoint(mouse) and click:
            return AI
        if button_user.collidepoint(mouse) and click:
            return PLAYER

        pygame.display.update()

# Main game loop
def main():
    mode = show_menu()
    board = create_board()
    draw_board(board)
    turn = random.randint(PLAYER, AI)
    game_over = False

    while not game_over:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()

            if event.type == pygame.MOUSEMOTION:
                pygame.draw.rect(screen, BLACK, (0, 0, width, SQUARESIZE))
                posx = event.pos[0]
                color = RED if turn == PLAYER else YELLOW
                pygame.draw.circle(screen, color, (posx, SQUARESIZE // 2), RADIUS)

            pygame.display.update()

            if event.type == pygame.MOUSEBUTTONDOWN:
                pygame.draw.rect(screen, BLACK, (0, 0, width, SQUARESIZE))
                posx = event.pos[0]
                col = posx // SQUARESIZE

                if is_valid_location(board, col):
                    row = get_next_open_row(board, col)
                    drop_piece(board, row, col, PLAYER_PIECE if turn == PLAYER else AI_PIECE)

                    if winning_move(board, PLAYER_PIECE if turn == PLAYER else AI_PIECE):
                        text = "Player 1 wins!" if turn == PLAYER else "Player 2 wins!" if mode == PLAYER else "AI wins!"
                        draw_text(text, 10, RED if turn == PLAYER else YELLOW, size=45)
                        game_over = True

                    draw_board(board)
                    turn = (turn + 1) % 2

        if not game_over and turn == AI and mode == AI:
            col, _ = minimax(board, 5, -math.inf, math.inf, True)
            if is_valid_location(board, col):
                row = get_next_open_row(board, col)
                drop_piece(board, row, col, AI_PIECE)

                if winning_move(board, AI_PIECE):
                    draw_text("AI wins!", 10, YELLOW, size=45)
                    game_over = True

                draw_board(board)
                turn = (turn + 1) % 2

        if game_over:
            pygame.display.update()
            pygame.time.wait(4000)
            main()

# Run the game
main()
