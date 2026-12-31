import ast,os,tempfile,unittest
from pathlib import Path
from migrate import translate,convert,Unsupported
class MigrationTests(unittest.TestCase):
    def test_rejects_io_and_untyped(self):
        for s in ['def f(x:int)->int: return open("x")','def f(x): return x','def f(x:int)->int: return x**3','def f(x:int)->int: return x*9223372036854775807']:
            with self.assertRaises(Unsupported): translate(ast.parse(s).body[0])
    def test_real_compiler(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/"source";root.mkdir()
            (root/"maths.py").write_text("def blend(x: int, y: int) -> int:\n return (x + y) * 3\ndef unsupported(x): return x\n")
            report=convert(root,Path(d)/"ported",os.environ.get("BLOOD_MIGRATE_COMPILER","blood"))
            self.assertEqual(len(report["converted"]),1)
            self.assertEqual(len(report["skipped"]),1)
            self.assertEqual(report["converted"][0]["vectors"],25)
            self.assertTrue((Path(d)/"ported"/"migration-report.json").is_file())
