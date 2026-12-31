import hashlib
from pathlib import Path
from io import BytesIO
import unittest

from PIL import Image
from scripts.gallery import records, verify


class ArchiveTest(unittest.TestCase):
    def test_unique_images_and_members(self):
        members = []
        pixels = set()
        for row in records('typo'):
            indices = list(map(int, row['members'].split()))
            members.extend(indices)
            name = f'{indices[0]:02}.jpg'
            self.assertTrue(row['image'].endswith('/'+name))
            data = Path('docs/typo',name).read_bytes()
            verify(data, row)
            with Image.open(BytesIO(data)) as image:
                self.assertEqual(image.size, (int(row['width']), int(row['height'])))
                pixels.add(hashlib.sha256(image.convert('RGB').tobytes()).digest())
        self.assertEqual(len(pixels),52)
        self.assertEqual(sorted(members),list(range(1,55)))
