"""Offline regression checks. Python 3.10+."""
import json, re, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'skills/animation-studio/scripts'))
from resolve import resolve

def read(p):
    return json.loads((ROOT/p).read_text(encoding='utf8'))

class TestStudio(unittest.TestCase):
    def setUp(self):
        self.project=read('examples/workshop.json')
        self.catalog=read('examples/catalog.json')
    def run_plan(self,names=('iris','bench'),mode='image',model='gpt-image-2',duration=8):
        return resolve(self.project,names,mode,self.catalog,model,duration,'9:16')
    def test_manifests(self):
        for file in ['.claude-plugin/plugin.json','.codex-plugin/plugin.json']:
            self.assertEqual(read(file)['name'],read('.claude-plugin/marketplace.json')['plugins'][0]['name'])
        self.assertEqual(read('.mcp.json')['mcpServers']['click-studios']['url'],'https://clickstudios.ai/mcp')
    def test_skills(self):
        entries=list((ROOT/'skills').glob('*/SKILL.md'))
        self.assertEqual(len(entries),18)
        for p in entries:
            s=p.read_text(encoding='utf8')
            self.assertTrue(s.startswith('---\nname: '+p.parent.name+'\ndescription: "'))
            self.assertIn('"\n---\n',s)
            self.assertGreater(len(s),750)
            self.assertIn('/'+p.parent.name+'/SKILL.md',(ROOT/'docs/catalog.md').read_text(encoding='utf8'))
    def test_links(self):
        for p in ROOT.rglob('*.md'):
            if '.git' in p.parts:continue
            for x in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf8')):
                if not x.startswith(('http','#')):
                    self.assertTrue((p.parent/x.split('#')[0]).exists(),(p,x))
    def test_order(self):
        d=self.run_plan(['@bench','iris'])
        self.assertEqual(d['status'],'draft_only')
        self.assertEqual(d['options']['image_urls'],['https://example.invalid/bench.png','https://example.invalid/iris.png'])
    def test_first_frame(self):
        self.assertEqual(self.run_plan(['iris_workshop'],'frame','happywan')['options']['resolution'],'480p')
    def test_block_wrong_frame(self):
        with self.assertRaises(ValueError): self.run_plan(['iris'],'frame','happywan')
        self.project['cards'][2]['ratio']='16:9'
        with self.assertRaises(ValueError):self.run_plan(['iris_workshop'],'frame','happywan')
    def test_block_unknown_duplicate(self):
        for names in [['ghost'],['iris','@iris'],[]]:
            with self.assertRaises(ValueError):self.run_plan(names)
    def test_block_pending(self):
        self.project['cards'][0]['status']='pending'
        with self.assertRaises(ValueError): self.run_plan()
    def test_block_versions(self):
        self.project['cards'][1]['family']='iris'
        with self.assertRaises(ValueError):self.run_plan()
    def test_block_unavailable_multiref(self):
        with self.assertRaisesRegex(ValueError,'image_urls'):self.run_plan(['iris','bench'],'multi','alibaba-happy-wan-prime-ref2v')
    def test_block_duration(self):
        with self.assertRaises(ValueError):self.run_plan(['iris_workshop'],'frame','happywan',16)
    def test_block_local(self):
        self.project['cards'][0]['url']='file:///private'
        with self.assertRaises(ValueError):self.run_plan()

if __name__=='__main__':
    unittest.main(verbosity=2)
