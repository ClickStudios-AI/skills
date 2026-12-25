"""Offline regression checks. Python 3.10+."""
import json, re, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def read(p):
    return json.loads((ROOT/p).read_text(encoding='utf8'))

SPECIALISTS={'producer','scriptwriter','hook-specialist','format-spy','scene-director','character-creator','set-designer','video-editor','reviewer','translator'}
RECIPES={'first-video','business-video','product-talk','animated-story','business-series','viral-trend','carousel','ad-image'}
GUIDES={'start-here','budget-keeper'}
ALL=SPECIALISTS|RECIPES|GUIDES
STEP_CHECKED={'character-creator'}
TOOLS={'list_models','estimate_cost','get_balance','generate','generate_image','generate_video','generate_audio','generate_3d','get_generation','list_generations','list_elements','save_element','max_credits'}
# The numbered steps that end with a check, per skill. A step that only hands the work on has none.
STEP_CHECKS={
    'producer':('## How to run it',(1, 2, 3, 4, 6)),
    'scriptwriter':('## How to run it',(1, 2, 3, 4, 5, 6, 7)),
    'hook-specialist':('## How to run it',(1, 2, 3, 4, 5, 7)),
    'format-spy':('## How to run it',(1, 2, 3, 4, 5, 6, 7)),
    'scene-director':('## How to run it',(1, 2, 3, 4, 5, 6, 7, 9)),
    'set-designer':('## How to run it',(1, 2, 3, 4, 5, 6, 8)),
    'translator':('## How to run it',(1, 2, 3, 4, 5, 6, 7)),
    'video-editor':('## How to run it',(1, 2, 3, 4, 5, 6, 7, 8, 9)),
    'reviewer':('## How to run it',(1, 2, 3, 4, 5, 6, 7)),
    'first-video':('## How to run it',(1, 2, 3, 4, 5)),
    'business-video':('## How to run it',(1, 2, 3, 4, 5, 6)),
    'product-talk':('## How to run it',(1, 2, 3, 4, 5)),
    'animated-story':('## The five stages',(1, 2, 3, 4, 5)),
    'business-series':('## How to run it',(1, 2, 3, 4, 5, 6, 7, 8, 9)),
    'viral-trend':('## How to run it',(1, 2, 3, 4, 5, 6)),
    'start-here':('## The first answer',(5,)),
    'budget-keeper':('## How to run it',(1, 2, 3, 4, 5, 6, 7, 8)),
    'carousel':('## How to run it',(1, 2, 3, 4, 5, 6, 7, 8, 9)),
    'ad-image':('## How to run it',(1, 2, 3, 4, 5, 6, 7)),
}
# Character creator has its own format and its own test, test_every_step_has_a_check.
CHECKED_ELSEWHERE={'character-creator'}

