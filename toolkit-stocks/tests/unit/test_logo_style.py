'''style_logo: tone softening + neumorphic inset, verified on synthetic PNGs
(solid canvases — no fixtures, no provider calls).'''
import io

import pytest
from PIL import Image

from lib.functions import logo_style


def _png(size=(512, 512), color=(255, 0, 0, 255)):
	img = Image.new("RGBA", size, color)
	buf = io.BytesIO()
	img.save(buf, "PNG")
	return buf.getvalue()


def _pixels(data, points):
	img = Image.open(io.BytesIO(data))
	return {p: img.getpixel(p) for p in points}


def test_output_is_png_same_dimensions():
	out = Image.open(io.BytesIO(logo_style.style_logo(_png())))
	assert out.format == "PNG"
	assert out.size == (512, 512)
	assert out.mode == "RGBA"


def test_center_pixel_keeps_brand_color():
	# Pure red softened by 0.10: R drops to 242, G/B rise to 13. The center
	# is far from both inset bands, so it isolates the tone step.
	r, g, b, _ = _pixels(logo_style.style_logo(_png()), [(256, 256)])[(256, 256)]
	assert r == 242
	assert g == b == 13


def test_white_is_softened_not_pure():
	center = _pixels(logo_style.style_logo(_png(color=(255, 255, 255, 255))), [(256, 256)])
	r, g, b, a = center[(256, 256)]
	assert (r, g, b) == (242, 242, 242)
	assert a == 255


def test_black_is_lifted_off_zero():
	center = _pixels(logo_style.style_logo(_png(color=(0, 0, 0, 255))), [(256, 256)])
	r, g, b, a = center[(256, 256)]
	assert (r, g, b) == (13, 13, 13)
	assert a == 255


def test_dark_band_on_left_bottom():
	out = _pixels(
		logo_style.style_logo(_png()),
		[(256, 256), (10, 500)],  # center vs bottom-left edge
	)
	dark, center = out[(10, 500)], out[(256, 256)]
	assert sum(dark[:3]) < sum(center[:3]) - 20


def test_light_band_on_top_right():
	out = _pixels(
		logo_style.style_logo(_png()),
		[(256, 256), (500, 10)],  # center vs top-right edge
	)
	light, center = out[(500, 10)], out[(256, 256)]
	assert sum(light[:3]) > sum(center[:3]) + 10


def test_dark_and_light_are_symmetric():
	# CSS-style absolute shifts: dark and light move channels equally.
	pixels = _pixels(
		logo_style.style_logo(_png()),
		[(256, 256), (10, 500), (500, 10)],
	)
	delta_dark = sum(pixels[(256, 256)][:3]) - sum(pixels[(10, 500)][:3])
	delta_light = sum(pixels[(500, 10)][:3]) - sum(pixels[(256, 256)][:3])
	assert abs(delta_dark - delta_light) <= 12


def test_transparent_canvas_survives():
	out = logo_style.style_logo(_png(color=(0, 0, 0, 0)))
	img = Image.open(io.BytesIO(out))
	assert img.size == (512, 512)
	assert img.getpixel((256, 256))[3] == 0


def test_undecodable_data_raises():
	with pytest.raises(Exception):
		logo_style.style_logo(b"not-a-png")


def test_band_constants_match_the_plan():
	assert logo_style.SOFTEN == 0.10
	assert logo_style.DARK_STRENGTH == logo_style.LIGHT_STRENGTH
