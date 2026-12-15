import tempfile,zipfile,warnings,json,io
from check_package import *
from contextlib import redirect_stdout
import unittest
class PackageCheck(unittest.TestCase):
    def fixture(self, metadata=(),files=()):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'fixture.zip'
            with zipfile.ZipFile(p,'w') as z,warnings.catch_warnings():
                warnings.simplefilter('ignore',UserWarning)
                for m in metadata:z.writestr(METADATA,m)
                for f in files:z.writestr(f,b'local test data only')
            return check(p)
    def test_unknown(self):
        self.assertEqual(self.fixture()['declared_target'],'unknown')
    def test_multiple(self):
        r=self.fixture(['pre-device=another|solvang\npre-build-incremental=previous'],['payload.bin'])
        self.assertEqual(r['declared_target'],'solvang listed')
        self.assertTrue(r['has_source_build_constraints'] and r['standard_payload_at_root'])
        self.assertFalse(r['verified_official_origin'])
    def test_wrong(self):
        self.assertEqual(self.fixture(['pre-device=solvang-test'])['declared_target'],'solvang not listed')
    def test_duplicate(self):
        self.assertEqual(self.fixture(['pre-device=other\npre-device=solvang'])['declared_target'],'unknown')
        self.assertEqual(self.fixture(['pre-device=solvang','pre-device=solvang'])['declared_target'],'unknown')
    def test_names_only(self):
        r=self.fixture(files=['firmware/'+f for f in WANT]+['test/adsp.b07','adsp.mbn'])
        self.assertEqual(r['names']['missing_primary_names'],[])
        self.assertEqual(r['names']['segment_names'],['adsp.b07'])
        self.assertEqual(r['declared_target'],'unknown')
        self.assertFalse(r['verified_official_origin'])
    def test_limits(self):
        self.assertTrue(self.fixture([b'x'*131073])['warnings'])
    def test_unrelated(self):
        self.assertFalse(self.fixture(files=['dcp.mbn.txt','adsp.mbn','lpai_wm.mdt','lpai_am.mdt'])['names']['primary_names'])
if __name__=='__main__':unittest.main()
