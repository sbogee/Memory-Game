class Card:
    def __init__(self, value: int):
        self.value = value
        self.flipped = False
        self.found = False

    def flip(self):
        self.flipped = not self.flipped

    def __str__(self):
        return str(self.value)