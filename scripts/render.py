#!/usr/bin/env python3
"""Render local HTML cards and build a contact sheet. No remote uploads."""
import argparse
from pathlib import Path
from math import ceil
from html.parser import HTMLParser
from PIL import Image, ImageOps
from playwright.sync_api import sync_playwright


class LocalStyles(HTMLParser):
    """Inline local stylesheet links for self-contained HTML/SVG examples."""
    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.source = source
        self.parts = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'link' and a.get('rel') == 'stylesheet':
            href = a.get('href', '')
            if '://' in href or href.startswith('//'):
                raise ValueError('inline mode only supports local stylesheets')
            css = (self.source.parent / href).read_text(encoding='utf-8')
            if '</style' in css.lower():
                raise ValueError('unexpected style closing tag in CSS')
            self.parts.append('<style>' + css + '</style>')
        else:
            self.parts.append(self.get_starttag_text())

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag): self.parts.append(f'</{tag}>')
    def handle_data(self, data): self.parts.append(data)
    def handle_decl(self, decl): self.parts.append(f'<!{decl}>')
    def handle_comment(self, data): self.parts.append(f'<!--{data}-->')
    def handle_entityref(self, name): self.parts.append(f'&{name};')
    def handle_charref(self, name): self.parts.append(f'&#{name};')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', nargs='+', type=Path)
    parser.add_argument('--out', type=Path, default=Path('output'))
    parser.add_argument('--chromium', help='optional local Chromium executable')
    parser.add_argument('--inline', action='store_true', help='render self-contained HTML/SVG with local stylesheet links inlined; use embedded assets only')
    args = parser.parse_args()
    files = []
    for p in args.inputs:
        files.extend(sorted(p.glob('*.html')) if p.is_dir() else [p])
    if not files or any(not f.is_file() for f in files):
        parser.error('provide existing HTML files or a directory containing HTML')
    if len({f.stem for f in files}) != len(files):
        parser.error('input file stems must be unique')
    args.out.mkdir(parents=True, exist_ok=True)
    results = []
    with sync_playwright() as p:
        launch = {'executable_path': args.chromium} if args.chromium else {}
        browser = p.chromium.launch(**launch)
        page = browser.new_page(viewport={'width': 1080, 'height': 1440}, device_scale_factor=1)
        for src in files:
            if args.inline:
                parser_html = LocalStyles(src.resolve())
                parser_html.feed(src.read_text(encoding='utf-8'))
                parser_html.close()
                page.set_content(''.join(parser_html.parts), wait_until='load')
            else:
                page.goto(src.resolve().as_uri(), wait_until='load')
            page.evaluate('document.fonts.ready')
            card = page.locator('.card')
            if card.count() != 1:
                raise ValueError(f'{src}: expected exactly one .card')
            box = card.bounding_box()
            if round(box['width']) != 1080 or round(box['height']) != 1440:
                raise ValueError(f'{src}: expected 1080x1440; found {box}')
            overflow = card.evaluate('(el) => el.scrollHeight > el.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1')
            if overflow:
                raise ValueError(f'{src}: card overflows; revise layout before export')
            dest = args.out / (src.stem + '.png')
            card.screenshot(path=str(dest), animations='disabled')
            with Image.open(dest) as im:
                if im.size != (1080, 1440):
                    raise ValueError(f'{dest}: unexpected size {im.size}')
            results.append(dest)
            print(dest)
        browser.close()
    cols = min(3, len(results)); rows = ceil(len(results) / cols)
    w, h, gap = 360, 480, 14
    sheet = Image.new('RGB', (cols * w + (cols + 1) * gap, rows * h + (rows + 1) * gap), '#e6e3db')
    for i, f in enumerate(results):
        with Image.open(f) as im:
            sheet.paste(ImageOps.contain(im.convert('RGB'), (w, h)), (gap + (i % cols) * (w + gap), gap + (i // cols) * (h + gap)))
    sheet.save(args.out / 'preview.jpg', quality=95)
    print(args.out / 'preview.jpg')


if __name__ == '__main__':
    main()
