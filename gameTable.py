import numpy as np
import random
import math
from gameState import GameState

class GameEngine:
    def __init__(self, pairs: int):
        def best_layout(n: int):
            for rows in range(int(math.sqrt(n)), 0, -1):
                if n % rows == 0:
                    cols = n // rows
                    return rows, cols

        self.num_of_pairs = pairs
        self.r, self.c = best_layout(self.num_of_pairs * 2)
        self.restart()

    def __str__(self):
        return str(np.matrix(self.cards))

    def restart(self):
        tmp = list(range(0, self.num_of_pairs)) * 2
        random.shuffle(tmp)
        self.cards = np.array(tmp).reshape((self.r, self.c))

        self.first_card = None
        self.second_card = None
        self.pairs_found = 0
        self.state = GameState.IDLE

    def handle_match(self):
        self.pairs_found += 1
        self.set_basic_state()

        if self.pairs_found == self.num_of_pairs:
            self.state = GameState.GAME_OVER

    def set_basic_state(self):
        self.first_card = None
        self.second_card = None
        self.state = GameState.IDLE

    def check_match(self):
        if self.first_card[0] == self.second_card[0]:
            self.handle_match()
            return True
        else:
            self.set_basic_state()
            return False

    def flip_card(self, r, c):
        if self.state == GameState.IDLE:
            self.first_card = (self.cards[r][c], r, c)
            self.state = GameState.FIRST_FLIPPED

            return { "event": "first_flip" }

        elif self.state == GameState.FIRST_FLIPPED:
            if r == self.first_card[1] and c == self.first_card[2]:
                return { "event": "ignore" }

            else:
                self.second_card = (self.cards[r][c], r, c)
                self.state = GameState.SECOND_FLIPPED

                fr = self.first_card[1]
                fc = self.first_card[2]

                sr = self.second_card[1]
                sc = self.second_card[2]

                is_match = self.check_match()

                if is_match:                    
                    return { "event": "match",
                             "cards": [(fr, fc), (sr, sc)], 
                             "game_over": self.state == GameState.GAME_OVER }

                return { "event": "no_match",
                         "cards": [(fr, fc), (sr, sc)] }

       