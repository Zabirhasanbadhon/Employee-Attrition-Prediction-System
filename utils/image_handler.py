"""Pillow-based image utilities."""
import os
from PIL import Image, ImageDraw, ImageTk


def load_image(path, size=None):
    if not path or not os.path.exists(path):
        return None
    try:
        img = Image.open(path).convert("RGBA")
        if size:
            img = img.resize(size, Image.LANCZOS)
        return img
    except Exception:
        return None


def circular_avatar(path=None, size=64, initials="?"):
    """Return a PIL Image (circular) - either from path or generated placeholder."""
    if path and os.path.exists(path):
        try:
            img = Image.open(path).convert("RGBA").resize((size, size), Image.LANCZOS)
            mask = Image.new("L", (size, size), 0)
            ImageDraw.Draw(mask).ellipse((0, 0, size, size), fill=255)
            out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            out.paste(img, (0, 0), mask)
            return out
        except Exception:
            pass
    # placeholder
    bg = (139, 92, 246, 255)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((0, 0, size, size), fill=bg)
    if initials:
        text = initials[:2].upper()
        # crude text rendering without font
        try:
            from PIL import ImageFont
            font = ImageFont.load_default()
            bbox = d.textbbox((0, 0), text, font=font)
            w = bbox[2] - bbox[0]
            h = bbox[3] - bbox[1]
            d.text(((size - w) / 2, (size - h) / 2 - 2), text, fill=(255, 255, 255, 255), font=font)
        except Exception:
            pass
    return img


def to_ctk_image(pil_img):
    return ImageTk.PhotoImage(pil_img) if pil_img else None


def generate_logo(size=40):
    """Programmatic simple logo."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, size - 1, size - 1), radius=size // 5, fill=(139, 92, 246, 255))
    # simple people icon
    cx, cy = size // 2, size // 2 + 2
    r = size // 6
    d.ellipse((cx - r, cy - r * 2, cx + r, cy), fill=(255, 255, 255, 255))
    d.ellipse((cx - r * 2, cy + 2, cx + r * 2, cy + r * 3), fill=(255, 255, 255, 255))
    return img