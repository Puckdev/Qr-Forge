# qrforge

Generador de códigos QR desde la terminal: no solo links, también WiFi, contactos,
eventos, 2FA, WhatsApp y más. Con colores, estilos, logo en el centro, modo batch
y lector de QR.

## Instalación

```bash
pip install -e .            # generar QR
pip install -e ".[decode]"  # + leer QR desde imágenes
pip install -e ".[dev]"     # + tests
```

## Uso

```bash
qrforge url midominio.com -o web.png
qrforge wifi MiRed --password clave123 -o wifi.png
qrforge whatsapp +5491122334455 --message "Hola!" -o wsp.png
qrforge vcard "Ana Pérez" --phone-number +5491122334455 --mail ana@mail.com --org Acme
qrforge event "Asado" 2026-12-31T21:00 --location "Mi casa"
qrforge geo -34.6037 -58.3816
qrforge otp JBSWY3DPEHPK3PXP ana@mail.com --issuer MiApp
qrforge crypto bc1q... --amount 0.01
qrforge text "Hola mundo" --terminal      # también lo dibuja en la terminal
```

Tipos: `text url wifi email sms phone geo whatsapp vcard event otp crypto`.
Cada uno acepta `--help` para ver sus campos.

### Estilo

```bash
qrforge url midominio.com --fill "#1a237e" --back "#e8eaf6" --style rounded
qrforge url midominio.com --logo logo.png -o con_logo.png   # fuerza corrección H
qrforge url midominio.com -o vector.svg                      # SVG
```

Estilos: `square rounded circle gapped vertical horizontal`. Formatos: `.png .jpg .svg`.

### Batch desde CSV

```bash
qrforge batch examples/batch.csv --outdir out --style rounded
```

El CSV lleva una columna `type`, una `name` opcional (nombre del archivo) y las
columnas de los campos de cada tipo. Ver `examples/batch.csv`.

### Leer un QR

```bash
qrforge decode foto.png
```

## Agregar un tipo nuevo

Escribí una función en `src/qrforge/payloads.py` con type hints y sumala a `BUILDERS`.
La CLI y el batch la toman solos.

## Tests

```bash
pytest
```

## Ideas para seguir

- Interfaz web (Flask/FastAPI) generada a partir de `BUILDERS`
- Rellenos con degradé y QR con forma de logo
- Tipos extra: Pix / Mercado Pago, Spotify, App Store / Play Store
