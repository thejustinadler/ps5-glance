"""Public, synthetic tests for the offline artwork builder."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]

class LocalBuilderTest(unittest.TestCase):
    def test_build_preserves_approved_pixels_aliases_and_requires_complete_sources(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            cat=root/'catalog.json'
            cat.write_text(json.dumps({'games':[
                {'title':'Test One','file':'test-one.png','aliases':['One Deluxe']},
                {'title':'Test Two','file':'test-two.png'},
                {'title':'Test Three','file':'test-three.png'},
            ]}))
            data=root/'input'
            for name in ('test-one','test-two'):
                (data/name).mkdir(parents=True)
            approved=Image.new('RGB',(192,32),(100,30,70))
            approved.save(data/'test-one'/'approved.png')
            Image.new('RGB',(360,140),(30,115,125)).save(data/'test-two'/'art.jpg')
            logo=Image.new('RGBA',(90,50))
            ImageDraw.Draw(logo).rectangle((15,15,68,43),fill='white')
            logo.save(data/'test-two'/'logo.png')
            out=root/'output'
            cmd=[sys.executable,str(ROOT/'build-local-artwork.py'),'--catalog',str(cat),'--inputs',str(data),'--output',str(out)]
            subprocess.run(cmd,check=True,capture_output=True)
            with Image.open(out/'test-one.png') as actual:
                self.assertEqual(actual.tobytes(),approved.tobytes())
            with Image.open(out/'test-two.png') as pair:
                self.assertEqual(pair.size,(192,32))
            self.assertEqual(json.loads((out/'manifest.json').read_text())['games'][0]['aliases'],['One Deluxe'])
            self.assertEqual(json.loads((out/'missing-titles.json').read_text()),['Test Three'])
            cmd[-1]=str(root/'strict')
            self.assertNotEqual(subprocess.run(cmd+['--require-all'],capture_output=True).returncode,0)
            self.assertFalse((root/'strict').exists())

if __name__ == '__main__':
    unittest.main()
