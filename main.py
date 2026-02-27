from Game import Game
from AI import MinimaxAI


def piece_id_to_display(game, piece_id):
    piece = game.get_piece(piece_id)
    return f"{piece.visual_token()} (index={piece_id}, bits={piece.bit_code()})"


def print_available_piece_choices(game):
    print("Verfuegbare Figuren:")
    for piece_id in sorted(game.remaining_piece_ids):
        piece = game.get_piece(piece_id)
        print(f"({piece_id:2d}): {piece.visual_token()} -> {piece.description()}")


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
    """Liest einen Figuren-Index (0-15) ein und validiert ihn."""
    while True:
        print_available_piece_choices(game)
        raw = input("Waehle den Figuren-Index fuer den Gegner (0-15): ").strip()

        try:
            piece_id = int(raw)
        except ValueError:
            print("Ungueltige Eingabe. Bitte einen Index von 0 bis 15 eingeben.")
            continue

        if piece_id not in game.remaining_piece_ids:
            print("Diese Figur ist nicht mehr verfuegbar.")
            continue

        return piece_id


def prompt_position_choice(game, forced_piece_id):
    """Liest eine Position fuer das erzwungene Piece ein."""
    while True:
        raw = input(
            f"Setze Figur {piece_id_to_display(game, forced_piece_id)} auf Position 'zeile spalte' (0-3): "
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
    ai = MinimaxAI(player_id=ai_player, max_depth=8)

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
                print(
                    f"Du gibst der KI die Figur {piece_id_to_display(game, piece_id)}."
                )
            else:
                piece_id = ai.choose_action(game, time_limit_s=9.5)
                if piece_id is None:
                    print("KI konnte keine Figur waehlen. Spiel wird beendet.")
                    break
                game.apply_action(piece_id)
                print(
                    f"KI gibt dir die Figur {piece_id_to_display(game, piece_id)} "
                    f"(nodes={ai.nodes_evaluated}, cache_hits={ai.cache_hits}, depth={ai.last_completed_depth})."
                )

        elif game.phase == Game.PHASE_PLACE:
            forced_piece_id = game.forced_piece_id
            if forced_piece_id is None:
                break

            if game.player_to_move == human_player:
                game.board.printBoard()
                pos = prompt_position_choice(game, forced_piece_id)
                game.apply_action(pos)
                print(
                    f"Du platzierst {piece_id_to_display(game, forced_piece_id)} auf ({pos[0]}, {pos[1]})."
                )
            else:
                pos = ai.choose_action(game, time_limit_s=9.5)
                if pos is None:
                    print("KI konnte keine Position waehlen. Spiel wird beendet.")
                    break
                game.apply_action(pos)
                print(
                    f"KI platziert {piece_id_to_display(game, forced_piece_id)} auf ({pos[0]}, {pos[1]}) "
                    f"(nodes={ai.nodes_evaluated}, cache_hits={ai.cache_hits}, depth={ai.last_completed_depth})."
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
