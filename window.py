import customtkinter as ct
from gameTable import GameTable
import time
import requests
from PIL import Image
import io

BACK_COLOR = "#8E8E8E"
API_KEY = "iEzSmRhJnpfwWRaJFGI7yfDNfUSaVjA31EHYD6RKsavlNiY15YCw2r8s"
CARD_SIZE = 100

class Window:
    def __init__(self, pair_num: int):
        self.app = ct.CTk()
        self.app.title("Memory Game")

        self.pair_num = pair_num
        self.restart_game()

        self.app.mainloop()

    def set_window_size(self):
        height = self.game_table.cards.shape[0] * CARD_SIZE + (self.game_table.cards.shape[0] + 2) * (CARD_SIZE // 5)
        width = self.game_table.cards.shape[1] * CARD_SIZE + (self.game_table.cards.shape[1] + 2) * (CARD_SIZE // 5)
        self.app.geometry(f"{width}x{height}")

    def remove_card(self, r: int, c: int):
        button = self.buttons[r][c]
        button.grid_forget()
        button = ct.CTkLabel(self.app, fg_color="transparent", text="", height=CARD_SIZE, width=CARD_SIZE)
        button.grid(row=r, column=c, columnspan=1)

    def flip_back_card(self, r: int, c: int):
        button = self.buttons[r][c]
        button.configure(fg_color=BACK_COLOR, state="normal", image=None)
        button.image = None

    def restart_game(self):
        for widget in self.app.winfo_children():
            widget.destroy()

        self.game_table = GameTable(self.pair_num)
        self.set_window_size()
        self.game_table.restart()

        self.generate_cards()

    def button_callback(self, r: int, c: int):
        card = self.game_table.cards[r][c]
        if card.flipped or card.found or self.game_table.num_of_flipped == 2:
            return

        self.game_table.flip_card(r, c)

        image = ct.CTkImage(light_image=self.photos[card.value - 1], dark_image=self.photos[card.value - 1], size=(CARD_SIZE, CARD_SIZE))
        self.buttons[r][c].configure(image=image)
        self.buttons[r][c].image = image
        self.app.update()

        if self.game_table.num_of_flipped == 2:
            fr, fc = self.game_table.first_flipped
            sr, sc = self.game_table.second_flipped

            if self.game_table.pair_found():
                time.sleep(1)
                self.remove_card(fr, fc)
                self.remove_card(sr, sc)

                self.game_table.flip_back_cards(True)
                if self.game_table.game_over():
                    for widget in self.app.winfo_children():
                        widget.destroy()

                    game_over = ct.CTkLabel(self.app, text="Nyertél!", font=("Arial", 48, "bold"), text_color="black")
                    game_over.place(relx=0.5, rely=0.4, anchor="center")

                    restart_btn = ct.CTkButton(self.app, text="Új játék", command=self.restart_game, fg_color=BACK_COLOR, text_color="black", font=("Arial", 15, "bold"), hover_color=BACK_COLOR, corner_radius=0)
                    restart_btn.place(relx=0.5, rely=0.6, anchor="center")
                
            else:
                time.sleep(1)

                self.flip_back_card(fr, fc)
                self.flip_back_card(sr, sc)

                self.game_table.flip_back_cards(False)

        self.app.update()

    def generate_cards(self):
        for i in range(self.game_table.cards.shape[1]):
            self.app.grid_columnconfigure(i, weight=1)

        for i in range(self.game_table.cards.shape[0]):
            self.app.grid_rowconfigure(i, weight=1)

        self.buttons = []

        for r in range(self.game_table.cards.shape[0]):
            tmp = []
            for c in range(self.game_table.cards.shape[1]):
                button = ct.CTkLabel(self.app, text="", 
                                      height=CARD_SIZE, width=CARD_SIZE, 
                                      corner_radius=0,
                                      border_width=0,
                                      fg_color=BACK_COLOR)
                button.image = None
                button.bind("<Button-1>", lambda event, r=r, c=c: self.button_callback(r, c))
                button.grid(row=r, column=c, columnspan=1)
                tmp.append(button)
            self.buttons.append(tmp)

        self.get_images(self.game_table.num_of_pairs)

    def resize_and_crop(self, pil: Image):
        w, h = pil.size

        # 1) Arányos kicsinyítés: rövidebbik oldal = 100 px
        if w < h:
            scale = CARD_SIZE / w
        else:
            scale = CARD_SIZE / h

        new_w = int(w * scale)
        new_h = int(h * scale)

        pil = pil.resize((new_w, new_h), Image.LANCZOS)

        # 2) Középre vágás 100x100-ra
        left = (new_w - CARD_SIZE) // 2
        top = (new_h - CARD_SIZE) // 2
        right = left + CARD_SIZE
        bottom = top + CARD_SIZE

        pil = pil.crop((left, top, right, bottom))
        return pil

    def get_images(self, count: int, query="dog face"):
        url = f"https://api.pexels.com/v1/search?query={query}&per_page={count}"
        headers = {"Authorization": API_KEY}

        response = requests.get(url, headers=headers).json()
        photos = response["photos"]

        self.photos = []

        for p in photos:
            data = requests.get(p["src"]["medium"]).content
            pil = Image.open(io.BytesIO(data))
            pil = self.resize_and_crop(pil)
            self.photos.append(pil)

a = Window(10)
