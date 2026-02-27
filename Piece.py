class Piece:
    def __init__(self, categoryA, categoryB, categoryC, categoryD, piece_id=None):
        """
        Erstellt ein Quarto-Piece mit vier boolean Attributen.

        Args:
            categoryA: Boolean Attribut 1
            categoryB: Boolean Attribut 2
            categoryC: Boolean Attribut 3
            categoryD: Boolean Attribut 4
            piece_id: Optionale stabile ID (0-15), hilfreich fuer Suche/Hashing
        """
        self.categoryA = bool(categoryA)
        self.categoryB = bool(categoryB)
        self.categoryC = bool(categoryC)
        self.categoryD = bool(categoryD)
        self.id = piece_id

    def bits(self):
        """Gibt die vier Attribute als Tupel zurueck."""
        return (self.categoryA, self.categoryB, self.categoryC, self.categoryD)

    def __str__(self):
        """
        Gibt einen 4-Zeichen-String aus: 1 fuer True, 0 fuer False.
        Beispiel: True, True, True, False -> "1110"
        """
        result = ""
        result += "1" if self.categoryA else "0"
        result += "1" if self.categoryB else "0"
        result += "1" if self.categoryC else "0"
        result += "1" if self.categoryD else "0"
        return result

    def __repr__(self):
        if self.id is None:
            return f"Piece({str(self)})"
        return f"Piece(id={self.id}, bits={str(self)})"
