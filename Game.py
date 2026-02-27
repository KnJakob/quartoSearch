from Board import Board
from Piece import Piece


class Game:
    PHASE_GIVE = "give"
    PHASE_PLACE = "place"

    def __init__(self):
        """
        Initialisiert ein neues Quarto-Spiel.
        Erstellt ein Board und 16 unterschiedliche Pieces mit allen möglichen
        Kombinationen von 4 boolean Attributen.
        """
        self.board = Board()
        self.pieces = self._createPieces()
        self.pieces_by_id = {piece.id: piece for piece in self.pieces}

        # Such-freundlicher Spielzustand
        self.remaining_piece_ids = set(self.pieces_by_id.keys())
        self.forced_piece_id = None
        self.phase = self.PHASE_GIVE
        self.player_to_move = 0
        self.winner = None
        self.game_over = False

        # Stack fuer make/undo (wichtig fuer Minimax)
        self._history = []

    def _createPieces(self):
        """
        Erstellt 16 unterschiedliche Pieces mit allen möglichen Kombinationen
        der 4 boolean Attribute (2^4 = 16 Kombinationen).

        Returns:
            Liste mit 16 Piece-Objekten
        """
        pieces = []

        # Iteriere durch alle 16 Kombinationen (0 bis 15)
        for num in range(16):
            # Konvertiere die Zahl zu 4 Bits
            categoryA = bool((num >> 3) & 1)  # Bit 3
            categoryB = bool((num >> 2) & 1)  # Bit 2
            categoryC = bool((num >> 1) & 1)  # Bit 1
            categoryD = bool(num & 1)  # Bit 0

            piece = Piece(categoryA, categoryB, categoryC, categoryD, piece_id=num)
            pieces.append(piece)

        return pieces

    def getPieces(self):
        """Gibt die Liste aller Pieces zurück."""
        return self.pieces

    def clone(self):
        """Kopie des aktuellen Zustands, falls Suche mit State-Copy arbeiten soll."""
        game_copy = Game()
        game_copy.board = self.board.clone()
        game_copy.pieces = self.pieces
        game_copy.pieces_by_id = self.pieces_by_id
        game_copy.remaining_piece_ids = set(self.remaining_piece_ids)
        game_copy.forced_piece_id = self.forced_piece_id
        game_copy.phase = self.phase
        game_copy.player_to_move = self.player_to_move
        game_copy.winner = self.winner
        game_copy.game_over = self.game_over
        game_copy._history = []
        return game_copy

    def get_piece(self, piece_id):
        return self.pieces_by_id[piece_id]

    def get_available_pieces(self):
        return [
            self.pieces_by_id[piece_id] for piece_id in sorted(self.remaining_piece_ids)
        ]

    def legal_actions(self):
        """
        Liefert legale Aktionen je nach Phase:
        - give: piece_id
        - place: (i, j)
        """
        if self.game_over:
            return []

        if self.phase == self.PHASE_GIVE:
            return sorted(self.remaining_piece_ids)

        if self.phase == self.PHASE_PLACE:
            return self.board.get_empty_fields()

        return []

    def apply_action(self, action):
        """
        Fuehrt einen Zug aus und speichert Undo-Informationen.
        Geeignet fuer Minimax (make/undo).
        """
        if self.game_over:
            return False

        if self.phase == self.PHASE_GIVE:
            piece_id = action
            if piece_id not in self.remaining_piece_ids:
                return False

            self._history.append(
                {
                    "kind": self.PHASE_GIVE,
                    "phase": self.phase,
                    "player_to_move": self.player_to_move,
                    "forced_piece_id": self.forced_piece_id,
                    "winner": self.winner,
                    "game_over": self.game_over,
                    "piece_id": piece_id,
                }
            )

            self.remaining_piece_ids.remove(piece_id)
            self.forced_piece_id = piece_id
            self.phase = self.PHASE_PLACE
            self.player_to_move = 1 - self.player_to_move
            return True

        if self.phase == self.PHASE_PLACE:
            if self.forced_piece_id is None:
                return False

            if not isinstance(action, tuple) or len(action) != 2:
                return False

            i, j = action
            piece = self.get_piece(self.forced_piece_id)
            if not self.board.place_piece(piece, i, j):
                return False

            self._history.append(
                {
                    "kind": self.PHASE_PLACE,
                    "phase": self.phase,
                    "player_to_move": self.player_to_move,
                    "forced_piece_id": self.forced_piece_id,
                    "winner": self.winner,
                    "game_over": self.game_over,
                    "position": (i, j),
                }
            )

            if self.board.has_quarto():
                self.winner = self.player_to_move
                self.game_over = True
                return True

            if self.board.is_full():
                self.winner = None
                self.game_over = True
                return True

            # Nach dem Platzieren waehlt derselbe Spieler den naechsten Stein.
            self.forced_piece_id = None
            self.phase = self.PHASE_GIVE
            return True

        return False

    def undo_action(self):
        """Macht die letzte Aktion rueckgaengig."""
        if not self._history:
            return False

        prev = self._history.pop()
        self.phase = prev["phase"]
        self.player_to_move = prev["player_to_move"]
        self.forced_piece_id = prev["forced_piece_id"]
        self.winner = prev["winner"]
        self.game_over = prev["game_over"]

        if prev["kind"] == self.PHASE_GIVE:
            self.remaining_piece_ids.add(prev["piece_id"])
            return True

        if prev["kind"] == self.PHASE_PLACE:
            i, j = prev["position"]
            self.board.undoMove(i, j)
            return True

        return False

    def is_terminal(self):
        return self.game_over

    def state_key(self):
        """
        Hash-freundlicher Schluessel fuer Transposition Tables.
        Kann direkt als Dict-Key genutzt werden.
        """
        return (
            self.board.canonical_key(),
            tuple(sorted(self.remaining_piece_ids)),
            self.forced_piece_id,
            self.phase,
            self.player_to_move,
        )

    def printPieces(self):
        """Gibt alle 16 Pieces übersichtlich aus."""
        print("\n--- Alle verfügbaren Pieces: ---")
        for i, piece in enumerate(self.pieces):
            print(
                f"({i:2d}): {piece.visual_token()} -> {piece.description()} (bits={piece.bit_code()})"
            )
        print("---                           ---\n")

    def printGameState(self):
        """Gibt den aktuellen Spielzustand aus (Board und verfügbare Pieces)."""
        self.board.printBoard()
        print(
            f"phase={self.phase}, player_to_move={self.player_to_move}, forced_piece_id={self.forced_piece_id}"
        )
        print(f"remaining={sorted(self.remaining_piece_ids)}")
        self.printPieces()
