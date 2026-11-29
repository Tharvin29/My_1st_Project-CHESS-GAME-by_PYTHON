
        
grid = [['.' for _ in range(8)] for _ in range(8)]
turn = 1


def init_grid():
    global grid, turn
    grid = [['.' for _ in range(8)] for _ in range(8)]
    turn = 1
    arr = ["R", "H", "B", "K", "Q", "B", "H", "R"]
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
        return (straight(x, y, ex, ey) or diagonal(x, y, ex, ey)) and abs(x - ex) <= 1 and abs(y - ey) <= 1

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
                            grid[er][ec] = saved_src
                            grid[r][c] = '.'
                            still_in_check = check(color)
                            # Undo test move
                            grid[r][c], grid[er][ec] = saved_src, saved_dst
                            if not still_in_check:
                                return False         # Found a legal escape move
    return True           # No legal moves can save the King


def validate_move(x, y, ex, ey):
    global turn, grid
    coin = grid[x][y]
    end_coin = grid[ex][ey]
    color = 'W' if turn == 1 else 'B'

    if coin == '.' or coin[0] != color or end_coin[0] == color:
        print("Invalid Move: Wrong piece or destination!")
        return False

    if movable(coin, x, y, ex, ey):
        grid[ex][ey] = coin
        grid[x][y] = '.'

        # Undo if this move leaves or puts your own King in check
        if check(color):
            grid[x][y] = coin
            grid[ex][ey] = end_coin
            print("Invalid Move: Your King is in check!")
            return False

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
            
            
            
    
    