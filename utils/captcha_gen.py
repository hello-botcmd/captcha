import base64
import random
from io import BytesIO

from PIL import Image, ImageDraw, ImageFont


def generate_captcha_image(number: str) -> bytes:
    width, height = 220, 90
    img = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype("arial.ttf", 54)
    except OSError:
        font = ImageFont.load_default()

    text = str(number)
    x = 30
    for ch in text:
        offset_y = random.randint(-8, 8)
        draw.text((x, 15 + offset_y), ch, fill="black", font=font)
        x += 32

    for _ in range(300):
        px, py = random.randint(0, width - 1), random.randint(0, height - 1)
        draw.point((px, py), fill=(random.randint(0, 255),) * 3)

    for _ in range(4):
        draw.line(
            [(random.randint(0, width), random.randint(0, height)),
             (random.randint(0, width), random.randint(0, height))],
            fill=(random.randint(0, 200),) * 3,
            width=1,
        )

    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def image_data_url(number: str) -> str:
    raw = generate_captcha_image(number)
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:image/png;base64,{b64}"
