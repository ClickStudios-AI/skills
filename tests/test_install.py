"""Run via python -m unittest discover -s tests -p '*.py' from repository root."""
import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest
import zipfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from package import BASE, TAG, VERSION, build

def data(name):
    return json.loads((ROOT/name).read_text(encoding='utf8'))

class TestInstallation(unittest.TestCase):
    def test_identity_and_paths(self):
        root=data('plugin.json')
        self.assertEqual(root['$schema'],'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json')
        self.assertEqual(root['name'],'click-studios')
        for host in ('claude','codex','cursor'):
            item=data('.'+host+'-plugin/plugin.json')
            self.assertEqual(item['name'],root['name'])
            self.assertEqual(item['version'],VERSION)
            self.assertTrue((ROOT/item.get('skills','skills')).is_dir())
            self.assertEqual(data(item.get('mcpServers','.mcp.json')),data('.mcp.json'))
        for f in ['.claude-plugin/marketplace.json','.agents/plugins/marketplace.json']:
            market=data(f)
            self.assertEqual(market['name'],'super-studios')
            entry=market['plugins'][0]
            self.assertEqual(entry['name'],root['name'])
            src=entry['source']
            self.assertEqual((ROOT/(src if isinstance(src,str) else src['path'])).resolve(),ROOT)
            self.assertEqual(entry.get('version',VERSION),VERSION)
        for obj in [data('.claude-plugin/plugin.json')['icon'],data('.cursor-plugin/plugin.json')['logo']]:
            self.assertTrue((ROOT/obj).read_bytes().startswith(b'\x89PNG'))
        self.assertEqual(data('mcp.json')['mcpServers']['click-studios'],
                         {'type':'streamable-http','url':'https://clickstudios.ai/mcp'})

    def test_artifacts_and_checksums(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'first'
            build(out)
            other=Path(tmp)/'second'
            build(other)
            self.assertEqual((out/'SHA256SUMS.txt').read_bytes(),(other/'SHA256SUMS.txt').read_bytes())
            indexed=json.loads((out/'index.json').read_text(encoding='utf8'))['skills']
            self.assertEqual({s['name'] for s in indexed},{s.parent.name for s in (ROOT/'skills').glob('*/SKILL.md')})
            with zipfile.ZipFile(out/f'click-studios-{TAG}.zip') as zip_file:
                self.assertFalse(any('.pdf' in k or '.git/' in k or 'marketplace.json' in k for k in zip_file.namelist()))
                for s in indexed:
                    key=s['name']+'.tar.gz'
                    self.assertEqual(s['url'],BASE+key)
                    buf=(out/key).read_bytes()
                    self.assertEqual(s['digest'],'sha256:'+hashlib.sha256(buf).hexdigest())
                    with tarfile.open(fileobj=io.BytesIO(buf),mode='r:gz') as ar:
                        self.assertIn('SKILL.md',ar.getnames())
                        for member in ar:
                            self.assertTrue(member.isfile())
                            self.assertEqual(ar.extractfile(member).read(),
                                zip_file.read('click-studios/skills/'+s['name']+'/'+member.name))
            with self.assertRaises(ValueError):build(out)
            with self.assertRaises(ValueError):build(other,'v0.0.0-invalid')

    def test_archive_completeness(self):
        from package import EXTRA
        for entry in (ROOT/'skills').glob('*/SKILL.md'):
            folder=entry.parent
            expected={Path('SKILL.md'),*map(Path,EXTRA.get(folder.name,[]))}
            actual={p.relative_to(folder) for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts}
            self.assertEqual(expected,actual)

if __name__=='__main__':
    unittest.main()
