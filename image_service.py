from config import API_KEY, PEXELS_URL, CARD_SIZE
import requests
from PIL import Image
import io

class ImageService:
    def resize_and_crop(self, pil):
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

    def get_images(self, query, count):
        url = f"{PEXELS_URL}?query={query}&per_page={count}"
        headers = {"Authorization": API_KEY}

        response = requests.get(url, headers=headers).json()
        photos = response["photos"]

        images = []
        for p in photos:
            data = requests.get(p["src"]["medium"]).content
            pil = Image.open(io.BytesIO(data))
            pil = self.resize_and_crop(pil)
            images.append(pil)

        return images