"""Offline regression checks. Python 3.10+."""
import json, re, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'skills/animation-studio/scripts'))
from resolve import resolve

def read(p):
    return json.loads((ROOT/p).read_text(encoding='utf8'))

SPECIALISTS={'producer','scriptwriter','hook-specialist','format-spy','scene-director','character-creator','set-designer','video-editor','reviewer','translator','virality-specialist'}
RECIPES={'first-video','business-video','product-talk','animated-story','viral-trend'}
COURSE={'animation-studio'}
TOOLS={'list_models','estimate_cost','get_balance','generate','generate_image','generate_video','generate_audio','generate_3d','get_generation','list_generations','list_elements','save_element','max_credits'}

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
        self.assertEqual({p.parent.name for p in entries},SPECIALISTS|RECIPES|COURSE)
        catalog=(ROOT/'docs/catalog.md').read_text(encoding='utf8')
        for p in entries:
            s=p.read_text(encoding='utf8')
            self.assertTrue(s.startswith('---\nname: '+p.parent.name+'\ndescription: "'))
            self.assertIn('"\n---\n',s)
            self.assertGreater(len(s),750)
            self.assertIn('/'+p.parent.name+'/SKILL.md',catalog)
    def test_only_real_tools(self):
        """A team skill may only name tools the Click Studios connection really has."""
        for name in SPECIALISTS|RECIPES:
            for tool in re.findall(r'`([a-z_0-9]+)`',(ROOT/'skills'/name/'SKILL.md').read_text(encoding='utf8')):
                if '_' in tool: self.assertIn(tool,TOOLS,(name,tool))
    def test_spending_block(self):
        """A team skill that can generate shows the cost first; the planning ones say they spend nothing."""
        for name in SPECIALISTS|RECIPES:
            s=(ROOT/'skills'/name/'SKILL.md').read_text(encoding='utf8')
            self.assertTrue(('estimate_cost' in s) != ('nada aqui gasta créditos' in s),name)
    def test_descriptions_have_boundaries(self):
        """Each description says when to use the skill and when not to, naming a real skill to use instead."""
        names={p.parent.name for p in (ROOT/'skills').glob('*/SKILL.md')}
        for name in names:
            d=json.loads((ROOT/'skills'/name/'SKILL.md').read_text(encoding='utf8').split('\n')[2].removeprefix('description: '))
            self.assertLessEqual(len(d),1024,name)
            self.assertRegex(d,r'\bUse (for|when)\b',name)
            self.assertIn('Not for ',d,name)
            groups=re.findall(r'\(use ([^)]+)\)',d.split('Not for ',1)[1])
            self.assertTrue(groups,name)
            for group in groups:
                named=[t for t in re.findall(r'[a-z]+(?:-[a-z]+)*',group) if '-' in t or t in names]
                self.assertTrue(named,(name,group))
                for other in named:
                    self.assertIn(other,names-{name},(name,other))
    def test_skill_files_are_short_and_reachable(self):
        """SKILL.md stays under 300 lines; every bundled file is linked from it; nothing leaves the folder."""
        for entry in (ROOT/'skills').glob('*/SKILL.md'):
            folder=entry.parent
            s=entry.read_text(encoding='utf8')
            self.assertLess(len(s.splitlines()),300,folder.name)
            if folder.name in COURSE: continue
            for p in folder.rglob('*'):
                if not p.is_file() or p==entry or '__pycache__' in p.parts: continue
                rel=p.relative_to(folder).as_posix()
                self.assertIn(rel,s,(folder.name,rel))
                if p.suffix=='.md':
                    text=p.read_text(encoding='utf8')
                    if len(text.splitlines())>100: self.assertIn('## Conteúdo',text,rel)
                    for x in re.findall(r'\]\(([^)]+)\)',text):
                        if not x.startswith(('http','#')):
                            self.assertTrue((p.parent/x).resolve().is_relative_to(folder),(rel,x))
            for x in re.findall(r'\]\(([^)]+)\)',s):
                self.assertFalse(x.startswith('..'),(folder.name,x))
    def test_evals_cover_every_skill(self):
        names={p.parent.name for p in (ROOT/'skills').glob('*/SKILL.md')}
        rows=read('evals/triggers.json')
        self.assertEqual({r['skill'] for r in rows}-{None},names)
        self.assertEqual(len({r['query'] for r in rows}),len(rows))
        for name in names:
            self.assertGreaterEqual(sum(r['skill']==name for r in rows),3,name)
        self.assertGreaterEqual(sum(r['skill'] is None for r in rows),5)
        headings=re.findall(r'^## ([a-z-]+)',(ROOT/'evals/scenarios.md').read_text(encoding='utf8'),re.M)
        self.assertEqual(set(headings),names)
    def test_release_notes_match_version(self):
        """Installed copies only update when the version changes, so every change ships under a new version."""
        version=read('plugin.json')['version']
        log=(ROOT/'CHANGELOG.md').read_text(encoding='utf8')
        self.assertIn('\n## '+version+'\n',log)
        self.assertNotIn('## Unreleased',log)
        self.assertEqual(log.index('\n## '),log.index('\n## '+version+'\n'))
        self.assertNotIn('version',read('.claude-plugin/marketplace.json')['plugins'][0])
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
