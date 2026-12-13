# quartoSearch

Quarto im Terminal: du spielst gegen eine KI, die per Minimax-Suche spielt.

**Quarto in Kürze:** 4×4-Brett, 16 Figuren mit je 4 Merkmalen (Farbe, Form, Größe, Füllung).
Du setzt nie deine eigene Figur – der Gegner wählt sie für dich aus. Wer vier Figuren
mit einem gemeinsamen Merkmal in eine Reihe, Spalte oder Diagonale bringt, gewinnt.

## Starten

Benötigt nur Python 3 (keine Abhängigkeiten):

```sh
python3 main.py
```

Danach wählst du, wer beginnt (`du` / `ki`). Figuren gibst du per Index (`0`–`15`),
Felder als `zeile spalte` (z.B. `1 2`). Farben ausschalten: `NO_COLOR=1 python3 main.py`.

## Dateien

| Datei | Inhalt |
|---|---|
| `main.py` | Spielschleife und Eingabe |
| `Game.py` | Spielzustand, Züge (geben/setzen) mit make/undo |
| `Board.py` | Brett, Quarto-Prüfung, Symmetrie-Schlüssel |
| `Piece.py` | Figur mit 4 Merkmalen |
| `AI.py` | Minimax-KI |

## Algorithmus

Jeder Zug besteht aus zwei Halbzügen: Figur **geben** und Figur **setzen**.
Die KI nutzt Minimax mit Alpha-Beta, iterativer Vertiefung und einer
Transpositionstabelle (Brett symmetrie-reduziert).

```text
choose_action(state):
    for depth = 1 .. max_depth:          # iterative Vertiefung bis Zeitlimit
        best = minimax(state, depth, -inf, +inf)
    return best

minimax(state, depth, alpha, beta):
    if state ist Ende:  return +Sieg / -Niederlage / 0 (früher Sieg = besser)
    if depth == 0:      return bewerte(state)
    if Tabelle kennt state:  nutze Wert/Schranke
    for zug in sortierte Züge (Gewinnzüge zuerst):
        wert = minimax(state + zug, depth - 1, alpha, beta)
        max-Spieler: alpha = max(alpha, wert)
        min-Spieler: beta  = min(beta, wert)
        if alpha >= beta: break           # Alpha-Beta-Schnitt
    speichere Ergebnis in Tabelle
    return bester Wert
```
