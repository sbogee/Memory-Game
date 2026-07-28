import customtkinter as ct
from engine import Engine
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

        self.back_pil = Image.new("RGB", (CARD_SIZE, CARD_SIZE), BACK_COLOR)

        self.animation_running = False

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

        self.game_engine = Engine(self.pair_num)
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
                img = ct.CTkImage(light_image=self.back_pil,
                                  dark_image=self.back_pil,
                                  size=(CARD_SIZE, CARD_SIZE))
                button = ct.CTkLabel(self.app, text="", 
                                     height=CARD_SIZE, width=CARD_SIZE, 
                                     corner_radius=0,
                                     border_width=0,
                                     image=img)
                button.image = img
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
    
    def remove_card(self, r, c, img, step=0):
        button = self.buttons[r][c]

        self.animation_running = True

        if step < 15:
            w = CARD_SIZE - step * (CARD_SIZE // 15)
            image = ct.CTkImage(light_image=img, dark_image=img, size=(w, w))
            button.configure(image=image)
            button.image = image
            button.after(10, lambda: self.remove_card(r, c, img, step+1))
            return
        
        button.grid_forget()
        button = ct.CTkLabel(self.app, fg_color="transparent", text="", height=CARD_SIZE, width=CARD_SIZE)
        button.grid(row=r, column=c, columnspan=1)

        self.animation_running = False

    def flip_card(self, button, upwards, card_image, step=0):
        self.animation_running = True
        if step <= 10:
            w = CARD_SIZE - step * (CARD_SIZE // 10)
            w = max(1, w)
            img = self.back_pil if upwards else card_image

        elif step == 11:
            w = 1
            img = card_image if upwards else self.back_pil

        elif 12 <= step <= 22:
            w = (step - 11) * (CARD_SIZE // 10) 
            w = min(CARD_SIZE, w)
            img = card_image if upwards else self.back_pil

        else:
            w = CARD_SIZE
            img = card_image if upwards else self.back_pil

        image = ct.CTkImage(light_image=img, dark_image=img, size=(w, CARD_SIZE))
        button.configure(image=image)
        button.image = image

        if step < 23:
            button.after(10, lambda: self.flip_card(button, upwards, card_image, step + 1))
        else: 
            self.animation_running = False
            return
        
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

        self.flip_card(self.buttons[r][c], True, self.photos[self.game_engine.cards[r][c]])
        while self.animation_running:
            self.app.update()

        if result["event"] == "first_flip":
            return

        time.sleep(0.5)

        (rf, cf), (rs, cs) = result["cards"]

        if result["event"] == "match":
            self.remove_card(rf, cf, self.photos[self.game_engine.cards[rf][cf]])
            self.remove_card(rs, cs, self.photos[self.game_engine.cards[rs][cs]])
            while self.animation_running:
                self.app.update()

            if result["game_over"]:
                self.game_over()

        elif result["event"] == "no_match":
            self.flip_card(self.buttons[rf][cf], False, self.photos[self.game_engine.cards[rf][cf]])
            self.flip_card(self.buttons[rs][cs], False, self.photos[self.game_engine.cards[rs][cs]])
            while self.animation_running:
                self.app.update()

        self.app.update()

a = Window(5)
