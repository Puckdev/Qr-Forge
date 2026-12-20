"""Renderizado: colores, estilos de módulos, logo central y formatos PNG/JPG/SVG."""
from pathlib import Path

import qrcode
from PIL import ImageColor
from qrcode.constants import ERROR_CORRECT_H, ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q
from qrcode.image.styledpil import StyledPilImage
from qrcode.image.styles.colormasks import SolidFillColorMask
from qrcode.image.styles.moduledrawers import (
    CircleModuleDrawer, GappedSquareModuleDrawer, HorizontalBarsDrawer,
    RoundedModuleDrawer, SquareModuleDrawer, VerticalBarsDrawer,
)
from qrcode.image.svg import SvgPathImage

EC_LEVELS = {"L": ERROR_CORRECT_L, "M": ERROR_CORRECT_M, "Q": ERROR_CORRECT_Q, "H": ERROR_CORRECT_H}
STYLES = {
    "square": SquareModuleDrawer, "rounded": RoundedModuleDrawer, "circle": CircleModuleDrawer,
    "gapped": GappedSquareModuleDrawer, "vertical": VerticalBarsDrawer,
    "horizontal": HorizontalBarsDrawer,
}


def make_qr(data: str, ec: str = "M", box_size: int = 10, border: int = 4, logo: str = ""):
    """Arma el objeto QR. Con logo se fuerza corrección H para que siga escaneando."""
    level = "H" if logo else ec.upper()
    qr = qrcode.QRCode(error_correction=EC_LEVELS[level], box_size=box_size, border=border)
    qr.add_data(data)
    qr.make(fit=True)
    return qr


def save(data: str, out, fill: str = "black", back: str = "white", style: str = "square",
         ec: str = "M", box_size: int = 10, border: int = 4, logo: str = "") -> Path:
    """Genera el QR y lo guarda; el formato sale de la extensión (png, jpg, svg)."""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    qr = make_qr(data, ec, box_size, border, logo)

    if out.suffix.lower() == ".svg":
        svg = qr.make_image(image_factory=SvgPathImage)
        svg.save(str(out))
        if fill.lower() not in ("black", "#000", "#000000"):
            hex_fill = "#%02x%02x%02x" % ImageColor.getrgb(fill)[:3]
            out.write_text(out.read_text().replace("#000000", hex_fill))
        return out

    img = qr.make_image(
        image_factory=StyledPilImage,
        module_drawer=STYLES[style](),
        color_mask=SolidFillColorMask(back_color=ImageColor.getrgb(back)[:3],
                                      front_color=ImageColor.getrgb(fill)[:3]),
        embeded_image_path=logo or None,
    )
    if out.suffix.lower() in (".jpg", ".jpeg"):
        img = img.convert("RGB")
    img.save(out)
    return out


def print_terminal(data: str, ec: str = "M") -> None:
    """Dibuja el QR en la terminal."""
    make_qr(data, ec, border=2).print_ascii(invert=True)
