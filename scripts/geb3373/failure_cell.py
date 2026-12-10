"""Restaurant image: set the Starbucks outcome like the two Success cells (Ian, 2026-12-02).

    python scripts/geb3373/failure_cell.py SRC.png OUT.png FONT_DIR   # FONT_DIR holds roboto500.ttf and roboto800.ttf (Google Fonts)
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
src, out, fonts = sys.argv[1:4]
im = Image.open(src).convert("RGBA")
assert im.size == (1752, 897)
a = np.array(im).astype(int)
red = (a[..., 0] - a[..., 1] > 80)
assert red[740:830, 840:1200].sum() > 2000            # the old one-line "Failure: closed 61 of 84 stores (2008)."
core = a[740:830, 840:1200][red[740:830, 840:1200] & (a[740:830, 840:1200, 1] < 40)][:, :3]
red_col = tuple(int(v) for v in np.median(core, axis=0))
icon = im.crop((764, 737, 821, 794))                   # the X badge with a little pink round it
pink = (252, 218, 215, 255)
d = ImageDraw.Draw(im)
d.rectangle((752, 734, 1215, 836), fill=pink)          # clear the old text and badge
im.alpha_composite(icon, (765, 716))                   # badge at the Success badges' height
hd = ImageFont.truetype(fonts + "/roboto800.ttf", 39)
bd = ImageFont.truetype(fonts + "/roboto500.ttf", 24)
d = ImageDraw.Draw(im)
# cap tops as measured on the Success cells: heading 727, lines 777 and 807
def put(x, cap_top, text, font, fill):
    top = font.getbbox("H")[1]
    d.text((x, cap_top - top), text, font=font, fill=fill)
put(838, 727, "Failure", hd, red_col)
put(806, 777, "Closed 61 of its 84 stores", bd, (20, 24, 45))
put(806, 807, "in 2008.", bd, (20, 24, 45))
im.save(out)
print("red", red_col)
