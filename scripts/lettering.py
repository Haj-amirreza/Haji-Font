"""Render Shab at display and thumbnail widths. Requires Inkscape and Pillow."""
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image

source = Path('lettering/shab.svg')
with TemporaryDirectory() as tmp:
    for width in (1080, 360, 108):
        png = Path(tmp) / f'{width}.png'
        subprocess.run(['inkscape', str(source), f'--export-width={width}',
                        f'--export-filename={png}'], check=True)
        with Image.open(png) as image:
            assert image.size == (width, width * 5 // 6)
            # Count disconnected bright shapes in a monochrome threshold proof.
            pixels = image.convert('L').point(lambda v: 255 if v >= 112 else 0)
            remaining = {(x, y) for y in range(image.height) for x in range(width)
                         if pixels.getpixel((x, y))}
            areas = []
            while remaining:
                stack = [remaining.pop()]
                area = 0
                while stack:
                    x, y = stack.pop()
                    area += 1
                    for p in ((x+1,y), (x-1,y), (x,y+1), (x,y-1)):
                        if p in remaining:
                            remaining.remove(p)
                            stack.append(p)
                areas.append(area)
            print(width, sorted(areas))
            if len(areas) != 5 or min(areas) < 8:
                raise ValueError('Expected one connected body and four distinct dots')
            if width == 1080:
                image.save('docs/shab.png')
