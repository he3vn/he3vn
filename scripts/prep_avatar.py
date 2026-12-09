"""
Prepare the profile avatar art for clean ASCII conversion (PIL only, no cv2/rembg).

The avatar is a light figure on a deep blue field. Plain grayscale mixes the two
(the field is mid-toned), so this uses the RED channel only: in the blue field
red is near zero, while the figure and lettering are bright. Steps:

  1. square-crop around the centre
  2. take the red channel
  3. autocontrast (stretch so the figure separates from the field)
  4. invert, so the figure becomes dark (dense ASCII) and the field blank
  5. gamma lift so the mids sit in the sparse half of the ramp

Output: source-prepped.png (grayscale), consumed by make_ascii_svg.py.

    python scripts/prep_avatar.py [input.png] [output.png]
"""
import os
import sys

from PIL import Image, ImageEnhance, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
INP = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "source-avatar.png")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "source-prepped.png")

GAMMA = 1.05  # mids stay put; the deep field is already pushed to blank

im = Image.open(INP).convert("RGB")

# 1. square crop around the centre
w, h = im.size
side = min(w, h)
x0 = (w - side) // 2
y0 = (h - side) // 2
im = im.crop((x0, y0, x0 + side, y0 + side)).resize((512, 512), Image.LANCZOS)

# 2. red channel only: the blue field goes near zero, the figure stays bright
gray = im.split()[0]

# 3. stretch the tones so the figure separates from the field
gray = ImageOps.autocontrast(gray, cutoff=1)

# 4. invert: the light figure becomes the dark subject
gray = ImageOps.invert(gray)

# 5. gentle global contrast + gamma
gray = ImageEnhance.Contrast(gray).enhance(1.05)
gray = gray.point(lambda p: int(255 * ((p / 255) ** GAMMA)))

gray.save(OUT)
print("wrote", OUT, gray.size)
