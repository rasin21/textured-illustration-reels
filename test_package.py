"""Package integrity and meaningful configuration checks (no network or user installs)."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'textured-illustration-reels'/'scripts'))
from build import validate
spec=importlib.util.spec_from_file_location('skill_installer',ROOT/'install.py')
installer=importlib.util.module_from_spec(spec);spec.loader.exec_module(installer)

class PackageChecks(unittest.TestCase):
    def setUp(self):self.cfg=json.loads((ROOT/'example'/'config.json').read_text(encoding='utf-8'))
    def test_default_config(self):validate(self.cfg)
    def test_non_looping_steam_rejected(self):
        self.cfg['steam']['period']=6
        with self.assertRaises(ValueError):validate(self.cfg)
    def test_lamp_active_at_end_rejected(self):
        self.cfg['lamp']['off']=19.5
        with self.assertRaises(ValueError):validate(self.cfg)
    def test_clipped_anchor_rejected(self):
        self.cfg['steam']['origin']=[1300,1000]
        with self.assertRaises(ValueError):validate(self.cfg)
    def test_heart_remaining_at_boundary_rejected(self):
        self.cfg['hearts']['events']=[[18,5]]
        with self.assertRaises(ValueError):validate(self.cfg)
    def test_upstream_archive_integrity(self):
        with tempfile.TemporaryDirectory() as t:
            source=installer.extract_official(ROOT/'colorfigures.tar.gz',Path(t))
            self.assertIn('MIT License',(source/'LICENSE').read_text(encoding='utf-8'))
            self.assertIn('function mountFigure',(source/'assets'/'core.js').read_text(encoding='utf-8'))
    def test_modified_archive_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            bad=Path(t)/'bad.tar.gz';bad.write_bytes(b'not the reviewed upstream archive')
            with self.assertRaises(ValueError):installer.extract_official(bad,Path(t)/'out')

if __name__=='__main__':unittest.main()
