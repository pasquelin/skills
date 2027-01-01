#!/usr/bin/env python3
"""Shows drawings on one PNG, so that one look is enough to judge them.

  sheet.py drawing.svg [-o sheet.png]        large, grey, blurred, 64 px, light and dark
  sheet.py a.svg b.svg c.svg [-o sheet.png]  the drawings side by side
  sheet.py drawing.svg --png 1200 [-o x.png] the drawing alone, 1200 px wide

Needs Chrome, Chromium or Edge (or its path in CHROME). Warns about frequent defects of the file.
"""
import argparse, os, re, shutil, signal, subprocess, sys, tempfile, time
import xml.etree.ElementTree as ET
from pathlib import Path

NAMES = ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'microsoft-edge', 'chrome', 'msedge')
PATHS = ('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Chromium.app/Contents/MacOS/Chromium',
         '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge', r'C:\Program Files\Google\Chrome\Application\chrome.exe',
         r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')


def browser():
    found = [os.environ.get('CHROME')] + [shutil.which(n) for n in NAMES] + [p for p in PATHS if Path(p).exists()]
    return next((f for f in found if f), None)


def check(path):
    """Returns the height / width ratio and the warnings. Stops on a file that is not valid."""
    text = path.read_text(encoding='utf-8')
    try:
        root = ET.fromstring(text)
    except ET.ParseError as error:
        sys.exit(f'{path.name}: not valid XML: {error}')
    notes = []
    box = [float(n) for n in re.split(r'[\s,]+', root.get('viewBox', '').strip()) if n]
    if len(box) != 4 or box[2] <= 0:
        notes.append('no viewBox: the image will not change size well')
        size = [float(re.match(r'[\d.]+', root.get(k, '')).group()) if re.match(r'[\d.]+', root.get(k, '')) else 800 for k in ('width', 'height')]
        box = [0, 0, *size]
    ids = re.findall(r'\sid="([^"]+)"', text)
    double = sorted({i for i in ids if ids.count(i) > 1})
    lost = sorted(set(re.findall(r'url\(["\']?#([^)"\']+)', text) + re.findall(r'href="#([^"]+)"', text)) - set(ids))
    colours = {c.lower() for c in re.findall(r'#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b(?![0-9a-zA-Z_-])', text) if c[1:] not in ids}
    if double:
        notes.append('id used twice: ' + ', '.join(double[:5]))
    if lost:
        notes.append('link to an absent id: ' + ', '.join(lost[:5]))
    if re.search(r'<script|(href|src)="https?:', text):
        notes.append('script or external file: an <img> will not show it')
    if len(text) > 200_000:
        notes.append(f'{len(text) // 1000} kB: heavy')
    print(f'{path.name}: {box[2]:g} × {box[3]:g}, {sum(1 for _ in root.iter())} elements, {len(colours)} colours')
    for note in notes:
        print(f'  ! {note}')
    return box[3] / box[2]


def cell(uri, width, ratio, label, css='', back='#fff'):
    return (f'<figure style="background:{back}"><img src="{uri}" style="width:{width}px;height:{round(width * ratio)}px;{css}">'
            f'<figcaption>{label}</figcaption></figure>')


def page(files, ratios):
    """Returns the HTML of the sheet and its size."""
    uris = [f.resolve().as_uri() for f in files]
    if len(files) > 1:
        columns = min(3, len(files))
        cells = ''.join(cell(u, 480, r, f.stem) for u, r, f in zip(uris, ratios, files))
        rows = -(-len(files) // columns)
        return f'<main style="width:{columns * 496}px">{cells}</main>', columns * 496, round(rows * (480 * max(ratios) + 40))
    u, r = uris[0], ratios[0]
    big = 1200 if r <= .75 else 800
    small = (cell(u, 290, r, 'grey', 'filter:grayscale(1)') + cell(u, 290, r, 'blurred', 'filter:blur(7px)')
             + cell(u, 64, r, '64 px') + cell(u, 130, r, 'on dark', back='#15171c'))
    height = round(max(big * r + 40, 580 * r + max(64, 130) * r + 130))
    return (f'<main style="width:{big + 330}px;display:grid;grid-template-columns:{big + 16}px 306px;align-items:start">{cell(u, big, r, "large")}'
            f'<div>{small}</div></main>'), big + 330, height


def shoot(chrome, html, width, height, out):
    """Chrome may stay alive after it wrote the image: wait for the file, then stop only this process."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        source, image = Path(tmp, 'sheet.html'), Path(tmp, 'sheet.png')
        source.write_text('<!doctype html><meta charset="utf-8"><style>body,figure{margin:0}html{background:#fff}figure{display:inline-block;'
                          'padding:8px;vertical-align:top}img{display:block}figcaption{font:13px/18px sans-serif;color:#777}</style>' + html, encoding='utf-8')
        run = subprocess.Popen([chrome, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', '--allow-file-access-from-files',
                                f'--user-data-dir={tmp}/profile', f'--window-size={width},{height}', '--default-background-color=00000000',
                                f'--screenshot={image}', source.as_uri()],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=os.name != 'nt')
        size, end = -1, time.time() + 90
        while time.time() < end:
            now = image.stat().st_size if image.exists() else -1
            if now > 0 and now == size:
                break
            if run.poll() is not None and now <= 0:
                break
            size = now
            time.sleep(.3)
        if run.poll() is None:
            os.killpg(run.pid, signal.SIGTERM) if os.name != 'nt' else run.terminate()
            try:
                run.wait(5)
            except subprocess.TimeoutExpired:
                run.kill()
        if not image.exists() or not image.stat().st_size:
            sys.exit('the browser wrote no image in 90 s: the computer may be busy, run again')
        shutil.copyfile(image, out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('files', nargs='+', type=Path)
    parser.add_argument('-o', '--out', type=Path)
    parser.add_argument('--png', type=int, metavar='WIDTH')
    args = parser.parse_args()
    missing = [str(f) for f in args.files if not f.is_file()]
    if missing:
        sys.exit('absent: ' + ', '.join(missing))
    if args.png is not None and (len(args.files) > 1 or args.png < 1):
        sys.exit('--png takes one drawing and a width above 0')
    ratios = [check(f) for f in args.files]
    chrome = browser()
    if not chrome:
        sys.exit('no Chrome, Chromium or Edge: give its path in CHROME, or look at the drawing in a browser')
    if args.png:
        height = round(args.png * ratios[0])
        html = f'<style>html{{background:none}}</style><img src="{args.files[0].resolve().as_uri()}" style="width:{args.png}px;height:{height}px">'
        out = args.out or args.files[0].with_suffix('.png')
        shoot(chrome, html, args.png, height, out)
    else:
        out = args.out or args.files[0].with_name(args.files[0].stem + '-sheet.png')
        shoot(chrome, *page(args.files, ratios), out)
    print(out)


if __name__ == '__main__':
    main()
