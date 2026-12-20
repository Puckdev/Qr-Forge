import pytest

pytest.importorskip("qrcode")
from qrforge import render  # noqa: E402


@pytest.mark.parametrize("ext", ["png", "jpg", "svg"])
def test_save_formats(tmp_path, ext):
    out = render.save("hola", tmp_path / f"qr.{ext}", fill="#1a237e", style="rounded")
    assert out.exists() and out.stat().st_size > 0
