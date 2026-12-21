#!/usr/bin/env python3
"""Builds every Nattermate icon and splash image from one drawing (the "board bubble").
Needs rsvg-convert and Pillow. Run from the project folder: python3 scripts/make_icons.py
Optional: python3 scripts/make_icons.py "#2F5FB3" out_dir  -> one colour variant only (for alternate icons)."""
import os, subprocess, sys, tempfile
from PIL import Image

TEAL, CORAL, MIST, WHITE = '#0E5E63', '#FF7A5C', '#DCEDEC', '#FFFFFF'
# app icon colours the person can pick (Settings, Display). Keep in step with ICON_COLS in index.html
COLOURS = {'Teal': TEAL, 'Blue': '#2F5FB3', 'Purple': '#6B4BB8', 'Berry': '#B8325A', 'Orange': '#C2501F', 'Green': '#3E7A28', 'Charcoal': '#1F2A2E'}

def glyph(bg=TEAL):
    # 120 x 120 design grid: a white speech bubble made of four buttons, the first one coral
    return f'''<g transform="translate(0 2)">
<path d="M26 28 H94 A10 10 0 0 1 104 38 V76 A10 10 0 0 1 94 86 H52 L34 100 L37 86 H26 A10 10 0 0 1 16 76 V38 A10 10 0 0 1 26 28 Z" fill="{WHITE}"/>
<rect x="26" y="38" width="30" height="17" rx="5" fill="{CORAL}"/><rect x="64" y="38" width="30" height="17" rx="5" fill="{MIST}"/>
<rect x="26" y="59" width="30" height="17" rx="5" fill="{MIST}"/><rect x="64" y="59" width="30" height="17" rx="5" fill="{MIST}"/></g>'''

def svg(size_units, inner, bg=None, shape='square', scale=1.0):
    s = size_units
    back = ''
    if bg and shape == 'square': back = f'<rect width="{s}" height="{s}" fill="{bg}"/>'
    if bg and shape == 'rounded': back = f'<rect width="{s}" height="{s}" rx="{s*0.22}" fill="{bg}"/>'
    if bg and shape == 'circle': back = f'<circle cx="{s/2}" cy="{s/2}" r="{s/2}" fill="{bg}"/>'
    k = scale * s / 120
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s} {s}">{back}'
            f'<g transform="translate({s/2} {s/2}) scale({k}) translate(-60 -60)">{inner}</g></svg>')

def png(svg_text, px, path, opaque=False, bg=TEAL):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with tempfile.NamedTemporaryFile('w', suffix='.svg', delete=False) as f: f.write(svg_text)
    subprocess.run(['rsvg-convert', '-w', str(px), '-h', str(px), f.name, '-o', path], check=True)
    os.unlink(f.name)
    if opaque:  # App Store icons must have no transparency
        im = Image.open(path).convert('RGBA'); base = Image.new('RGBA', im.size, bg); base.alpha_composite(im); base.convert('RGB').save(path)

def splash(w, h, path, bg=TEAL):
    s = min(w, h); tmp = path + '.tmp.png'
    png(svg(120, glyph(), None, scale=1.0), int(s * 0.32), tmp)
    im = Image.new('RGB', (w, h), bg); g = Image.open(tmp).convert('RGBA')
    im.paste(g, ((w - g.width) // 2, (h - g.height) // 2), g); im.save(path); os.unlink(tmp)

def android(bg, res, suffix=''):
    for d, px in {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}.items():
        png(svg(120, glyph(), bg, 'rounded', 0.92), px, f'{res}/mipmap-{d}/ic_launcher{suffix}.png')
        png(svg(120, glyph(), bg, 'circle', 0.8), px, f'{res}/mipmap-{d}/ic_launcher{suffix}_round.png')
        # adaptive icon foreground: 108dp canvas, artwork kept inside the 66dp safe circle
        png(svg(108, glyph(), None, scale=0.58), int(px * 108 / 48), f'{res}/mipmap-{d}/ic_launcher{suffix}_foreground.png')

if __name__ == '__main__':
    if len(sys.argv) > 2:  # one colour variant
        col, out = sys.argv[1], sys.argv[2]
        png(svg(120, glyph(), col), 1024, f'{out}/icon-1024.png', opaque=True, bg=col); sys.exit()
    # website
    open('icon.svg', 'w').write(svg(120, glyph(), TEAL))
    png(svg(120, glyph(), TEAL), 180, 'icon-180.png', opaque=True)
    png(svg(120, glyph(), TEAL), 192, 'icon-192.png', opaque=True)
    png(svg(120, glyph(), TEAL, scale=0.84), 512, 'icon-512.png', opaque=True)  # maskable: inside the safe zone
    # Android
    res = 'android/app/src/main/res'
    if os.path.isdir(res):
        android(TEAL, res)
        for sub in os.listdir(res):
            p = f'{res}/{sub}/splash.png'
            if os.path.exists(p):
                w, h = Image.open(p).size; splash(w, h, p)
    # iOS
    ios = 'ios/App/App/Assets.xcassets'
    if os.path.isdir(ios):
        png(svg(120, glyph(), TEAL), 1024, f'{ios}/AppIcon.appiconset/AppIcon-512@2x.png', opaque=True)
        for n in ('splash-2732x2732.png', 'splash-2732x2732-1.png', 'splash-2732x2732-2.png'):
            splash(2732, 2732, f'{ios}/Splash.imageset/{n}')
    # colour choices: web home-screen icons, Android launcher aliases, iOS alternate icons
    os.makedirs('icons', exist_ok=True)
    for name, col in COLOURS.items():
        png(svg(120, glyph(), col), 180, f'icons/icon-180-{name.lower()}.png', opaque=True, bg=col)
        if name == 'Teal': continue
        if os.path.isdir(res):
            for d, px in {'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}.items():
                png(svg(120, glyph(), col, 'rounded', 0.92), px, f'{res}/mipmap-{d}/ic_launcher_{name.lower()}.png')
                png(svg(120, glyph(), col, 'circle', 0.8), px, f'{res}/mipmap-{d}/ic_launcher_{name.lower()}_round.png')
            for kind in ('', '_round'):
                open(f'{res}/mipmap-anydpi-v26/ic_launcher_{name.lower()}{kind}.xml', 'w').write(
                    '<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
                    f'    <background android:drawable="@color/ic_bg_{name.lower()}"/>\n    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n</adaptive-icon>\n')
            open(f'{res}/values/ic_icon_colours.xml', 'w').write('<?xml version="1.0" encoding="utf-8"?>\n<resources>\n' + ''.join(
                f'    <color name="ic_bg_{n.lower()}">{c}</color>\n' for n, c in COLOURS.items() if n != 'Teal') + '</resources>\n')
        if os.path.isdir(ios):
            d = f'{ios}/Icon{name}.appiconset'; os.makedirs(d, exist_ok=True)
            png(svg(120, glyph(), col), 1024, f'{d}/icon-1024.png', opaque=True, bg=col)
            open(f'{d}/Contents.json', 'w').write('{\n  "images" : [ { "filename" : "icon-1024.png", "idiom" : "universal", "platform" : "ios", "size" : "1024x1024" } ],\n  "info" : { "author" : "xcode", "version" : 1 }\n}\n')
    print('Icons and splash screens made.')
