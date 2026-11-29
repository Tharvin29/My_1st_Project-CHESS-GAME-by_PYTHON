
import sys
from PyQt5 import QtWidgets, uic
from PyQt5.QtGui import QFont
import Chess_PY

# Solid filled symbols for both White and Black pieces
PIECE_SYMBOLS = {
    "WK": "♚", "WQ": "♛", "WR": "♜", "WB": "♝", "WH": "♞", "WP": "♟",
    "BK": "♚", "BQ": "♛", "BR": "♜", "BB": "♝", "BH": "♞", "BP": "♟",
    ".": ""
}


class ChessSquare(QtWidgets.QPushButton):
    def __init__(self, x=0, y=0, parent=None):
        super().__init__(parent)
        self._x = x
        self._y = y
        self.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding,
            QtWidgets.QSizePolicy.Expanding
        )
        self.setFont(QFont("Segoe UI Symbol", 28))

    def get_coords(self):
        return self._x, self._y


class ChessWindow(QtWidgets.QDialog):
    def __init__(self):
        super().__init__()
        uic.loadUi("UI_files/chess_UI.ui", self)

        Chess_PY.init_grid()
        self.squares = {}
        self.selected = None

        self.build_board()
        self.refresh_board()

    def build_board(self):
        grid = self.boardWidget.layout()
        for row in range(8):
            for col in range(8):
                square = ChessSquare(col, row)
                square.clicked.connect(lambda _, s=square: self.on_square_clicked(s))
                grid.addWidget(square, row, col)
                self.squares[(row, col)] = square

    def refresh_board(self):
        turn_text = "White's Turn" if Chess_PY.turn == 1 else "Black's Turn"
        self.setWindowTitle(f"Chess Board - {turn_text}")

        for row in range(8):
            for col in range(8):
                square = self.squares[(row, col)]
                piece = Chess_PY.grid[row][col]
                square.setText(PIECE_SYMBOLS.get(piece, ""))

                # Pure white for White pieces, pure black for Black pieces
                text_color = "#FFFFFF" if piece.startswith("W") else "#000000"

                if self.selected == (row, col):
                    bg_color = "#D4AF37"  # Highlight selected square
                else:
                    bg_color = "#C8A27A" if (row + col) % 2 == 0 else "#7D5232"

                square.setStyleSheet(
                    f"background-color: {bg_color}; color: {text_color}; border: none;"
                )

    def on_square_clicked(self, square):
        col, row = square.get_coords()
        current_color = "W" if Chess_PY.turn == 1 else "B"

        if self.selected is None:
            piece = Chess_PY.grid[row][col]
            if piece != "." and piece[0] == current_color:
                self.selected = (row, col)
        else:
            src_row, src_col = self.selected
            if (row, col) != (src_row, src_col):
                if Chess_PY.validate_move(src_row, src_col, row, col):
                    Chess_PY.turn = 0 if Chess_PY.turn == 1 else 1
                    next_color = "W" if Chess_PY.turn == 1 else "B"
                    self.selected = None
                    self.refresh_board()

                    if Chess_PY.checkmate(next_color):
                        winner = "Black" if next_color == "W" else "White"
                        QtWidgets.QMessageBox.information(self, "Game Over", f"CHECKMATE! {winner} wins!")
                    elif Chess_PY.check(next_color):
                        target = "White" if next_color == "W" else "Black"
                        QtWidgets.QMessageBox.warning(self, "Check", f"CHECK on {target}!")
                    return

            self.selected = None

        self.refresh_board()


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = ChessWindow()
    window.show()
    sys.exit(app.exec_())