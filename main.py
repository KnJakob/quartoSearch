from Game import Game
import random


def piece_id_to_bits(piece_id):
    return format(piece_id, "04b")


def choose_starting_player():
    """Fragt ab, wer mit dem ersten Give-Zug beginnt."""
    while True:
        raw = input("Wer beginnt? (du/ki): ").strip().lower()
        if raw in ("du", "d", "human", "h"):
            return 0, 1
        if raw in ("ki", "k", "ai"):
            return 1, 0
        print("Bitte 'du' oder 'ki' eingeben.")


def prompt_piece_choice(game):
    """Liest eine Figur im Format 0000-1111 ein und validiert sie."""
    while True:
        available = ", ".join(
            piece_id_to_bits(pid) for pid in sorted(game.remaining_piece_ids)
        )
        print(f"Verfuegbare Figuren: {available}")
        raw = input("Waehle eine Figur fuer den Gegner (0000-1111): ").strip()

        if len(raw) != 4 or any(ch not in "01" for ch in raw):
            print("Ungueltiges Format. Bitte genau 4 Bits eingeben, z.B. 0101.")
            continue

        piece_id = int(raw, 2)
        if piece_id not in game.remaining_piece_ids:
            print("Diese Figur ist nicht mehr verfuegbar.")
            continue

        return piece_id


def prompt_position_choice(game, forced_piece_id):
    """Liest eine Position fuer das erzwungene Piece ein."""
    while True:
        raw = input(
            f"Setze Figur {piece_id_to_bits(forced_piece_id)} auf Position 'zeile spalte' (0-3): "
        ).strip()
        parts = raw.split()
        if len(parts) != 2:
            print("Bitte zwei Zahlen eingeben, z.B. '1 2'.")
            continue

        try:
            i = int(parts[0])
            j = int(parts[1])
        except ValueError:
            print("Bitte nur ganze Zahlen von 0 bis 3 eingeben.")
            continue

        if (i, j) not in game.legal_actions():
            print("Ungueltiges oder bereits belegtes Feld.")
            continue

        return (i, j)


def main():
    """Hauptfunktion des Quarto-Spiels."""
    print("Willkommen zu Quarto (du gegen KI)!")

    game = Game()
    human_player, ai_player = choose_starting_player()

    if human_player == 0:
        print("Du beginnst und waehlst die erste Figur fuer die KI.")
    else:
        print("Die KI beginnt und waehlt die erste Figur fuer dich.")

    game.board.printBoard()

    while not game.is_terminal():
        if game.phase == Game.PHASE_GIVE:
            if game.player_to_move == human_player:
                piece_id = prompt_piece_choice(game)
                game.apply_action(piece_id)
                print(f"Du gibst der KI die Figur {piece_id_to_bits(piece_id)}.")
            else:
                piece_id = random.choice(game.legal_actions())
                game.apply_action(piece_id)
                print(f"KI gibt dir die Figur {piece_id_to_bits(piece_id)}.")

        elif game.phase == Game.PHASE_PLACE:
            forced_piece_id = game.forced_piece_id
            if forced_piece_id is None:
                break

            if game.player_to_move == human_player:
                game.board.printBoard()
                pos = prompt_position_choice(game, forced_piece_id)
                game.apply_action(pos)
                print(
                    f"Du platzierst {piece_id_to_bits(forced_piece_id)} auf ({pos[0]}, {pos[1]})."
                )
            else:
                pos = random.choice(game.legal_actions())
                game.apply_action(pos)
                print(
                    f"KI platziert {piece_id_to_bits(forced_piece_id)} auf ({pos[0]}, {pos[1]})."
                )
                game.board.printBoard()

    print("\nSpiel beendet.")
    game.board.printBoard()
    if game.winner is None:
        print("Unentschieden.")
    elif game.winner == human_player:
        print("Gewinner: Du!")
    elif game.winner == ai_player:
        print("Gewinner: KI!")
    else:
        print("Gewinner konnte nicht bestimmt werden.")

    print("Danke fuers Spielen.")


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
