import customtkinter as ct
from engine import Engine
import time
from PIL import Image
from image_service import ImageService
from config import CARD_SIZE, BACK_COLOR

class Window:
    def __init__(self):
        self.app = ct.CTk()
        self.app.title("Memory Game")
        self.app.resizable(False, False)
        self.app.protocol("WM_DELETE_WINDOW", self.on_close)

        self.image_service = ImageService()
        self.photos = self.image_service.get_images("dog face", 18)
        self.back_pil = Image.new("RGB", (CARD_SIZE, CARD_SIZE), BACK_COLOR)

        self.restart_game("2x2")

    def run(self):
        self.app.mainloop()

    def on_close(self):
        for aid in self.after_ids:
            try:
                self.app.after_cancel(aid)
            except:
                pass

        self.app.destroy()

    def setup_ui(self, dropdown_default):
        self.topbar_height = 60
        height = self.game_engine.r * CARD_SIZE + (self.game_engine.r + 2) * (CARD_SIZE // 5) + 60
        width = self.game_engine.c * CARD_SIZE + (self.game_engine.c+ 2) * (CARD_SIZE // 5)
        self.app.geometry(f"{width}x{height}")

        for widget in self.app.winfo_children():
            widget.destroy()

        self.app.grid_columnconfigure(0, weight=1)
        self.app.grid_rowconfigure(1, weight=1)

        self.topbar = ct.CTkFrame(self.app, height=self.topbar_height)
        self.topbar.grid(row=0, column=0, sticky="ew")

        self.board_frame = ct.CTkFrame(self.app)
        self.board_frame.grid(row=1, column=0, sticky="nsew")

        self.dropdown = ct.CTkOptionMenu(self.topbar, values=["2x2", "4x4", "6x6"])
        self.dropdown.pack(side="left", padx=10, pady=10)
        self.dropdown.set(dropdown_default)

        self.new_game_button = ct.CTkButton(self.topbar, text="Új játék")
        self.new_game_button.pack(side="left", padx=10, pady=10)
        self.new_game_button.bind("<Button-1>", lambda: self.restart_game(self.dropdown.get()))

    def restart_game(self, size):
        pair_num = {"2x2": 2,
                    "4x4": 8,
                    "6x6": 18}[size]

        self.game_engine = Engine(pair_num)
        self.setup_ui(size)
        self.generate_cards()

        self.animation_running = False
        self.after_ids = []

    def generate_cards(self):
        for i in range(self.game_engine.c):
            self.board_frame.grid_columnconfigure(i, weight=1)

        for i in range(self.game_engine.r):
            self.board_frame.grid_rowconfigure(i, weight=1)

        self.buttons = []

        for r in range(self.game_engine.r):
            tmp = []
            for c in range(self.game_engine.c):
                img = ct.CTkImage(
                    light_image=self.back_pil,
                    dark_image=self.back_pil,
                    size=(CARD_SIZE, CARD_SIZE)
                )

                button = ct.CTkLabel(
                    self.board_frame,
                    text="",
                    height=CARD_SIZE,
                    width=CARD_SIZE,
                    corner_radius=0,
                    border_width=0,
                    image=img
                )

                button.image = img
                button.bind("<Button-1>", lambda event, r=r, c=c: self.button_callback(r, c))
                button.grid(row=r, column=c, columnspan=1)

                tmp.append(button)

            self.buttons.append(tmp)

    def remove_card(self, r, c, img, step=0):
        button = self.buttons[r][c]

        self.animation_running = True

        if step < 15:
            w = CARD_SIZE - step * (CARD_SIZE // 15)
            image = ct.CTkImage(light_image=img, dark_image=img, size=(w, w))
            button.configure(image=image)
            button.image = image
            aid = button.after(10, lambda: self.remove_card(r, c, img, step+1))
            self.after_ids.append(aid)
            return
        
        button.grid_forget()
        button = ct.CTkLabel(self.board_frame, fg_color="transparent", text="", height=CARD_SIZE, width=CARD_SIZE)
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
            aid = button.after(10, lambda: self.flip_card(button, upwards, card_image, step + 1))
            self.after_ids.append(aid)
        else: 
            self.animation_running = False
            return
        
    def game_over(self):
        for widget in self.app.winfo_children():
            widget.destroy()

        game_over = ct.CTkLabel(self.app, text="Nyertél!", font=("Arial", 48, "bold"), text_color="black")
        game_over.place(relx=0.5, rely=0.4, anchor="center")

        self.dropdown = ct.CTkOptionMenu(self.app, values=["2x2", "4x4", "6x6"])
        self.dropdown.place(relx=0.5, rely=0.6, anchor="center")

        restart_btn = ct.CTkButton(self.app, text="Új játék", fg_color=BACK_COLOR, text_color="black", font=("Arial", 15, "bold"), hover_color=BACK_COLOR, corner_radius=0)
        restart_btn.place(relx=0.5, rely=0.7, anchor="center")
        restart_btn.bind("<Button-1>", lambda event: self.restart_game(self.dropdown.get()))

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