class TestStudio(unittest.TestCase):
    def test_manifests(self):
        for file in ['.claude-plugin/plugin.json','.codex-plugin/plugin.json']:
            self.assertEqual(read(file)['name'],read('.claude-plugin/marketplace.json')['plugins'][0]['name'])
        self.assertEqual(read('.mcp.json')['mcpServers']['click-studios']['url'],'https://clickstudios.ai/mcp')
    def test_skills(self):
        entries=list((ROOT/'skills').glob('*/SKILL.md'))
        self.assertEqual({p.parent.name for p in entries},ALL)
        catalog=(ROOT/'docs/catalog.md').read_text(encoding='utf8')
        for p in entries:
            s=p.read_text(encoding='utf8')
            self.assertTrue(s.startswith('---\nname: '+p.parent.name+'\ndescription: "'))
            self.assertIn('"\n---\n',s)
            self.assertGreater(len(s),750)
            self.assertIn('/'+p.parent.name+'/SKILL.md',catalog)
    def test_only_real_tools(self):
        """A skill may only name tools the Click Studios connection really has."""
        for name in ALL:
            for tool in re.findall(r'`([a-z_0-9]+)`',(ROOT/'skills'/name/'SKILL.md').read_text(encoding='utf8')):
                if '_' in tool: self.assertIn(tool,TOOLS,(name,tool))
    def test_spending_block(self):
        """A skill that can generate shows the cost first; the ones that cannot say they spend nothing."""
        for name in ALL:
            s=(ROOT/'skills'/name/'SKILL.md').read_text(encoding='utf8')
            self.assertTrue(('estimate_cost' in s) != ('nothing here spends credits' in s),name)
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
            for p in folder.rglob('*'):
                if not p.is_file() or p==entry or '__pycache__' in p.parts: continue
                rel=p.relative_to(folder).as_posix()
                self.assertIn(rel,s,(folder.name,rel))
                if p.suffix=='.md':
                    text=p.read_text(encoding='utf8')
                    if len(text.splitlines())>100: self.assertIn('## Contents',text,rel)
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
    def test_manual_covers_the_whole_pack(self):
        """The guide's manual has an entry for every skill, agrees with each one about credits and states the current version."""
        manual=(ROOT/'skills/start-here/references/manual.md').read_text(encoding='utf8')
        rows=re.findall(r'^\| \[([a-z-]+)\]\([^)]+\) \| ([^|]+?) \|',(ROOT/'docs/catalog.md').read_text(encoding='utf8'),re.M)
        self.assertEqual({folder for folder,_ in rows},ALL)
        for folder,name in rows:
            if folder in GUIDES: continue
            entry=re.search(r'^### '+re.escape(name)+r'\n(.*?)(?=^##)',manual,re.M|re.S)
            self.assertTrue(entry,'No entry for '+name+' in the manual')
            for part in ('Does','Bring','You get','Credits','Say'):
                self.assertIn('- **'+part+':** ',entry.group(1),(name,part))
            said=re.search(r'^- \*\*Credits:\*\* (\w+)',entry.group(1),re.M).group(1)
            free='nothing here spends credits' in (ROOT/'skills'/folder/'SKILL.md').read_text(encoding='utf8')
            self.assertEqual(said,'None' if free else 'Yes',name)
            self.assertIn('| '+name+' |',manual,name+' is missing from "Which one for what"')
        self.assertIn('\nVersion '+read('plugin.json')['version']+'.\n',manual,
            'Update "This version" in skills/start-here/references/manual.md')
    def test_every_step_has_its_check(self):
        """A rule written in a step only counts when the step ends with a check that the assistant runs before moving on."""
        gate='A **Check** is a gate. Answer each of its questions to yourself, yes or no, before the next step. One "no" means fix it first: the person only sees work that passed.'
        last=' It does not replace the Reviewer, who still reviews the finished video last.'
        for name,(heading,steps) in STEP_CHECKS.items():
            s=(ROOT/'skills'/name/'SKILL.md').read_text(encoding='utf8')
            self.assertEqual(s.count(gate),1,name)
            self.assertEqual(last in s,name not in {'reviewer','start-here','carousel','ad-image','budget-keeper'},name)
            section=s.split('\n'+heading+'\n',1)[1].split('\n## ',1)[0]
            self.assertLess(section.index(gate),section.index('\n1. '),name)
            blocks=dict((int(n),b) for n,b in re.findall(r'^(\d+)\. (.*?)(?=^\d+\. |\n\n|\Z)',section,re.M|re.S))
            self.assertEqual({n for n,b in blocks.items() if '**Check:**' in b},set(steps),name)
            for n,b in blocks.items():
                checks=re.findall(r'^   - \*\*Check:\*\* (.+)$',b,re.M)
                self.assertEqual(len(checks),b.count('**Check:**'),(name,n))
                if not checks: continue
                self.assertEqual(len(checks),1,(name,n))
                self.assertTrue(b.rstrip().endswith(checks[0]),(name,n,'the check closes the step'))
                self.assertTrue(checks[0].endswith('?'),(name,n))
                self.assertLessEqual(checks[0].count('?'),7,(name,n))
                self.assertLessEqual(len(checks[0]),460,(name,n,'a check is short'))
        self.assertEqual(set(STEP_CHECKS),ALL-CHECKED_ELSEWHERE)
    def test_spending_has_its_check(self):
        """Nothing is generated before the model, the cost, the yes and the ceiling are confirmed."""
        for name in ALL:
            s=(ROOT/'skills'/name/'SKILL.md').read_text(encoding='utf8')
            if 'estimate_cost' not in s: continue
            block=s.split('\n## Before spending credits\n',1)[1]
            step=block[block.index('\n2. '):block.index('\n3. ')]
            for word in ('**Check:**','yes','`max_credits`'):
                self.assertIn(word,step,(name,word))
    def test_spend_little_first(self):
        """Every skill that generates carries the same four spending rules as the Budget keeper, and the Producer asks for the sample before anything else."""
        def rules(name):
            s=(ROOT/'skills'/name/'SKILL.md').read_text(encoding='utf8')
            block=s.split('\n## Before spending credits\n',1)[1]
            return block[:block.index('\n1. Call `list_models`')]
        keeper=rules('budget-keeper')
        for part in ('**Spend little first.**','**A sample before the series.**','**The cheapest model that does the job.**',
                     '**Drafts cheap, the final once.**','**A ceiling for the whole job.**','is not a yes to the look'):
            self.assertIn(part,keeper,part)
        for name in ALL:
            s=(ROOT/'skills'/name/'SKILL.md').read_text(encoding='utf8')
            if 'estimate_cost' not in s: continue
            self.assertEqual(rules(name),keeper,name)
            self.assertIn('the total of the job so far',s,name)
        producer=(ROOT/'skills/producer/SKILL.md').read_text(encoding='utf8')
        self.assertIn('look sample',producer)
        self.assertIn('A yes to the budget is not a yes to the look',producer)
        self.assertIn('The look is approved on one sample',(ROOT/'skills/producer/references/gates.md').read_text(encoding='utf8'))
    def test_every_skill_says_who_is_working(self):
        """Every skill tells the person, in one line, that it is the one working; the Producer says who is left out."""
        line=None
        for name in ALL:
            s=(ROOT/'skills'/name/'SKILL.md').read_text(encoding='utf8')
            found=[x for x in s.splitlines() if x.startswith('**Say who is working.**')]
            self.assertEqual(len(found),1,name)
            line=line or found[0]
            self.assertEqual(found[0],line,name)
        self.assertIn('never name one you did not open',line)
        self.assertIn('who will not',(ROOT/'skills/producer/SKILL.md').read_text(encoding='utf8'))
    def test_keep_it_moving(self):
        """The five rules against a still video are the same text wherever a video is planned, shot, joined or reviewed,
        the change of picture is made without a new generation, and the Reviewer sends a still video back."""
        def rules(name):
            s=(ROOT/'skills'/name/'SKILL.md').read_text(encoding='utf8')
            block=s.split('\n## Keep it moving\n',1)[1]
            return block[:block.index('This rule never adds a generation to the plan.')]
        director=rules('scene-director')
        for part in ('**A new line, a new picture.**','**Show what is being talked about.**','**The place changes with the story.**',
                     '**Something moves in every take.**','**More takes, not more generations.**','longer than 6 seconds'):
            self.assertIn(part,director,part)
        for name in ('scriptwriter','video-editor','reviewer','animated-story','business-series'):
            self.assertEqual(rules(name),director,name)
        editor=(ROOT/'skills/video-editor/SKILL.md').read_text(encoding='utf8')
        for part in ('`"zoom": 1.3`','`"cover": "screen.png"`','without a new generation'):
            self.assertIn(part,editor,part)
        self.assertIn('A screen is never generated',(ROOT/'skills/scene-director/SKILL.md').read_text(encoding='utf8'))
        reviewer=(ROOT/'skills/reviewer/SKILL.md').read_text(encoding='utf8')
        for part in ('A still video is sent back','`takes.jpg`','`--long-take 12`','spend nothing'):
            self.assertIn(part,reviewer,part)
        self.assertIn('no change of picture added a generation',(ROOT/'skills/producer/references/gates.md').read_text(encoding='utf8'))
    def test_a_series_spends_in_order(self):
        """One story is the template; pictures come before movement, and the voice only after the silent version is approved."""
        s=(ROOT/'skills/business-series/SKILL.md').read_text(encoding='utf8')
        steps=s.split('\n## How to run it\n',1)[1].split('\n## ',1)[0]
        order=[steps.index(x) for x in ('as a template, only in words','what it costs, stage by stage','The silent storyboard.',
                                        'Movement, only where it is worth it.','The voice, only now.','The next stories.')]
        self.assertEqual(order,sorted(order))
        self.assertIn('Was the silent version approved first?',steps)
        self.assertIn('reused, not generated',steps)
        sheet=(ROOT/'skills/business-series/assets/series-sheet.md').read_text(encoding='utf8')
        for part in ('Stays or changes','First story','Each next story','Really spent'):
            self.assertIn(part,sheet,part)
        for name in ('reviewer','business-series'):
            self.assertIn('\n## The cut test\n',(ROOT/'skills'/name/'SKILL.md').read_text(encoding='utf8'),name)
        self.assertIn('`"ending": "ending-9x16.mp4"`',(ROOT/'skills/video-editor/SKILL.md').read_text(encoding='utf8'))
        self.assertIn('## A whole series',(ROOT/'skills/translator/SKILL.md').read_text(encoding='utf8'))
    def test_the_reviewer_stays_last(self):
        """Step checks catch a skipped rule early; the finished video is still reviewed at the end."""
        producer=(ROOT/'skills/producer/SKILL.md').read_text(encoding='utf8')
        board=re.findall(r'^   - (\d) (\w+)',producer,re.M)
        self.assertEqual(board[-1],('7','Review'))
        self.assertIn('The review is the last step',(ROOT/'skills/video-editor/SKILL.md').read_text(encoding='utf8'))
        self.assertIn('the last step of every production',(ROOT/'skills/reviewer/SKILL.md').read_text(encoding='utf8'))
    def test_every_step_has_a_check(self):
        """In a skill with step checks, every numbered step of "How to run it" ends with a **Check:** the assistant runs before moving on."""
        for name in STEP_CHECKED:
            s=(ROOT/'skills'/name/'SKILL.md').read_text(encoding='utf8')
            section=s.split('## How to run it\n',1)[1].split('\n## ',1)[0]
            steps=re.split(r'^\d+\. ',section,flags=re.M)[1:]
            self.assertGreaterEqual(len(steps),3,name)
            for i,step in enumerate(steps,1):
                self.assertIn('**Check:** ',step,(name,'step '+str(i)))
    def test_character_creator_fights_the_ai_face(self):
        """The first round asks for one exaggeration and one attitude, tests for the AI face before showing, and never asks for a neutral main image."""
        s=(ROOT/'skills/character-creator/SKILL.md').read_text(encoding='utf8')
        steps=s.split('## How to run it\n',1)[1].split('\n## ',1)[0]
        for part in ('one exaggeration','one attitude','AI face test','before showing','two or three different options'):
            self.assertIn(part,steps,part)
        self.assertNotIn('Neutral expression',s)
    def test_links(self):
        for p in ROOT.rglob('*.md'):
            if '.git' in p.parts:continue
            for x in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf8')):
                if not x.startswith(('http','#')):
                    self.assertTrue((p.parent/x.split('#')[0]).exists(),(p,x))
    def test_skill_texts_are_plain_english(self):
        """Skill texts are written in English for customers anywhere; the assistant answers in the customer's language."""
        for p in (ROOT/'skills').rglob('*.md'):
            odd=sorted(set(re.findall(r'[^\x00-\x7F]',p.read_text(encoding='utf8')))-set('\u00b7\u2014'))
            self.assertFalse(odd,(p.relative_to(ROOT).as_posix(),odd))

if __name__=='__main__':
    unittest.main(verbosity=2)
