"""Create and verify the public downloads from a clean checkout. Python 3.10+."""
import argparse
import gzip
import hashlib
import io
import json
import re
import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = 'ClickStudios-AI/skills'
VERSION = json.loads((ROOT / 'plugin.json').read_text(encoding='utf8'))['version']
TAG = 'v' + VERSION
BASE = 'https://github.com/' + REPO + '/releases/download/' + TAG + '/'
SCHEMA = 'https://schemas.agentskills.io/discovery/0.2.0/schema.json'
# Only reviewed public files enter an archive. Ignore local projects and caches.
EXTRA = {
    'ad-image': ['scripts/make_slide.py'],
    'carousel': ['scripts/make_slide.py', 'references/fit-and-review.md'],
    'format-spy': ['references/formats.md', 'references/format-requirements.md', 'references/guide-01-08.md', 'references/guide-09-16.md', 'references/guide-17-24.md', 'references/guide-25-32.md', 'references/guide-33-40.md', 'references/guide-41-48.md', 'references/menu.md', 'references/production.md', 'references/take-by-take.md', 'scripts/compare_pace.py', 'scripts/study_takes.py'],
    'business-series': ['assets/series-sheet.md'],
    'budget-keeper': ['references/saving-rules.md'],
    'producer': ['references/gates.md'],
    'start-here': ['references/manual.md'],
    'scriptwriter': ['references/ad-script.md'],
    'scene-director': ['references/generation-rules.md'],
    'video-editor': ['scripts/assemble.py', 'references/layout-and-seams.md'],
    'reviewer': [
        'references/retention.md', 'references/networks.md', 'references/calls-and-captions.md',
        'references/reading-the-numbers.md', 'assets/score-sheet.md', 'assets/post-package.md',
        'assets/test-plan.md', 'scripts/check_video.py', 'references/send-back.md', 'assets/work-order.md'],
}
COMPONENTS = ['plugin.json', 'mcp.json', 'assets/icon.png', '.mcp.json',
              '.codex-plugin/plugin.json', '.cursor-plugin/plugin.json',
              '.claude-plugin/plugin.json']

def require(value, reason):
    if not value:
        raise ValueError(reason)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def read(path):
    p = ROOT / path
    require(not p.is_symlink() and p.resolve().is_relative_to(ROOT), 'Unsafe file path')
    return p.read_bytes()

def tar(files):
    stream = io.BytesIO()
    with gzip.GzipFile(fileobj=stream, mode='wb', mtime=0) as compressed:
        with tarfile.open(fileobj=compressed, mode='w', format=tarfile.USTAR_FORMAT) as target:
            for name, data in sorted(files.items()):
                item = tarfile.TarInfo(name)
                item.size = len(data)
                item.mode = 0o644
                target.addfile(item, io.BytesIO(data))
    return stream.getvalue()

def zipped(files):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w') as z:
        for name, data in sorted(files.items()):
            member = zipfile.ZipInfo('click-studios/' + name)
            member.create_system = 3
            member.external_attr = 0o100644 << 16
            z.writestr(member, data, compress_type=zipfile.ZIP_DEFLATED)
    return stream.getvalue()

def build(folder, tag=TAG):
    require(tag == TAG and re.fullmatch(r'v\d+\.\d+\.\d+', tag), 'Tag and version must match')
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    require(not list(folder.iterdir()), 'Choose an empty output folder')
    package = {p:read(p) for p in COMPONENTS}
    index = []
    for entry in sorted((ROOT/'skills').glob('*/SKILL.md')):
        name = entry.parent.name
        require(re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name) and len(name)<=64, 'Invalid skill name')
        prefix = 'skills/' + name + '/'
        files = {p:read(prefix + p) for p in ['SKILL.md', *EXTRA.get(name, [])]}
        lines = files['SKILL.md'].decode('utf8').splitlines()
        require(lines[:2]==['---', 'name: '+name] and lines[2].startswith('description: ') and lines[3]=='---', name)
        desc = json.loads(lines[2].removeprefix('description: '))
        require(isinstance(desc,str) and 0<len(desc.strip())<=1024, name)
        package.update({prefix+p:data for p,data in files.items()})
        archive = tar(files)
        key = name+'.tar.gz'
        with tarfile.open(fileobj=io.BytesIO(archive), mode='r:gz') as t:
            require(t.getnames()==sorted(files), 'Archive contents changed')
            for f,data in files.items():
                require(t.extractfile(f).read()==data, 'Archive mismatch')
        (folder/key).write_bytes(archive)
        index.append(dict(name=name, type='archive', description=desc, url=BASE+key,
                          digest='sha256:'+digest(archive)))
    require(len(index)==20, 'Unexpected number of skills')
    (folder/'index.json').write_text(json.dumps({'$schema':SCHEMA,'skills':index},
        indent=2,ensure_ascii=False)+'\n', encoding='utf8',newline='\n')
    bundle = folder/('click-studios-'+tag+'.zip')
    bundle.write_bytes(zipped(package))
    with zipfile.ZipFile(bundle) as z:
        require(z.testzip() is None and len(z.namelist())==len(package), 'ZIP contents changed')
        for k,data in package.items():
            require(z.read('click-studios/'+k)==data, 'ZIP mismatch')
    checks = ''.join(digest(p.read_bytes())+'  '+p.name+'\n' for p in sorted(folder.iterdir()))
    (folder/'SHA256SUMS.txt').write_text(checks,encoding='utf8',newline='\n')
    return index

if __name__ == '__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('output', type=Path)
    cli.add_argument('--tag', default=TAG)
    args=cli.parse_args()
    print('Verified',len(build(args.output,args.tag)),'skill archives and plugin ZIP for',args.tag)
