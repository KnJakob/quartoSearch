import random

from Game import Game


class MinimaxAI:
    FLAG_EXACT = "EXACT"
    FLAG_LOWER = "LOWER"
    FLAG_UPPER = "UPPER"

    def __init__(self, player_id, max_depth=3):
        """
        player_id: 0 oder 1
        max_depth: Suchtiefe in Halbzuegen (ply)
        """
        self.player_id = player_id
        self.max_depth = max_depth
        self.transposition_table = {}
        self.nodes_evaluated = 0
        self.cache_hits = 0

    def choose_action(self, game):
        """Waehlt den besten Zug per Minimax + Alpha-Beta + Hashtable."""
        self.nodes_evaluated = 0
        self.cache_hits = 0

        if game.is_terminal():
            return None

        best_action = None
        for depth in range(1, self.max_depth + 1):
            score, action = self._minimax(
                game,
                depth=depth,
                alpha=float("-inf"),
                beta=float("inf"),
                ply=0,
            )
            if action is not None:
                best_action = action

        if best_action is None:
            legal = game.legal_actions()
            if not legal:
                return None
            return random.choice(legal)

        return best_action

    def _terminal_score(self, game, ply):
        if not game.is_terminal():
            return None

        if game.winner is None:
            return 0

        base = 10000
        if game.winner == self.player_id:
            return base - ply
        return -base + ply

    def _evaluate(self, game, ply):
        terminal = self._terminal_score(game, ply)
        if terminal is not None:
            return terminal

        score = 0

        # Taktischer Kurzblick am Suchhorizont:
        # Wenn in PLACE-Phase ein sofortiger Gewinn moeglich ist, beruecksichtige das.
        if game.phase == Game.PHASE_PLACE:
            for action in game.legal_actions():
                game.apply_action(action)
                if game.is_terminal() and game.winner is not None:
                    if game.winner == self.player_id:
                        score += 50
                    else:
                        score -= 50
                game.undo_action()

        return score

    def _minimax(self, game, depth, alpha, beta, ply):
        self.nodes_evaluated += 1

        terminal = self._terminal_score(game, ply)
        if terminal is not None:
            return terminal, None

        if depth == 0:
            return self._evaluate(game, ply), None

        alpha_original = alpha
        beta_original = beta

        key = game.state_key()
        tt_entry = self.transposition_table.get(key)
        tt_action = None
        if tt_entry is not None:
            tt_action = tt_entry.get("action")
            if tt_entry["depth"] >= depth:
                self.cache_hits += 1
                flag = tt_entry["flag"]
                score = tt_entry["score"]
                if flag == self.FLAG_EXACT:
                    legal = game.legal_actions()
                    if tt_action not in legal:
                        tt_action = None
                    return score, tt_action
                if flag == self.FLAG_LOWER:
                    alpha = max(alpha, score)
                elif flag == self.FLAG_UPPER:
                    beta = min(beta, score)

                if alpha >= beta:
                    return score, tt_action

        legal_actions = game.legal_actions()
        if not legal_actions:
            return self._evaluate(game, ply), None

        if tt_action in legal_actions:
            legal_actions.remove(tt_action)
            legal_actions.insert(0, tt_action)

        maximizing = game.player_to_move == self.player_id

        if maximizing:
            best_score = float("-inf")
            best_actions = []

            for action in legal_actions:
                game.apply_action(action)
                child_score, _ = self._minimax(game, depth - 1, alpha, beta, ply + 1)
                game.undo_action()

                if child_score > best_score:
                    best_score = child_score
                    best_actions = [action]
                elif child_score == best_score:
                    best_actions.append(action)

                alpha = max(alpha, best_score)
                if beta <= alpha:
                    break

            best_action = random.choice(best_actions)
        else:
            best_score = float("inf")
            best_actions = []

            for action in legal_actions:
                game.apply_action(action)
                child_score, _ = self._minimax(game, depth - 1, alpha, beta, ply + 1)
                game.undo_action()

                if child_score < best_score:
                    best_score = child_score
                    best_actions = [action]
                elif child_score == best_score:
                    best_actions.append(action)

                beta = min(beta, best_score)
                if beta <= alpha:
                    break

            best_action = random.choice(best_actions)

        if best_score <= alpha_original:
            flag = self.FLAG_UPPER
        elif best_score >= beta_original:
            flag = self.FLAG_LOWER
        else:
            flag = self.FLAG_EXACT

        action_to_store = best_action if game.phase == Game.PHASE_GIVE else None

        self.transposition_table[key] = {
            "depth": depth,
            "score": best_score,
            "flag": flag,
            "action": action_to_store,
        }

        result = (best_score, best_action)
        return result
