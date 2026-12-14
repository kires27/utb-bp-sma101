'''Logo styling for logo downloads, applied before Storage upload.

Tone softening + neumorphic inset emboss.

Tone softening: a linear compression of every channel toward mid-gray 128
(v' = 128 + (v - 128) * (1 - SOFTEN)), so pure white drops slightly below
255 and pure black rises slightly above 0 — the tile reads as "slightly
grayed" paper instead of a glaring white/black block. Brand colors keep
their saturation; only the extremes are pulled in.

Neumorphic inset emboss emulating CSS inset box-shadows:
  inset +dx -dy blur -> uncovered band hugs left/bottom edges -> dark
  inset -dx +dy blur -> uncovered band hugs right/top edges   -> light
The band mask is "full canvas minus the square translated by the offset",
gaussian-blurred, then applied as an ABSOLUTE channel shift (subtract /
add), like the CSS palette trick of darkening/lightening the background
color by a fixed amount — equal visual weight on dark and light logos.
'''
from io import BytesIO

from PIL import Image, ImageChops, ImageFilter

SOFTEN = 0.10			# contrast compression toward 128 (white 255 -> 242, black 0 -> 13)
SHADOW_OFFSET = 16		# diagonal band offset, px (CSS: ~2px on the 64px tile)
SHADOW_BLUR = 10		# gaussian blur of the band, px (kept tight so the rim stays visible at 64px)
DARK_STRENGTH = 12		# max channel delta subtracted in the dark band
LIGHT_STRENGTH = 12		# max channel delta added in the light band


def _inset_band(size: tuple[int, int], dx: int, dy: int) -> Image.Image:
	'''Blurred L-mask of the inset-shadow region for offset (dx, dy).'''
	w, h = size
	shifted = Image.new("L", size, 0)
	# The translated square, clipped to the canvas. Its inverse is the
	# uncovered band along the shadow edges (wider in the corners).
	shifted.paste(255, (dx, dy, w + dx, h + dy))
	band = ImageChops.invert(shifted)
	return band.filter(ImageFilter.GaussianBlur(SHADOW_BLUR))


def _apply_band(img: Image.Image, band: Image.Image, strength: int, lighten: bool) -> Image.Image:
	'''Shift channels by the blurred band (absolute delta, CSS-style).'''
	scaled = band.point(lambda v: v * strength // 255)
	delta = Image.merge("RGB", (scaled, scaled, scaled))
	rgb = ImageChops.add(img.convert("RGB"), delta) if lighten \
		else ImageChops.subtract(img.convert("RGB"), delta)
	out = rgb.convert("RGBA")
	out.putalpha(img.getchannel("A"))
	return out


def _soften(img: Image.Image, amount: float) -> Image.Image:
	'''Compress every channel toward mid-gray by `amount` (0 = untouched).

	A single 256-entry LUT: v' = 128 + (v - 128) * (1 - amount). Applied to
	RGB only, alpha untouched, so transparent logos keep their edges.
	'''
	lut = [round(128 + (v - 128) * (1 - amount)) for v in range(256)]
	rgb = img.convert("RGB").point(lut * 3).convert("RGBA")
	rgb.putalpha(img.getchannel("A"))
	return rgb


def style_logo(data: bytes) -> bytes:
	'''Soften tone + neumorphic inset on one PNG. Raises on undecodable data.'''
	img = Image.open(BytesIO(data)).convert("RGBA")
	img = _soften(img, SOFTEN)

	dx, dy = SHADOW_OFFSET, -SHADOW_OFFSET
	img = _apply_band(img, _inset_band(img.size, dx, dy), DARK_STRENGTH, lighten=False)
	img = _apply_band(img, _inset_band(img.size, -dx, -dy), LIGHT_STRENGTH, lighten=True)

	out = BytesIO()
	img.save(out, "PNG", optimize=True)
	return out.getvalue()
