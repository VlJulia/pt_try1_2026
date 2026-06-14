"""
image_cypher.py

Usage:
    python image_cypher.py input.png output.png \
        --text "SECRET" --pos 20,30 --font /path/to/font.ttf --size 48 \
        --alpha 0 --antialias True --ihdr-height 300
    # or:
    python image_cypher.py input.png output.png \
        --text "SECRET" --pos 20,30 --alpha 0 --crop-bottom 200

What it does:
- Hides the text parameter in alpha channel at a specified position.
- Optionally rewrites IHDR height (unsafe/fragile) to make the visible canvas smaller
  without changing IDAT, so hidden content below that height is off-canvas but still retrievable.
"""

import random
import sys
import struct
import argparse
import zlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PNG_SIG = b'\x89PNG\r\n\x1a\n'


def parse_pos(s):
    try:
        x, y = s.split(",")
        return int(x), int(y)
    except Exception:
        raise argparse.ArgumentTypeError("pos must be 'x,y'")


def load_font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def render_text_mask(size, text, pos, font, antialias=True, outline=0):
    """Return an 'L' mask with the text drawn in white (255)."""
    w, h = size

    # FIX: only use 4x supersampling when we have a real TrueType font with a
    # file path.  The default bitmap/fallback font is already rasterised at a
    # fixed size; scaling the *canvas* 4× but keeping the font at its native
    # size just produces a tiny glyph that LANCZOS-downsamples to near-zero
    # everywhere, leaving an empty mask.
    is_freetype = hasattr(font, "path") and font.path

    if antialias and is_freetype:
        scale = 4
        big = Image.new("L", (w * scale, h * scale), 0)
        draw = ImageDraw.Draw(big)
        sx, sy = pos[0] * scale, pos[1] * scale
        try:
            font_big = ImageFont.truetype(font.path, int(font.size * scale))
        except Exception:
            font_big = font
        draw.text((sx, sy), text, fill=255, font=font_big)
        if outline:
            big = big.filter(ImageFilter.MaxFilter(outline * scale if outline > 0 else 1))
        mask = big.resize((w, h), resample=Image.LANCZOS)
    else:
        # Direct rendering – works for default/bitmap fonts and as fallback
        mask = Image.new("L", (w, h), 0)
        draw = ImageDraw.Draw(mask)
        draw.text(pos, text, fill=255, font=font)
        if outline:
            mask = mask.filter(ImageFilter.MaxFilter(outline if outline > 0 else 1))

    # Safety check: warn if nothing was drawn at all
    bbox = mask.getbbox()
    if bbox is None:
        print("Warning: text mask is empty – nothing was rendered. "
              "Check font path / text position.")

    return mask


def apply_text_to_alpha(img, mask, alpha_value, mode="replace"):
    """
    img: RGBA Image
    mask: 'L' mask where text is white (255)
    alpha_value: 0-255 the alpha to set where mask is white
    mode: "replace" | "min" | "subtract"

    FIX: replaced PIL paste() with numpy direct assignment.

    PIL's paste(src, box, mask) blends using:
        result = (src * mask + dst * (255 - mask) + 127) / 255
    When alpha_value=254 and dst=255 this simplifies to (65152 - mask) / 255.
    For result to reach 254, mask must be >= 128.  FreeType antialiasing on
    small fonts produces many pixels below that threshold, so every modified
    pixel rounds back to 255 — i.e. nothing gets written.

    Numpy direct assignment sets alpha_value for *every* pixel where the mask
    is non-zero, regardless of the exact mask intensity.
    """
    import numpy as np

    if img.mode != "RGBA":
        img = img.convert("RGBA")

    arr      = np.array(img,  dtype=np.uint8)   # (H, W, 4)
    mask_arr = np.array(mask, dtype=np.uint8)   # (H, W)

    where = mask_arr > 0   # any non-zero mask pixel counts as "text"

    if mode == "replace":
        arr[where, 3] = alpha_value
    elif mode == "min":
        arr[where, 3] = np.minimum(arr[where, 3], np.uint8(alpha_value))
    elif mode == "subtract":
        cur = arr[where, 3].astype(np.int16)
        arr[where, 3] = np.clip(cur - alpha_value, 0, 255).astype(np.uint8)
    else:
        raise ValueError("unknown mode")

    return Image.fromarray(arr, mode="RGBA")


# ---------------------------
# UNSAFE / FRAGILE IHDR PATCH
# ---------------------------

def rewrite_ihdr_height_only(png_path_in: str, png_path_out: str, new_height: int):
    """
    WARNING: Simply replaces IHDR height (big-endian 4 bytes) and recalculates IHDR CRC.
    Does NOT modify IDAT. Use only in controlled environments.
    """
    with open(png_path_in, "rb") as f:
        data = bytearray(f.read())

    if not data.startswith(PNG_SIG):
        raise ValueError("Not a PNG")

    pos = len(PNG_SIG)
    if pos + 8 > len(data):
        raise ValueError("Truncated PNG")

    length = struct.unpack(">I", data[pos:pos + 4])[0]
    ctype = bytes(data[pos + 4:pos + 8])
    if ctype != b'IHDR':
        raise ValueError("IHDR not found where expected")

    ihdr_data_start = pos + 8
    if ihdr_data_start + length + 4 > len(data):
        raise ValueError("Corrupt IHDR")

    height_offset = ihdr_data_start + 4
    data[height_offset:height_offset + 4] = struct.pack(">I", int(new_height))

    crc_loc = ihdr_data_start + length
    new_crc = zlib.crc32(b'IHDR' + bytes(data[ihdr_data_start:ihdr_data_start + length])) & 0xffffffff
    data[crc_loc:crc_loc + 4] = struct.pack(">I", new_crc)

    with open(png_path_out, "wb") as f:
        f.write(data)


