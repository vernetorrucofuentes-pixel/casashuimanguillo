#!/usr/bin/env python3
"""Crea versiones .webp (máx. 1800 px, calidad 80) de todo lo que hay en img/.
Requiere:  pip install pillow    Uso (desde la carpeta del sitio):  python optimizar_imagenes.py"""
from pathlib import Path
from PIL import Image, ImageOps

for p in sorted(Path("img").rglob("*")):
    if p.suffix.lower() in (".jpg", ".jpeg", ".png"):
        im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
        im.thumbnail((1800, 1800))
        out = p.with_suffix(".webp")
        im.save(out, "WEBP", quality=80, method=6)
        print(f"{p.name}: {p.stat().st_size // 1024} KB → {out.stat().st_size // 1024} KB")