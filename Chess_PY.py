
grid = [['.' for _ in range(8)] for _ in range(8)]
turn = 1
king_moved = {'W': False, 'B': False}
rook_moved = {(0, 0): False, (0, 7): False, (7, 0): False, (7, 7): False}
en_passant_target = None


def init_grid():
    global grid, turn, king_moved, rook_moved, en_passant_target
    grid = [['.' for _ in range(8)] for _ in range(8)]
    turn = 1
    king_moved = {'W': False, 'B': False}
    rook_moved = {(0, 0): False, (0, 7): False, (7, 0): False, (7, 7): False}
    en_passant_target = None

    arr = ["R", "H", "B", "Q", "K", "B", "H", "R"]
    for x in range(8):
        grid[0][x] = 'B' + arr[x]
        grid[1][x] = 'BP'
        grid[6][x] = 'WP'
        grid[7][x] = 'W' + arr[x]


def print_grid():
    for row in grid:
        print(row)


def direction(x, y, ex, ey):
    val1 = 1 if ex > x else (-1 if ex < x else 0)
    val2 = 1 if ey > y else (-1 if ey < y else 0)
    return val1, val2


def obstructed(x, y, ex, ey):
    dirx, diry = direction(x, y, ex, ey)
    stx, sty = x + dirx, y + diry
    while stx != ex or sty != ey:
        if grid[stx][sty] != '.':
            return False
        stx += dirx
        sty += diry
    return True


def straight(x, y, ex, ey):
    return (x == ex or y == ey) and obstructed(x, y, ex, ey)


def diagonal(x, y, ex, ey):
    return abs(x - ex) == abs(y - ey) and obstructed(x, y, ex, ey)


def lmove(x, y, ex, ey):
    return (abs(x - ex), abs(y - ey)) in [(2, 1), (1, 2)]


def can_castle(color, x, y, ex, ey):
    home_row = 7 if color == 'W' else 0
    if x != home_row or ex != home_row or abs(ey - y) != 2 or grid[ex][ey] != '.':
        return False
    if king_moved[color]:
        return False

    step = 1 if ey > y else -1
    rook_col = 7 if step == 1 else 0

    if rook_moved[(x, rook_col)] or grid[x][rook_col] != color + 'R':
        return False

    # Every square between King and Rook must be empty
    for col in range(min(y, rook_col) + 1, max(y, rook_col)):
        if grid[x][col] != '.':
            return False

    # King cannot start in check, pass through check, or land in check
    if check(color):
        return False
    for test_col in (y + step, ey):
        grid[x][test_col] = color + 'K'
        grid[x][y] = '.'
        in_check = check(color)
        grid[x][y] = color + 'K'
        grid[x][test_col] = '.'
        if in_check:
            return False

    return True


def movable(coin, x, y, ex, ey):
    color = coin[0]
    piece = coin[1]

    if piece == 'P':  # Pawn
        step = 1 if color == 'B' else -1
        start_row = 1 if color == 'B' else 6

        # 1 square forward into an empty square
        if ex == x + step and ey == y and grid[ex][ey] == '.':
            return True

        # 2 squares forward on the pawn's 1st move (both squares must be empty)
        if x == start_row and ex == x + 2 * step and ey == y and grid[x + step][y] == '.' and grid[ex][ey] == '.':
            return True

        # Diagonal capture of an enemy piece
        if ex == x + step and abs(ey - y) == 1 and grid[ex][ey] != '.' and grid[ex][ey][0] != color:
            return True

        # En passant capture
        if ex == x + step and abs(ey - y) == 1 and (ex, ey) == en_passant_target and grid[ex][ey] == '.':
            return True

        return False

    elif piece == 'Q':  # Queen
        return straight(x, y, ex, ey) or diagonal(x, y, ex, ey)

    elif piece == 'R':  # Rook
        return straight(x, y, ex, ey)

    elif piece == 'H':  # Knight
        return lmove(x, y, ex, ey)

    elif piece == 'B':  # Bishop
        return diagonal(x, y, ex, ey)

    elif piece == 'K':  # King
        if (straight(x, y, ex, ey) or diagonal(x, y, ex, ey)) and abs(x - ex) <= 1 and abs(y - ey) <= 1:
            return True
        return can_castle(color, x, y, ex, ey)

    return False


def find_king(color):
    target = color + 'K'
    for r in range(8):
        for c in range(8):
            if grid[r][c] == target:
                return r, c
    return None


