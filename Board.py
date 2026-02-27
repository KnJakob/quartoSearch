from Piece import Piece


class Board:
    SIZE = 4

    def __init__(self):
        # Initialisiere 4x4 Board mit leeren Feldern
        self.field = [[None for _ in range(self.SIZE)] for _ in range(self.SIZE)]

    def clone(self):
        """Erstellt eine flache Kopie des Brettes fuer Suchalgorithmen."""
        board_copy = Board()
        board_copy.field = [row[:] for row in self.field]
        return board_copy

    def printBoard(self):
        """Gibt das aktuelle Brett in der Konsole aus."""
        print("\n--- Aktuelles Brett: ---")
        print("     0    1    2    3")
        for i in range(self.SIZE):
            row_cells = []
            for j in range(self.SIZE):
                if self.field[i][j] is None:
                    cell = ".."
                else:
                    cell = str(self.field[i][j])
                row_cells.append(f"[{cell}]")
            print(f"{i}   " + " ".join(row_cells))
        print(
            "Legende: Farbe ueber Textfarbe (hellpink/braun), G/K=Groesse, Symbol=Form+Fuellung"
        )
        print("---                    ---\n")

    def _is_valid_position(self, i, j):
        return 0 <= i < self.SIZE and 0 <= j < self.SIZE

    def doMove(self, piece, i, j):
        """
        Platziert ein Piece auf dem Brett an Position (i, j).

        Args:
            piece: Das Piece-Objekt, das platziert werden soll
            i: Zeilenindex (0-3)
            j: Spaltenindex (0-3)

        Returns:
            True, wenn der Zug erfolgreich war, False wenn Feld bereits besetzt ist
        """
        return self.place_piece(piece, i, j)

    def place_piece(self, piece, i, j):
        """Seiteneffektarme Variante von doMove, geeignet fuer Suchalgorithmen."""
        if not self._is_valid_position(i, j):
            return False

        if self.field[i][j] is not None:
            return False

        self.field[i][j] = piece
        return True

    def undoMove(self, i, j):
        """Entfernt das Piece von (i, j) und gibt es zurueck."""
        if not self._is_valid_position(i, j):
            return None

        piece = self.field[i][j]
        self.field[i][j] = None
        return piece

    def get_empty_fields(self):
        """Alle freien Felder als Liste von (i, j)."""
        fields = []
        for i in range(self.SIZE):
            for j in range(self.SIZE):
                if self.field[i][j] is None:
                    fields.append((i, j))
        return fields

    def is_full(self):
        """True, wenn keine freien Felder mehr vorhanden sind."""
        return len(self.get_empty_fields()) == 0

    def _line_has_shared_feature(self, line):
        """
        True, wenn alle vier Pieces in einer Linie mindestens ein gemeinsames
        Attribut teilen.
        """
        if any(piece is None for piece in line):
            return False

        attrs = ("categoryA", "categoryB", "categoryC", "categoryD")
        for attr in attrs:
            values = {getattr(piece, attr) for piece in line}
            if len(values) == 1:
                return True
        return False

    def has_quarto(self):
        """Prueft alle Zeilen, Spalten und Diagonalen auf Quarto."""
        lines = []

        # Zeilen
        lines.extend(self.field)

        # Spalten
        for col in range(self.SIZE):
            lines.append([self.field[row][col] for row in range(self.SIZE)])

        # Diagonalen
        lines.append([self.field[i][i] for i in range(self.SIZE)])
        lines.append([self.field[i][self.SIZE - 1 - i] for i in range(self.SIZE)])

        return any(self._line_has_shared_feature(line) for line in lines)

    def to_key(self):
        """Hash-freundliche Board-Repräsentation fuer Transposition Tables."""
        key = []
        for row in self.field:
            for piece in row:
                key.append(-1 if piece is None else piece.id)
        return tuple(key)

    def _transform_coords(self, i, j, transform_id):
        """Koordinatentransformation fuer 8 Brettsymmetrien."""
        n = self.SIZE
        if transform_id == 0:  # identity
            return i, j
        if transform_id == 1:  # rotate 90
            return j, n - 1 - i
        if transform_id == 2:  # rotate 180
            return n - 1 - i, n - 1 - j
        if transform_id == 3:  # rotate 270
            return n - 1 - j, i
        if transform_id == 4:  # mirror vertical
            return i, n - 1 - j
        if transform_id == 5:  # mirror + rotate 90
            return n - 1 - j, n - 1 - i
        if transform_id == 6:  # mirror + rotate 180
            return n - 1 - i, j
        if transform_id == 7:  # mirror + rotate 270
            return j, i
        return i, j

    def canonical_key(self):
        """Kanonischer Schluessel ueber alle 8 Brettsymmetrien."""
        n = self.SIZE
        keys = []
        for transform_id in range(8):
            transformed = [-1] * (n * n)
            for i in range(n):
                for j in range(n):
                    ti, tj = self._transform_coords(i, j, transform_id)
                    piece = self.field[i][j]
                    transformed[ti * n + tj] = -1 if piece is None else piece.id
            keys.append(tuple(transformed))
        return min(keys)
