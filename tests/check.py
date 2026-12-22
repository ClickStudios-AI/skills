"""Offline regression checks. Python 3.10+."""
import json, re, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def read(p):
    return json.loads((ROOT/p).read_text(encoding='utf8'))

SPECIALISTS={'scriptwriter','hook-specialist','format-spy','scene-director','character-creator','video-editor','reviewer','translator'}
RECIPES={'first-video','business-video','product-talk','animated-story','viral-trend'}
TOOLS={'list_models','estimate_cost','get_balance','generate','generate_image','generate_video','generate_audio','generate_3d','get_generation','list_generations','list_elements','save_element'}

class TestSkills(unittest.TestCase):
    def test_manifests(self):
        for file in ['.claude-plugin/plugin.json','.codex-plugin/plugin.json']:
            self.assertEqual(read(file)['name'],read('.claude-plugin/marketplace.json')['plugins'][0]['name'])
        self.assertEqual(read('.mcp.json')['mcpServers']['click-studios']['url'],'https://clickstudios.ai/mcp')
    def test_skills(self):
        entries=list((ROOT/'skills').glob('*/SKILL.md'))
        self.assertEqual({p.parent.name for p in entries},SPECIALISTS|RECIPES)
        catalog=(ROOT/'docs/catalog.md').read_text(encoding='utf8')
        for p in entries:
            s=p.read_text(encoding='utf8')
            self.assertTrue(s.startswith('---\nname: '+p.parent.name+'\ndescription: "'))
            self.assertIn('"\n---\n',s)
            self.assertGreater(len(s),750)
            self.assertIn('/'+p.parent.name+'/SKILL.md',catalog)
    def test_only_real_tools(self):
        """A skill may only name tools the Click Studios connection really has."""
        for p in (ROOT/'skills').glob('*/SKILL.md'):
            for name in re.findall(r'`([a-z_0-9]+)`',p.read_text(encoding='utf8')):
                if '_' in name: self.assertIn(name,TOOLS|{'max_credits'},(p.parent.name,name))
    def test_spending_block(self):
        """Every skill that can generate shows the cost first; the planning ones say they spend nothing."""
        for p in (ROOT/'skills').glob('*/SKILL.md'):
            s=p.read_text(encoding='utf8')
            self.assertTrue(('estimate_cost' in s) != ('nada aqui gasta créditos' in s),p.parent.name)
    def test_links(self):
        for p in ROOT.rglob('*.md'):
            if '.git' in p.parts:continue
            for x in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf8')):
                if not x.startswith(('http','#')):
                    self.assertTrue((p.parent/x.split('#')[0]).exists(),(p,x))

if __name__=='__main__':
    unittest.main(verbosity=2)