def check(color):
    king_pos = find_king(color)
    if king_pos is None:
        return False
    kx, ky = king_pos
    enemy = 'B' if color == 'W' else 'W'

    for r in range(8):
        for c in range(8):
            if grid[r][c][0] == enemy:
                if movable(grid[r][c], r, c, kx, ky):
                    return True
    return False


def checkmate(color):
    if not check(color):
        return False

    # Test every possible move by every piece of 'color' (King escape, capture, or block)
    for r in range(8):
        for c in range(8):
            if grid[r][c][0] == color:
                for er in range(8):
                    for ec in range(8):
                        if grid[er][ec][0] == color:
                            continue
                        if movable(grid[r][c], r, c, er, ec):
                            saved_src, saved_dst = grid[r][c], grid[er][ec]
                            is_ep = (saved_src[1] == 'P' and (er, ec) == en_passant_target and saved_dst == '.')
                            saved_ep = grid[r][ec] if is_ep else None

                            grid[er][ec] = saved_src
                            grid[r][c] = '.'
                            if is_ep:
                                grid[r][ec] = '.'

                            still_in_check = check(color)

                            # Undo test move
                            grid[r][c], grid[er][ec] = saved_src, saved_dst
                            if is_ep:
                                grid[r][ec] = saved_ep

                            if not still_in_check:
                                return False  # Found a legal escape move
    return True  # No legal moves can save the King


def validate_move(x, y, ex, ey):
    global turn, grid, en_passant_target
    coin = grid[x][y]
    end_coin = grid[ex][ey]
    color = 'W' if turn == 1 else 'B'

    if coin == '.' or coin[0] != color or end_coin[0] == color:
        print("Invalid Move: Wrong piece or destination!")
        return False

    if movable(coin, x, y, ex, ey):
        is_en_passant = (coin[1] == 'P' and (ex, ey) == en_passant_target and end_coin == '.')
        is_castling = (coin[1] == 'K' and x == ex and abs(ey - y) == 2)

        # Save extra state in case we must undo due to check
        captured_ep = grid[x][ey] if is_en_passant else None
        if is_castling:
            rook_col = 7 if ey > y else 0
            new_rook_col = ey - 1 if ey > y else ey + 1
            rook_piece = grid[x][rook_col]

        # Apply move
        grid[ex][ey] = coin
        grid[x][y] = '.'
        if is_en_passant:
            grid[x][ey] = '.'  # Remove the enemy pawn that was passed
        elif is_castling:
            grid[x][new_rook_col] = rook_piece
            grid[x][rook_col] = '.'

        # Undo everything if this leaves or puts your own King in check
        if check(color):
            grid[x][y] = coin
            grid[ex][ey] = end_coin
            if is_en_passant:
                grid[x][ey] = captured_ep
            elif is_castling:
                grid[x][rook_col] = rook_piece
                grid[x][new_rook_col] = '.'
            print("Invalid Move: Your King is in check!")
            return False

        # Update castling rights
        if coin[1] == 'K':
            king_moved[color] = True
        if (x, y) in rook_moved:
            rook_moved[(x, y)] = True
        if (ex, ey) in rook_moved:
            rook_moved[(ex, ey)] = True

        # Set or clear en passant target for the very next turn
        if coin[1] == 'P' and abs(ex - x) == 2:
            en_passant_target = ((x + ex) // 2, y)
        else:
            en_passant_target = None

        # Auto-promote Pawn to Queen on the last row
        if coin == 'WP' and ex == 0:
            grid[ex][ey] = 'WQ'
        elif coin == 'BP' and ex == 7:
            grid[ex][ey] = 'BQ'

        return True
    else:
        print("Invalid Move: Given end not reachable!")
        return False


def move():
    global turn
    print("White's move:" if turn == 1 else "Black's move:")
    x, y = map(int, input("Enter the Start Points: ").split())
    ex, ey = map(int, input("Enter the End Points: ").split())
    if validate_move(x, y, ex, ey):
        turn = 0 if turn == 1 else 1
        next_color = 'W' if turn == 1 else 'B'
        if checkmate(next_color):
            print(f"CHECKMATE! {'Black' if next_color == 'W' else 'White'} wins!")
            exit()
        elif check(next_color):
            print(f"CHECK on {'White' if next_color == 'W' else 'Black'}!")


if __name__ == "__main__":
    init_grid()
    while True:
        move()
        print_grid()
        
#--------------ITS COMPLETED-----------------------
