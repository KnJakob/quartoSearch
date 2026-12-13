import random
import time

from Game import Game


class MinimaxAI:
    FLAG_EXACT = "EXACT"
    FLAG_LOWER = "LOWER"
    FLAG_UPPER = "UPPER"
    WIN_SCORE = 10000
    WIN_THRESHOLD = WIN_SCORE - 100

    def __init__(self, player_id, max_depth=7):
        """
        player_id: 0 oder 1
        max_depth: Suchtiefe in Halbzuegen (ply)
        """
        self.player_id = player_id
        self.max_depth = max_depth
        self.transposition_table = {}
        self.nodes_evaluated = 0
        self.cache_hits = 0
        self.last_completed_depth = 0
        self._root_first = None
        self._root_best = None

    def choose_action(self, game, time_limit_s=None):
        """Waehlt den besten Zug per Minimax + Alpha-Beta + Hashtable."""
        self.nodes_evaluated = 0
        self.cache_hits = 0
        self.last_completed_depth = 0

        if game.is_terminal():
            return None

        best_action = None
        deadline = (
            None if time_limit_s is None else (time.perf_counter() + time_limit_s)
        )

        for depth in range(1, self.max_depth + 1):
            self._root_first = best_action
            self._root_best = None
            try:
                score, action = self._minimax(
                    game,
                    depth=depth,
                    alpha=float("-inf"),
                    beta=float("inf"),
                    ply=0,
                    deadline=deadline,
                )
            except TimeoutError:
                # Teilergebnis nutzen: der alte beste Zug wurde zuerst gesucht.
                if self._root_best is not None:
                    best_action = self._root_best
                break

            if action is not None:
                best_action = action
                self.last_completed_depth = depth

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

        base = self.WIN_SCORE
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
                try:
                    if game.is_terminal() and game.winner is not None:
                        if game.winner == self.player_id:
                            score += 50
                        else:
                            score -= 50
                finally:
                    game.undo_action()

        return score

    def _order_actions(self, game, legal_actions, maximizing, depth):
        """Move ordering fuer besseres Alpha-Beta-Pruning."""
        scored_actions = []

        if game.phase == Game.PHASE_PLACE:
            for action in legal_actions:
                game.apply_action(action)
                try:
                    if game.is_terminal():
                        if game.winner is None:
                            heuristic = 0
                        elif game.winner == self.player_id:
                            heuristic = 10000
                        else:
                            heuristic = -10000
                    else:
                        heuristic = 0
                finally:
                    game.undo_action()
                scored_actions.append((heuristic, action))

        elif game.phase == Game.PHASE_GIVE:
            if depth > 2 or len(legal_actions) > 8:
                return legal_actions

            for action in legal_actions:
                game.apply_action(action)
                try:
                    receiver = game.player_to_move
                    receiver_can_win = False
                    for place_action in game.legal_actions():
                        game.apply_action(place_action)
                        try:
                            if game.is_terminal() and game.winner == receiver:
                                receiver_can_win = True
                                break
                        finally:
                            game.undo_action()
                finally:
                    game.undo_action()

                if receiver_can_win:
                    heuristic = -9000 if receiver != self.player_id else 9000
                else:
                    heuristic = 0

                scored_actions.append((heuristic, action))
        else:
            return legal_actions

        scored_actions.sort(key=lambda item: item[0], reverse=maximizing)
        return [action for _, action in scored_actions]

    def _score_to_tt(self, score, ply):
        """Gewinn/Verlust relativ zum Knoten speichern statt zur Wurzel."""
        if score >= self.WIN_THRESHOLD:
            return score + ply
        if score <= -self.WIN_THRESHOLD:
            return score - ply
        return score

    def _score_from_tt(self, score, ply):
        if score >= self.WIN_THRESHOLD:
            return score - ply
        if score <= -self.WIN_THRESHOLD:
            return score + ply
        return score

    def _minimax(self, game, depth, alpha, beta, ply, deadline=None):
        if deadline is not None and time.perf_counter() >= deadline:
            raise TimeoutError("Minimax time limit reached")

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
            # Kein TT-Cutoff an der Wurzel, sonst fehlt der Zug (action=None).
            if ply > 0 and tt_entry["depth"] >= depth:
                self.cache_hits += 1
                flag = tt_entry["flag"]
                score = self._score_from_tt(tt_entry["score"], ply)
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

        maximizing = game.player_to_move == self.player_id
        legal_actions = self._order_actions(game, legal_actions, maximizing, depth)

        if tt_action in legal_actions:
            legal_actions.remove(tt_action)
            legal_actions.insert(0, tt_action)

        if ply == 0 and self._root_first in legal_actions:
            legal_actions.remove(self._root_first)
            legal_actions.insert(0, self._root_first)

        if maximizing:
            best_score = float("-inf")
            best_actions = []

            for action in legal_actions:
                game.apply_action(action)
                try:
                    child_score, _ = self._minimax(
                        game, depth - 1, alpha, beta, ply + 1, deadline=deadline
                    )
                finally:
                    game.undo_action()

                if child_score > best_score:
                    best_score = child_score
                    best_actions = [action]
                    if ply == 0:
                        self._root_best = action
                elif child_score == best_score:
                    best_actions.append(action)

                alpha = max(alpha, best_score)
                if beta <= alpha:
                    break

            best_action = best_actions[0]
        else:
            best_score = float("inf")
            best_actions = []

            for action in legal_actions:
                game.apply_action(action)
                try:
                    child_score, _ = self._minimax(
                        game, depth - 1, alpha, beta, ply + 1, deadline=deadline
                    )
                finally:
                    game.undo_action()

                if child_score < best_score:
                    best_score = child_score
                    best_actions = [action]
                elif child_score == best_score:
                    best_actions.append(action)

                beta = min(beta, best_score)
                if beta <= alpha:
                    break

            best_action = best_actions[0]

        if best_score <= alpha_original:
            flag = self.FLAG_UPPER
        elif best_score >= beta_original:
            flag = self.FLAG_LOWER
        else:
            flag = self.FLAG_EXACT

        action_to_store = best_action if game.phase == Game.PHASE_GIVE else None

        self.transposition_table[key] = {
            "depth": depth,
            "score": self._score_to_tt(best_score, ply),
            "flag": flag,
            "action": action_to_store,
        }

        result = (best_score, best_action)
        return result
