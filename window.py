import customtkinter as ct
from gameTable import GameEngine
import time
import requests
from PIL import Image
import io
from gameState import GameState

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
        height = self.game_engine.r * CARD_SIZE + (self.game_engine.r + 2) * (CARD_SIZE // 5)
        width = self.game_engine.c * CARD_SIZE + (self.game_engine.c+ 2) * (CARD_SIZE // 5)
        self.app.geometry(f"{width}x{height}")

    def restart_game(self):
        for widget in self.app.winfo_children():
            widget.destroy()

        self.game_engine = GameEngine(self.pair_num)
        self.set_window_size()
        self.generate_cards()

    def generate_cards(self):
        for i in range(self.game_engine.c):
            self.app.grid_columnconfigure(i, weight=1)

        for i in range(self.game_engine.r):
            self.app.grid_rowconfigure(i, weight=1)

        self.buttons = []

        for r in range(self.game_engine.r):
            tmp = []
            for c in range(self.game_engine.c):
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

        self.get_images(self.game_engine.num_of_pairs)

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
    
    def remove_card(self, x):
        (r, c) = x
        button = self.buttons[r][c]
        button.grid_forget()
        button = ct.CTkLabel(self.app, fg_color="transparent", text="", height=CARD_SIZE, width=CARD_SIZE)
        button.grid(row=r, column=c, columnspan=1)

    def flip_back_card(self, x):
        (r, c) = x
        button = self.buttons[r][c]
        button.configure(fg_color=BACK_COLOR, state="normal", image=None)
        button.image = None

    def game_over(self):
        for widget in self.app.winfo_children():
            widget.destroy()

        game_over = ct.CTkLabel(self.app, text="Nyertél!", font=("Arial", 48, "bold"), text_color="black")
        game_over.place(relx=0.5, rely=0.4, anchor="center")

        restart_btn = ct.CTkButton(self.app, text="Új játék", command=self.restart_game, fg_color=BACK_COLOR, text_color="black", font=("Arial", 15, "bold"), hover_color=BACK_COLOR, corner_radius=0)
        restart_btn.place(relx=0.5, rely=0.6, anchor="center")

    def button_callback(self, r: int, c: int):
        result = self.game_engine.flip_card(r, c)
        
        if result["event"] == "ignore":
            return

        card = self.game_engine.cards[r, c]

        image = ct.CTkImage(light_image=self.photos[card], dark_image=self.photos[card], size=(CARD_SIZE, CARD_SIZE))
        self.buttons[r][c].configure(image=image)
        self.buttons[r][c].image = image
        self.app.update()

        if result["event"] != "first_flip":
            time.sleep(1)

            f, s = result["cards"]

            if result["event"] == "match":
                self.remove_card(f)
                self.remove_card(s)

                if result["game_over"]:
                    self.game_over()

            elif result["event"] == "no_match":
                self.flip_back_card(f)
                self.flip_back_card(s)

            self.app.update()

    
a = Window(2)
