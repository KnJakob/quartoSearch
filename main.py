from Game import Game

def main():
    """Hauptfunktion des Quarto-Spiels."""
    print("Willkommen zu Quarto!")

    game = Game()
    game.printGameState()
    game.board.doMove(game.pieces[5], 0, 0)
    game.board.printBoard()

    print("Das Spiel wurde initialisiert.")


if __name__ == "__main__":
    main()

def searchBestMoveGive(game):
    """Pseudocode
    if gameover():
        return gameOverScore()

    if hash(game) in hashtable:
        retun hashtable[hash(game)]
    
    bestscore = -1
    bestpiece = null
    for piece in pieces:
        score = searchBestMovePlace(game, piece)
        if score > bestscore:
            bestscore = score
            bestpiece = piece

    return bestPiece

    """

def searchBestMovePlace(game, piece):
    """Pseudocode
    if gameover():
        return gameOverScore()

    if hash(game) in hashtable:
        retun hashtable[hash(game)]
    
    bestscore = -1
    bestField = null
    for empty in board:
        board.doMove(empty, piece)
        score = searchBestMoveGive(game)
        board.undoMove(empty)

        if score > bestscore:
            bestscore = score
            bestField = piece

    return bestField

    """