# quartoSearch

Quarto in the terminal: you play against an AI that uses minimax search.

**Quarto in brief:** a 4×4 board and 16 pieces, each with 4 attributes (colour, shape, size, fill).
You never pick the piece you place – your opponent chooses it for you. Whoever completes a row,
column or diagonal of four pieces that share at least one attribute wins.

## Running

Needs only Python 3 (no dependencies):

```sh
python3 main.py
```

Then choose who starts (`du` = you / `ki` = AI). Give pieces by index (`0`–`15`)
and place them as `row column` (e.g. `1 2`). To turn off colours: `NO_COLOR=1 python3 main.py`.

The game's text is in German.

## Files

| File | Contents |
|---|---|
| `main.py` | Game loop and input |
| `Game.py` | Game state, moves (give/place) with make/undo |
| `Board.py` | Board, Quarto check, symmetry key |
| `Piece.py` | Piece with 4 attributes |
| `AI.py` | Minimax AI |

## Algorithm

Each turn has two half-moves: **give** a piece and **place** a piece.
The AI uses minimax with alpha-beta pruning, iterative deepening and a
transposition table (board reduced by symmetry).

```text
choose_action(state):
    for depth = 1 .. max_depth:          # iterative deepening until time limit
        best = minimax(state, depth, -inf, +inf)
    return best

minimax(state, depth, alpha, beta):
    if state is over:   return +win / -loss / 0 (earlier win = better)
    if depth == 0:      return evaluate(state)
    if table knows state:  use stored value/bound
    for move in ordered moves (winning moves first):
        value = minimax(state + move, depth - 1, alpha, beta)
        max player: alpha = max(alpha, value)
        min player: beta  = min(beta, value)
        if alpha >= beta: break           # alpha-beta cutoff
    store result in table
    return best value
```