# FIX: corrected signature – positional-only separator written as /,
#      font given a default of None so it no longer causes SyntaxError
def generate_cropped(input, output, text, /, position=None, font=None,
                     font_size=70, crop_height=None, alpha=254, antialias=True):
    # FIX: removed stray `Image.open(i)` line (i was undefined)
    im = Image.open(input).convert("RGBA")
    w, h = im.size
    target_height = crop_height

    if position is None:
        threshold = int(h - font_size * 1.1 - 1)
        cutout = random.randint(int(h * 0.45), threshold - 10)
        # FIX: clamp upper bound so randint never receives lo > hi
        x_lo = int(w * 0.1)
        x_hi = max(x_lo, int(w - len(text) * font_size * 1.1))
        xpos = random.randint(x_lo, x_hi)
        ypos = random.randint(cutout + 5, threshold)
        pos = (xpos, ypos)
        target_height = cutout
    else:
        # FIX: missing else-branch – pos was undefined when position was given
        pos = position

    try:
        font_obj = ImageFont.truetype(font, font_size) if font else ImageFont.load_default()
    except Exception as e:
        print("Warning: couldn't load font, using default. Error:", e)
        font_obj = ImageFont.load_default()

    mask = render_text_mask((w, h), text, pos, font_obj, antialias=antialias)
    out = apply_text_to_alpha(im, mask, alpha_value=int(alpha), mode="replace")
    out.save(output, "PNG")

    if target_height is not None:
        if target_height < 1 or target_height > h:
            raise Exception("Wrong crop height value")
        try:
            rewrite_ihdr_height_only(output, output, target_height)
        except Exception as e:
            print(f"Failed to rewrite IHDR height: {e}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("input", help="input PNG")
    p.add_argument("output", help="output PNG")
    p.add_argument("--text", required=True, help="text to write into alpha channel")
    p.add_argument("--pos", type=parse_pos, default="10,10", help="x,y position of text (pixels)")
    p.add_argument("--font", default=None, help="path to TTF font (optional)")
    p.add_argument("--size", type=int, default=48, help="font size (px)")
    p.add_argument("--alpha", type=int, default=254, help="alpha value (0-255). 0=cutout")
    p.add_argument("--mode", choices=["replace", "min", "subtract"], default="replace",
                   help="how to apply alpha into existing alpha channel")
    p.add_argument("--antialias", type=lambda v: v.lower() in ("1", "true", "yes"), default=True,
                   help="render text antialiased (default: True)")
    p.add_argument("--outline", type=int, default=0, help="outline radius (px) to fatten the text in mask")

    p.add_argument("--ihdr-height", type=int, default=None,
                   help="Final IHDR height in pixels (unsafe; does not touch IDAT).")
    p.add_argument("--crop-bottom", type=int, default=None,
                   help="Hide N pixels at bottom by reducing IHDR height to h - N (unsafe).")

    args = p.parse_args()

    im = Image.open(args.input).convert("RGBA")
    w, h = im.size

    if args.font:
        try:
            font = ImageFont.truetype(args.font, args.size)
        except Exception as e:
            print("Warning: couldn't load font, using default. Error:", e)
            font = ImageFont.load_default()
    else:
        font = ImageFont.load_default()

    mask = render_text_mask((w, h), args.text, args.pos, font,
                            antialias=args.antialias, outline=args.outline)

    out = apply_text_to_alpha(im, mask, alpha_value=int(args.alpha), mode=args.mode)
    out.save(args.output, "PNG")

    # Verify how many pixels were actually modified
    import numpy as np
    a_arr = np.array(out.getchannel("A"))
    modified = int(np.sum(a_arr != 255))
    print(f"Saved {args.output} (text '{args.text}' at {args.pos}, "
          f"alpha={args.alpha}, mode={args.mode}, modified_pixels={modified})")

    target_height = None
    if args.ihdr_height is not None and args.crop_bottom is not None:
        print("Warning: both --ihdr-height and --crop-bottom given; --ihdr-height takes precedence.")
        target_height = args.ihdr_height
    elif args.ihdr_height is not None:
        target_height = args.ihdr_height
    elif args.crop_bottom is not None:
        target_height = max(1, h - max(0, args.crop_bottom))

    if target_height is not None:
        if target_height < 1 or target_height > h:
            print(f"Error: target IHDR height {target_height} out of bounds (1..{h}). Skipping.")
            return
        try:
            rewrite_ihdr_height_only(args.output, args.output, target_height)
            print(f"Rewrote IHDR height to {target_height} (unsafe). IDAT left unchanged.")
        except Exception as e:
            print(f"Failed to rewrite IHDR height: {e}")


if __name__ == "__main__":
    main()