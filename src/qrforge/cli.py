"""CLI: un subcomando por tipo de QR, más batch y decode."""
import argparse
import csv
import inspect
from pathlib import Path

from .payloads import BUILDERS


def _add_builder_args(sub, fn):
    for name, p in inspect.signature(fn).parameters.items():
        if p.default is inspect.Parameter.empty:
            sub.add_argument(name, type=p.annotation if p.annotation in (int, float) else str)
        elif p.annotation is bool:
            sub.add_argument("--" + name.replace("_", "-"), action="store_true")
        else:
            sub.add_argument("--" + name.replace("_", "-"), default=p.default,
                             type=p.annotation if p.annotation in (int, float) else str)


def _coerce(fn, row: dict) -> dict:
    """Convierte una fila de CSV (strings) a los tipos que pide el builder."""
    kwargs = {}
    for name, p in inspect.signature(fn).parameters.items():
        raw = (row.get(name) or "").strip()
        if not raw:
            if p.default is inspect.Parameter.empty:
                raise ValueError(f"falta la columna '{name}'")
            continue
        if p.annotation is bool:
            kwargs[name] = raw.lower() in ("1", "true", "yes", "si", "sí", "x")
        elif p.annotation in (int, float):
            kwargs[name] = p.annotation(raw)
        else:
            kwargs[name] = raw
    return kwargs


def _parsers():
    style = argparse.ArgumentParser(add_help=False)
    g = style.add_argument_group("estilo")
    g.add_argument("--fill", default="black", help="color de los módulos (nombre o #hex)")
    g.add_argument("--back", default="white", help="color de fondo")
    g.add_argument("--style", default="square",
                   choices=["square", "rounded", "circle", "gapped", "vertical", "horizontal"])
    g.add_argument("--size", type=int, default=10, help="píxeles por módulo")
    g.add_argument("--border", type=int, default=4, help="margen en módulos")
    g.add_argument("--ec", default="M", choices=list("LMQH"), help="corrección de errores")
    g.add_argument("--logo", default="", help="imagen para poner en el centro")

    out = argparse.ArgumentParser(add_help=False)
    out.add_argument("-o", "--output", default="qr.png", help="archivo (.png .jpg .svg)")
    out.add_argument("--terminal", action="store_true", help="mostrar también en la terminal")

    parser = argparse.ArgumentParser(prog="qrforge", description="Generador de códigos QR.")
    subs = parser.add_subparsers(dest="cmd", required=True)
    for name, fn in BUILDERS.items():
        sub = subs.add_parser(name, parents=[style, out], help=(fn.__doc__ or "").split("\n")[0])
        _add_builder_args(sub, fn)

    b = subs.add_parser("batch", parents=[style], help="generar muchos QR desde un CSV")
    b.add_argument("csv", help="CSV con columnas: type, name (opcional) y los campos de cada tipo")
    b.add_argument("--outdir", default="out")
    b.add_argument("--format", default="png", choices=["png", "jpg", "svg"])

    d = subs.add_parser("decode", help="leer un QR desde una imagen")
    d.add_argument("image")
    return parser


def main(argv=None) -> int:
    args = _parsers().parse_args(argv)

    if args.cmd == "decode":
        from .decode import decode
        print(decode(args.image))
        return 0

    from . import render  # import tardío: decode/--help no necesitan qrcode
    opts = dict(fill=args.fill, back=args.back, style=args.style, ec=args.ec,
                box_size=args.size, border=args.border, logo=args.logo)

    if args.cmd == "batch":
        with open(args.csv, newline="", encoding="utf-8-sig") as f:
            for i, row in enumerate(csv.DictReader(f), start=1):
                try:
                    fn = BUILDERS[row["type"].strip()]
                    data = fn(**_coerce(fn, row))
                except (KeyError, ValueError) as e:
                    print(f"fila {i}: error ({e})")
                    continue
                name = (row.get("name") or f"qr_{i:03d}").strip()
                print("✓", render.save(data, Path(args.outdir) / f"{name}.{args.format}", **opts))
        return 0

    fn = BUILDERS[args.cmd]
    data = fn(**{n: getattr(args, n) for n in inspect.signature(fn).parameters})
    path = render.save(data, args.output, **opts)
    if args.terminal:
        render.print_terminal(data, args.ec)
    print(f"✓ {path}")
    return 0
