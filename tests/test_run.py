import contextlib
import datetime as dt
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import run

class Pipeline(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)/'run'
        with contextlib.redirect_stdout(io.StringIO()):
            run.init(self.root,'claude')
        self.access={c:run.now().isoformat() for c in run.CONFIG['channels']}

    def test_gate(self):
        self.assertFalse(run.gate(self.root))
        path=self.root/'access.json'
        run.save(path,self.access)
        self.assertTrue(run.gate(self.root))
        self.access['X']=(run.now()-dt.timedelta(hours=1)).isoformat()
        run.save(path,self.access)
        self.assertFalse(run.gate(self.root))
        self.access.pop('X')
        run.save(path,self.access)
        self.assertFalse(run.gate(self.root))

    def test_missing(self):
        self.assertIn('log manager',run.check(self.root))

    def test_trace(self):
        docs={'trace':'Social blocked\n|a|b|c|d|e|f|g|\n|-|-|-|-|-|-|-|\n|E1|O1|R1|S1|Pilot|Q1|Stop|','01':'E1 O1','02':'R1','03':'S1','04A':'## Pilot','04B':'Q1','audit':'PASS'}
        for role,name in run.FILES.items():
            blocked=role=='social'
            run.log(self.root,role,'blocked' if blocked else 'done','test','fixture','serial','unknown','unknown',None)
            if not blocked:
                (self.root/('client' if name=='04A' else 'internal')/(name+'.md')).write_text(docs.get(name,'fixture'))
        self.assertEqual(run.check(self.root),[])
        (self.root/'internal/02.md').write_text('R10')
        self.assertIn('02 R1',run.check(self.root))
        (self.root/'client/04A.md').write_text('## Pilot\nLark')
        self.assertIn('client disclosure review',run.check(self.root))
        (self.root/'internal/social.md').write_text('unsupported')
        run.log(self.root,'social','review','test','fixture','serial','unknown','unknown',None)
        self.assertIn('unverified social',run.check(self.root))

if __name__=='__main__':
    unittest.main()
