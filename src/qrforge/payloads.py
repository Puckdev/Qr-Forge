"""Constructores de payloads. Cada función devuelve el string que va dentro del QR.

Para agregar un tipo nuevo: escribí una función con type hints y sumala a BUILDERS.
La CLI y el modo batch la levantan automáticamente (parámetros sin default =
argumentos posicionales, con default = opciones --flag).
"""
import re
from datetime import datetime
from urllib.parse import quote


def text(content: str) -> str:
    """Texto libre."""
    return content


def url(link: str) -> str:
    """Enlace web (agrega https:// si falta)."""
    return link if "://" in link else "https://" + link


def _wifi_escape(value: str) -> str:
    for ch in '\\;,:"':
        value = value.replace(ch, "\\" + ch)
    return value


def wifi(ssid: str, password: str = "", security: str = "WPA", hidden: bool = False) -> str:
    """Red WiFi: al escanear, el celu se conecta solo."""
    security = security.upper()
    if security not in {"WPA", "WEP", "NOPASS"}:
        raise ValueError("security debe ser WPA, WEP o nopass")
    if not password:
        security = "nopass"
    out = f"WIFI:T:{security};S:{_wifi_escape(ssid)};"
    if password:
        out += f"P:{_wifi_escape(password)};"
    if hidden:
        out += "H:true;"
    return out + ";"


def email(to: str, subject: str = "", body: str = "") -> str:
    """Email prellenado."""
    params = []
    if subject:
        params.append("subject=" + quote(subject, safe=""))
    if body:
        params.append("body=" + quote(body, safe=""))
    return f"mailto:{to}" + ("?" + "&".join(params) if params else "")


def sms(number: str, message: str = "") -> str:
    """SMS prellenado."""
    return f"SMSTO:{number}:{message}"


def phone(number: str) -> str:
    """Llamada telefónica."""
    return f"tel:{number}"


def geo(lat: float, lon: float) -> str:
    """Ubicación geográfica."""
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("coordenadas fuera de rango")
    return f"geo:{lat},{lon}"


def whatsapp(number: str, message: str = "") -> str:
    """Chat de WhatsApp (número con código de país, ej. 5491122334455)."""
    digits = re.sub(r"\D", "", number)
    if not digits:
        raise ValueError("número inválido")
    link = f"https://wa.me/{digits}"
    return link + (f"?text={quote(message, safe='')}" if message else "")


def _vc(value: str) -> str:
    return value.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def vcard(name: str, phone_number: str = "", mail: str = "", org: str = "",
          title: str = "", website: str = "", address: str = "") -> str:
    """Tarjeta de contacto (vCard 3.0)."""
    parts = name.strip().split()
    last, first = (parts[-1], " ".join(parts[:-1])) if len(parts) > 1 else (name, "")
    lines = ["BEGIN:VCARD", "VERSION:3.0", f"N:{_vc(last)};{_vc(first)};;;", f"FN:{_vc(name)}"]
    for key, val in [("ORG", org), ("TITLE", title), ("TEL", phone_number),
                     ("EMAIL", mail), ("URL", website), ("ADR", address)]:
        if val:
            lines.append(f"ADR:;;{_vc(val)};;;;" if key == "ADR" else f"{key}:{_vc(val)}")
    lines.append("END:VCARD")
    return "\n".join(lines)


def _ical_dt(value: str) -> str:
    return datetime.fromisoformat(value).strftime("%Y%m%dT%H%M%S")


def event(title: str, start: str, end: str = "", location: str = "", description: str = "") -> str:
    """Evento de calendario. Fechas como 2026-12-31T21:00."""
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "BEGIN:VEVENT", f"SUMMARY:{_vc(title)}",
             f"DTSTART:{_ical_dt(start)}", f"DTEND:{_ical_dt(end or start)}"]
    if location:
        lines.append(f"LOCATION:{_vc(location)}")
    if description:
        lines.append(f"DESCRIPTION:{_vc(description)}")
    lines += ["END:VEVENT", "END:VCALENDAR"]
    return "\n".join(lines)


def otp(secret: str, account: str, issuer: str = "") -> str:
    """Alta de 2FA (TOTP) para Google Authenticator, Authy, etc."""
    secret = secret.replace(" ", "").upper()
    label = quote(f"{issuer}:{account}" if issuer else account, safe="@:")
    out = f"otpauth://totp/{label}?secret={secret}"
    return out + (f"&issuer={quote(issuer, safe='')}" if issuer else "")


def crypto(address: str, coin: str = "bitcoin", amount: float = 0.0, label: str = "") -> str:
    """Pedido de pago en cripto (bitcoin, litecoin, ethereum...)."""
    params = []
    if amount:
        params.append(f"amount={amount}")
    if label:
        params.append("label=" + quote(label, safe=""))
    return f"{coin}:{address}" + ("?" + "&".join(params) if params else "")


BUILDERS = {
    "text": text, "url": url, "wifi": wifi, "email": email, "sms": sms,
    "phone": phone, "geo": geo, "whatsapp": whatsapp, "vcard": vcard,
    "event": event, "otp": otp, "crypto": crypto,
}
