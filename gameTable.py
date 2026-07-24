import numpy as np
import random
import math
from card import Card
import time

class GameTable:
    def __init__(self, pairs: int):
        def best_layout(n: int):
            for rows in range(int(math.sqrt(n)), 0, -1):
                if n % rows == 0:
                    cols = n // rows
                    return rows, cols

        self.num_of_pairs = pairs
        r, c = best_layout(self.num_of_pairs * 2)
        self.cards = np.zeros((r, c))

        self.num_of_flipped = 0
        self.first_flipped = None
        self.second_flipped = None

    def __str__(self):
        return str(np.matrix(self.cards))

    def restart(self):
        tmp = [Card(i) for i in list(range(1, self.num_of_pairs + 1)) * 2]
        random.shuffle(tmp)
        self.cards = np.array(tmp).reshape(self.cards.shape)

        self.num_of_flipped = 0

    def flip_card(self, r: int, c: int):
        if self.num_of_flipped == 0:
            self.first_flipped = (r, c)
        else:
            if not (self.first_flipped[0] == r and self.first_flipped[1] == c):
                self.second_flipped = (r, c)
            
        self.cards[r][c].flipped = True
        self.num_of_flipped += 1

    def flip_back_cards(self, pair_found: bool):
        if not pair_found:
            self.cards[self.first_flipped[0]][self.first_flipped[1]].flipped = False
            self.cards[self.second_flipped[0]][self.second_flipped[1]].flipped = False
        else:
            self.cards[self.first_flipped[0]][self.first_flipped[1]].found = True
            self.cards[self.second_flipped[0]][self.second_flipped[1]].found = True
        self.num_of_flipped = 0

    def pair_found(self):
        if self.cards[self.first_flipped[0]][self.first_flipped[1]].value == self.cards[self.second_flipped[0]][self.second_flipped[1]].value:
            return True
        else:
            return False

    def game_over(self):
        return all(card.found for card in self.cards.flat)


