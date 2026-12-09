"""Poster images: load a picture, crop it to size and darken the bottom so text stays readable."""
import os
import database
try:
    from PIL import Image, ImageFilter, ImageOps, ImageTk
    PILLOW_OK = True

except ImportError:  # Pillow not installed: the app falls back to color gradients
    PILLOW_OK = False

_cache = {}

def _full_path(path):

    if path and not os.path.isabs(path):
        path = os.path.join(database.app_folder(), path)
    return path

def load_poster(path, width, height, fade_to=None):

    """Return a Tk image of the poster, or None if there is no usable picture. 
    fade_to: hex color the bottom of the picture fades into (None = dark shadow)."""
    path = _full_path(path)
    if not PILLOW_OK or not path or not os.path.exists(path):

        return None
    key = (path, os.path.getmtime(path), width, height, fade_to)
    if key in _cache:
        return _cache[key]
    try:
        img = ImageOps.fit(Image.open(path).convert("RGB"), (width, height))
    except OSError:  # not an image or damaged file
        return None
    # Vertical shadow: transparent at the top, dark at the bottom
    color = (0, 0, 0) if fade_to is None else tuple(int(fade_to[i:i + 2], 16) 
for i in (1, 3, 5))
    start = height * (0.35 if fade_to is None else 0.2)
    mask = Image.new("L", (1, height))
    for y in range(height):
        strength = 0 if y < start else (y - start) / (height - start)
        if fade_to is None and y < 40:  # light shadow at the top for the stars
            strength = (40 - y) / 40 * 0.6
        mask.putpixel((0, y), int(255 * min(1, strength) * (0.9 if fade_to is None else 1)))
    shadow = Image.new("RGB", (width, height), color)
    img = Image.composite(shadow, img, mask.resize((width, height)))
    photo = ImageTk.PhotoImage(img)
    _cache[key] = photo
    return photo

def _open(path):
    """Full path + mtime of a usable poster, or None."""
    path = _full_path(path)
    if not PILLOW_OK or not path or not os.path.exists(path):
        return None
    return path, os.path.getmtime(path)


def load_thumbnail(path, width, height):
    """The whole poster (no shadow), cropped only to the exact poster ratio."""
    found = _open(path)
    if not found:
        return None
    key = ("thumb", *found, width, height)
    if key not in _cache:
        try:
            img = ImageOps.fit(Image.open(found[0]).convert("RGB"), (width, height), centering=(0.5, 0.3))
        except OSError:
            return None
        _cache[key] = ImageTk.PhotoImage(img)
    return _cache[key]


def load_backdrop(path, width, height, fade_to):
    """Blurred, darkened version of the poster that fades into `fade_to` at the bottom."""
    found = _open(path)
    if not found:
        return None
    key = ("backdrop", *found, width, height, fade_to)
    if key not in _cache:
        try:
            img = ImageOps.fit(Image.open(found[0]).convert("RGB"), (width, height))
        except OSError:
            return None
        img = img.filter(ImageFilter.GaussianBlur(14))
        color = tuple(int(fade_to[i:i + 2], 16) for i in (1, 3, 5))
        mask = Image.linear_gradient("L").resize((width, height))   # 0 at the top -> 255 at the bottom
        mask = mask.point(lambda v: int(110 + v * 145 / 255))        # always darkened, fully faded at the bottom
        img = Image.composite(Image.new("RGB", (width, height), color), img, mask)
        _cache[key] = ImageTk.PhotoImage(img)
    return _cache[key]
