import asyncio
import pygame
import random

COLS = 10
ROWS = 20
PIXEL = 3
CELL = 12 * PIXEL
BOARD_WIDTH = COLS * CELL
SIDE_WIDTH = 170
WIDTH = BOARD_WIDTH + SIDE_WIDTH
HEIGHT = ROWS * CELL
CONTROLS_HEIGHT = 110
WINDOW_HEIGHT = HEIGHT + CONTROLS_HEIGHT
BACKGROUND = (58, 47, 69)
SIDE = (43, 34, 51)
GRID = (70, 58, 82)
TEXT = (246, 231, 207)
FALL_SPEED = 600
POP_TIME = 450

DUMPLING = [
    ".....DD.....",
    "....DWWD....",
    "...DSWSWD...",
    "..DDWWSWDD..",
    ".DWWWWWWWWD.",
    "DWWWWWWWWWWD",
    "DWWEWWWWEWWD",
    "DWPWDWWDWPWD",
    "DWWWWDDWWWWD",
    ".DWWWWWWWWD.",
    "..DSSSSSSD..",
    "...DDDDDD...",
]

COLORS = {
    "D": (107, 74, 58),
    "W": (246, 231, 207),
    "S": (217, 180, 143),
    "E": (43, 34, 51),
    "P": (245, 154, 168),
}

SHAPES = [
    [(0, 0), (1, 0), (2, 0), (3, 0)],
    [(0, 0), (1, 0), (0, 1), (1, 1)],
    [(0, 1), (1, 1), (2, 1), (1, 0)],
    [(0, 0), (0, 1), (1, 1), (2, 1)],
    [(2, 0), (0, 1), (1, 1), (2, 1)],
    [(1, 0), (2, 0), (0, 1), (1, 1)],
    [(0, 0), (1, 0), (1, 1), (2, 1)],
]

DOUGH = [
    (150, 214, 235),
    (246, 231, 207),
    (205, 170, 235),
    (248, 190, 130),
    (160, 180, 245),
    (170, 220, 160),
    (250, 170, 175),
]

POINTS = [0, 100, 300, 500, 800]

