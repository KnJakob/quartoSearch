import os


class Piece:
    ANSI_RESET = "\033[0m"
    ANSI_WHITE = "\033[38;5;218m"
    ANSI_ACCENT = "\033[38;5;94m"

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

    def bit_code(self):
        """4-Bit-Code der Figur, z.B. 0101."""
        return (
            ("1" if self.categoryA else "0")
            + ("1" if self.categoryB else "0")
            + ("1" if self.categoryC else "0")
            + ("1" if self.categoryD else "0")
        )

    def visual_token(self):
        """
        Kompakte Figurenanzeige fuer Terminal:
        - 1. Bit: Farbe (weiss / akzentfarbe)
        - 2. Bit: Form (Kreis/Viereck)
        - 3. Bit: Groesse (G/K)
        - 4. Bit: Fuellung (voll/leer via Symbol)
        """
        size = "G" if self.categoryC else "K"

        if self.categoryB:
            shape = "●" if self.categoryD else "○"
        else:
            shape = "■" if self.categoryD else "□"

        token = f"{size}{shape}"
        return self._with_color(token)

    def _with_color(self, token):
        if os.getenv("NO_COLOR"):
            return token

        color = self.ANSI_ACCENT if self.categoryA else self.ANSI_WHITE
        return f"{color}{token}{self.ANSI_RESET}"

    def description(self):
        color = "braun" if self.categoryA else "hellpink"
        shape = "kreis" if self.categoryB else "viereck"
        size = "gross" if self.categoryC else "klein"
        fill = "ausgefuellt" if self.categoryD else "leer"
        return f"{color}, {shape}, {size}, {fill}"

    def __str__(self):
        return self.visual_token()

    def __repr__(self):
        if self.id is None:
            return f"Piece(bits={self.bit_code()}, token={self.visual_token()})"
        return (
            f"Piece(id={self.id}, bits={self.bit_code()}, token={self.visual_token()})"
        )
