"""Lectura de QR desde una imagen (requiere: pip install 'qrforge[decode]')."""


def decode(path: str) -> str:
    try:
        import cv2
    except ImportError:
        raise SystemExit("Falta OpenCV. Instalalo con: pip install 'qrforge[decode]'")
    img = cv2.imread(str(path))
    if img is None:
        raise SystemExit(f"No pude abrir la imagen: {path}")
    data, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
    if not data:
        raise SystemExit("No encontré ningún QR en la imagen.")
    return data
