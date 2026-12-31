from pathlib import Path
import tempfile
import unittest
from scan import analyze,scan

class ScannerTests(unittest.TestCase):
    def test_pure(self):
        self.assertEqual(analyze('def add(a,b):\n return a+b\n', 'Python')['wave'],1)
    def test_effects(self):
        self.assertEqual(analyze('import requests\ndef get(): return requests.get("x")','Python')['wave'],2)
        self.assertEqual(analyze('async def main():\n await go()','Python')['wave'],3)
    def test_docstring_not_dependency(self):
        self.assertEqual(analyze('"""requests and ctypes"""\ndef f(): return "unsafe"','Python')['wave'],1)
    def test_syntax_error(self):
        self.assertIn('parse-error',analyze('def f(', 'Python')['signals'])
    def test_walk(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/'node_modules').mkdir()
            (p/'node_modules'/'skip.js').write_text('function f(){}')
            (p/'add.py').write_text('def add(a,b): return a+b')
            (p/'net.go').write_text('package a\nfunc get(){ http.Get("x") }')
            (p/'linked.py').symlink_to(p/'add.py')
            r=scan(p)
            self.assertEqual([x['path'] for x in r['files']],['add.py','net.go'])
            self.assertEqual(r['skipped'],1)
if __name__=='__main__':
    unittest.main()