pygame.init() # Starts Pygame
screen = pygame.display.set_mode((WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Dumpling Drop")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 28)
small_font = pygame.font.Font(None, 20)
big_font = pygame.font.Font(None, 56)

def make_sprite(dough):
    sprite = pygame.Surface((CELL, CELL), pygame.SRCALPHA)
    palette = dict(COLORS)
    palette["W"] = dough
    palette["S"] = (max(dough[0] - 35, 0), max(dough[1] - 35, 0), max(dough[2] - 35, 0))
    for row_number in range(12):
        for col_number in range(12):
            letter = DUMPLING[row_number][col_number]
            if letter != ".":
                pygame.draw.rect(sprite, palette[letter], (col_number * PIXEL, row_number * PIXEL, PIXEL, PIXEL))
    return sprite

SPRITES = []
for dough in DOUGH:
    SPRITES.append(make_sprite(dough))

def draw_board():
    for col in range(COLS):
        for row in range(ROWS):
            pygame.draw.rect(screen, GRID, (col * CELL, row * CELL, CELL, CELL), 1)

def draw_dumpling(col, row, kind):
    screen.blit(SPRITES[kind - 1], (col * CELL, row * CELL))

def create_board():
    board = []
    for row in range(ROWS):
        new_row = []
        for col in range(COLS):
            new_row.append(0)
        board.append(new_row)
    return board

def draw_landed(board, popping_rows):
    for row in range(ROWS):
        if row in popping_rows:
            continue
        for col in range(COLS):
            if board[row][col] != 0:
                draw_dumpling(col, row, board[row][col])

def draw_piece(shape, col, row, kind):
    for offset_col, offset_row in shape:
        draw_dumpling(col + offset_col, row + offset_row, kind)

def can_move(shape, col, row, board):
    for offset_col, offset_row in shape:
        cell_col = col + offset_col
        cell_row = row + offset_row
        if cell_col < 0 or cell_col >= COLS:
            return False
        if cell_row >= ROWS:
            return False
        if board[cell_row][cell_col] != 0:
            return False
    return True

def rotate_piece(shape):
    max_row = 0
    for offset_col, offset_row in shape:
        if offset_row > max_row:
            max_row = offset_row
    rotated = []
    for offset_col, offset_row in shape:
        rotated.append((max_row - offset_row, offset_col))
    return rotated

def land_piece(shape, col, row, kind, board):
    for offset_col, offset_row in shape:
        board[row + offset_row][col + offset_col] = kind

def new_kind():
    return random.randint(1, len(SHAPES))

def find_full_rows(board):
    full_rows = []
    for row in range(ROWS):
        if 0 not in board[row]:
            full_rows.append(row)
    return full_rows

def clear_rows(board, full_rows):
    kept = []
    for row in range(ROWS):
        if row not in full_rows:
            kept.append(board[row])
    while len(kept) < ROWS:
        empty_row = []
        for col in range(COLS):
            empty_row.append(0)
        kept.insert(0, empty_row)
    return kept

def make_burst(board, rows):
    particles = []
    for row in rows:
        for col in range(COLS):
            color = DOUGH[board[row][col] - 1]
            center_x = col * CELL + CELL // 2
            center_y = row * CELL + CELL // 2
            for count in range(8):
                speed_x = random.uniform(-4, 4)
                speed_y = random.uniform(-6, 1)
                particles.append([center_x, center_y, speed_x, speed_y, color])
    return particles

def draw_pop(board, rows, pop_timer, particles):
    progress = pop_timer / POP_TIME
    if progress < 0.4:
        swell = progress / 0.4
        width = int(CELL * (1 + 0.4 * swell))
        height = int(CELL * (1 - 0.25 * swell))
        for row in rows:
            for col in range(COLS):
                sprite = pygame.transform.scale(SPRITES[board[row][col] - 1], (width, height))
                left = col * CELL + (CELL - width) // 2
                top = row * CELL + (CELL - height) // 2
                screen.blit(sprite, (left, top))
    else:
        size = max(2, int(9 * (1 - progress) / 0.6))
        for particle in particles:
            particle[0] = particle[0] + particle[2]
            particle[1] = particle[1] + particle[3]
            particle[3] = particle[3] + 0.3
            pygame.draw.rect(screen, particle[4], (int(particle[0]), int(particle[1]), size, size))

def draw_text(text, x, y, used_font):
    image = used_font.render(text, True, TEXT)
    screen.blit(image, (x, y))

def draw_side(score, lines, level, next_kind):
    left = BOARD_WIDTH
    pygame.draw.rect(screen, SIDE, (left, 0, SIDE_WIDTH, HEIGHT))
    draw_text("Score", left + 20, 20, font)
    draw_text(str(score), left + 20, 50, font)
    draw_text("Rows", left + 20, 100, font)
    draw_text(str(lines), left + 20, 130, font)
    draw_text("Level", left + 20, 180, font)
    draw_text(str(level), left + 20, 210, font)
    draw_text("Next", left + 20, 270, font)
    for offset_col, offset_row in SHAPES[next_kind - 1]:
        screen.blit(SPRITES[next_kind - 1], (left + 13 + offset_col * CELL, 310 + offset_row * CELL))
    draw_text("Arrows also work", left + 20, 600, small_font)
    draw_text("Space drops now", left + 20, 625, small_font)

def draw_game_over():
    shade = pygame.Surface((BOARD_WIDTH, HEIGHT), pygame.SRCALPHA)
    shade.fill((20, 15, 25, 190))
    screen.blit(shade, (0, 0))
    title = big_font.render("Game Over", True, TEXT)
    hint = font.render("Tap here to play again", True, TEXT)
    screen.blit(title, ((BOARD_WIDTH - title.get_width()) // 2, HEIGHT // 2 - 40))
    screen.blit(hint, ((BOARD_WIDTH - hint.get_width()) // 2, HEIGHT // 2 + 20))

BUTTON_NAMES = ["left", "rotate", "down", "right", "drop"]
BUTTON_LABELS = {
    "left": "<",
    "rotate": "Turn",
    "down": "v",
    "right": ">",
    "drop": "Drop",
}
KEY_ACTIONS = {
    pygame.K_LEFT: "left",
    pygame.K_RIGHT: "right",
    pygame.K_DOWN: "down",
    pygame.K_UP: "rotate",
    pygame.K_SPACE: "drop",
}
BUTTONS = {}
button_width = WIDTH // len(BUTTON_NAMES)
button_index = 0
for name in BUTTON_NAMES:
    BUTTONS[name] = pygame.Rect(button_index * button_width + 4, HEIGHT + 8, button_width - 8, CONTROLS_HEIGHT - 16)
    button_index = button_index + 1

def button_at(position):
    for name in BUTTON_NAMES:
        if BUTTONS[name].collidepoint(position):
            return name
    return None

def draw_controls(held):
    pygame.draw.rect(screen, SIDE, (0, HEIGHT, WIDTH, CONTROLS_HEIGHT))
    for name in BUTTON_NAMES:
        area = BUTTONS[name]
        color = GRID
        if name == held:
            color = (110, 90, 130)
        pygame.draw.rect(screen, color, area, border_radius=12)
        label = font.render(BUTTON_LABELS[name], True, TEXT)
        screen.blit(label, label.get_rect(center=area.center))

def fall_speed_for(level):
    return max(80, FALL_SPEED - (level - 1) * 50)

async def main():
    board = create_board()
    kind = new_kind()
    next_kind = new_kind()
    piece = SHAPES[kind - 1]
    piece_col = 3
    piece_row = 0
    fall_timer = 0
    score = 0
    lines = 0
    level = 1
    popping_rows = []
    pop_timer = 0
    particles = []
    move_timer = 0
    held = None
    game_over = False
    running = True

    while running:
        elapsed = clock.tick(60)
        actions = []

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if game_over and event.key == pygame.K_RETURN:
                    actions.append("restart")
                elif not game_over and event.key in KEY_ACTIONS:
                    actions.append(KEY_ACTIONS[event.key])
            elif event.type == pygame.FINGERDOWN or (event.type == pygame.MOUSEBUTTONDOWN and not event.touch):
                if event.type == pygame.FINGERDOWN:
                    position = (event.x * WIDTH, event.y * WINDOW_HEIGHT)
                else:
                    position = event.pos
                if game_over:
                    actions.append("restart")
                else:
                    held = button_at(position)
                    if held is not None:
                        actions.append(held)
            elif event.type == pygame.FINGERUP or event.type == pygame.MOUSEBUTTONUP:
                held = None

        for action in actions:
            if action == "restart" and game_over:
                board = create_board()
                kind = new_kind()
                next_kind = new_kind()
                piece = SHAPES[kind - 1]
                piece_col = 3
                piece_row = 0
                fall_timer = 0
                score = 0
                lines = 0
                level = 1
                held = None
                game_over = False
            elif len(popping_rows) == 0 and not game_over:
                move_timer = 0
                if action == "left" and can_move(piece, piece_col - 1, piece_row, board):
                    piece_col = piece_col - 1
                elif action == "right" and can_move(piece, piece_col + 1, piece_row, board):
                    piece_col = piece_col + 1
                elif action == "down" and can_move(piece, piece_col, piece_row + 1, board):
                    piece_row = piece_row + 1
                    score = score + 1
                elif action == "rotate":
                    turned = rotate_piece(piece)
                    for kick in [0, -1, 1, -2, 2]:
                        if can_move(turned, piece_col + kick, piece_row, board):
                            piece = turned
                            piece_col = piece_col + kick
                            break
                elif action == "drop":
                    while can_move(piece, piece_col, piece_row + 1, board):
                        piece_row = piece_row + 1
                        score = score + 2
                    fall_timer = fall_speed_for(level)

        if len(popping_rows) > 0:
            pop_timer = pop_timer + elapsed
            if pop_timer >= POP_TIME:
                board = clear_rows(board, popping_rows)
                cleared = len(popping_rows)
                score = score + POINTS[cleared] * level
                lines = lines + cleared
                level = 1 + lines // 10
                popping_rows = []
                particles = []
                pop_timer = 0
                if not can_move(piece, piece_col, piece_row, board):
                    game_over = True
        elif not game_over:
            keys = pygame.key.get_pressed()
            holding = held
            if keys[pygame.K_LEFT]:
                holding = "left"
            elif keys[pygame.K_RIGHT]:
                holding = "right"
            elif keys[pygame.K_DOWN]:
                holding = "down"
            if holding == "left" or holding == "right" or holding == "down":
                move_timer = move_timer + elapsed
                if move_timer >= 200:
                    move_timer = 140
                    if holding == "left" and can_move(piece, piece_col - 1, piece_row, board):
                        piece_col = piece_col - 1
                    elif holding == "right" and can_move(piece, piece_col + 1, piece_row, board):
                        piece_col = piece_col + 1
                    elif holding == "down" and can_move(piece, piece_col, piece_row + 1, board):
                        piece_row = piece_row + 1
                        score = score + 1
                        fall_timer = 0
            else:
                move_timer = 0

            fall_timer = fall_timer + elapsed
            if fall_timer >= fall_speed_for(level):
                fall_timer = 0
                if can_move(piece, piece_col, piece_row + 1, board):
                    piece_row = piece_row + 1
                else:
                    land_piece(piece, piece_col, piece_row, kind, board)
                    kind = next_kind
                    next_kind = new_kind()
                    piece = SHAPES[kind - 1]
                    piece_col = 3
                    piece_row = 0
                    full_rows = find_full_rows(board)
                    if len(full_rows) > 0:
                        popping_rows = full_rows
                        pop_timer = 0
                        particles = make_burst(board, full_rows)
                    elif not can_move(piece, piece_col, piece_row, board):
                        game_over = True

        screen.fill(BACKGROUND)
        draw_board()
        draw_landed(board, popping_rows)
        if len(popping_rows) > 0:
            draw_pop(board, popping_rows, pop_timer, particles)
        elif not game_over:
            draw_piece(piece, piece_col, piece_row, kind)
        draw_side(score, lines, level, next_kind)
        if game_over:
            draw_game_over()
        draw_controls(held)
        pygame.display.flip()
        await asyncio.sleep(0)

    pygame.quit()

asyncio.run(main())
