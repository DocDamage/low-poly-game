"""Offline, read-only narrative manifest validation. No Godot invocation."""
from pathlib import Path
import json, csv, re, sys, hashlib
root=Path(__file__).resolve().parents[2]
docs=root/'docs/narrative'
errors=[]
def require(condition,message):
    if not condition:errors.append(message)
def load(p):
    return json.loads(p.read_text(encoding='utf-8'))
def main():
    missions=load(docs/'missions/CAMPAIGN.json')['missions']
    dialogue=load(docs/'screenplay/DIALOGUE.json')['lines']
    expected={f'M{i:02d}' for i in range(1,41)}|{f'X{i:02d}' for i in range(1,17)}
    require(set(m['id'] for m in missions)==expected and len(missions)==56,'mission set')
    line_ids=[x['id'] for x in dialogue]
    require(len(line_ids)==len(set(line_ids)),'duplicate dialogue IDs')
    ids={x['id'] for x in dialogue}; objectives=set()
    for i,m in enumerate(missions):
        mid=m['id']
        require(m['previous']==(missions[i-1]['id'] if i else 'INTRO'),f'{mid} previous')
        require(m['next']==(missions[i+1]['id'] if i+1<len(missions) else 'EPILOGUE'),f'{mid} next')
        require(len(m['objectives'])==3 and m['recovery'] and m['reward'],f'{mid} objective/recovery/reward')
        for o in m['objectives']:
            require(o['id'] not in objectives and o['line_id'] in ids,f'{mid} objective ID/cue')
            objectives.add(o['id'])
            require(all(o.get(k) for k in ['kind','location','task','success','speaker','line']),f'{mid} incomplete objective')
        for f in ['missions','screenplay','storyboards']:
            p=docs/f/f'CHAPTER_{m["chapter"]:02d}.md'
            require(p.is_file() and f'## {mid} —' in p.read_text(),f'{mid} missing {f}')
    require(len(objectives)==168,'objective count')
    manifest=list(csv.DictReader((docs/'screenplay/VOICE_RECORDING_MANIFEST.csv').open(encoding='utf-8')))
    require({x['id'] for x in manifest}==ids and len(manifest)==len(ids),'voice manifest consistency')
    boards=(docs/'storyboards/BLOCKING_MANIFEST.tsv').read_text().splitlines()[1:]
    require({x.split('|')[0] for x in boards}==expected and len(boards)==56,'boarding manifest')
    for c in range(1,9):
        image=docs/'storyboards'/f'chapter_{c:02d}.jpg'
        require(image.is_file() and image.read_bytes()[:2]==b'\xff\xd8',f'chapter {c} visual')
    # Check tracked inventory against local files where a full project exists.
    checked=missing=changed=0
    with (docs/'assets/TRACKED_SOURCE_INVENTORY.tsv').open(encoding='utf-8') as f:
        for row in csv.DictReader(f,delimiter='\t'):
            p=root/row['path']
            if not p.is_file():missing+=1;continue
            b=p.read_bytes(); checked+=1
            sha=hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()
            if sha!=row['git_blob_sha']:changed+=1
    print(f'{len(missions)} mission families, {len(objectives)} objective records, {len(ids)} dialogue records, {len(boards)} board rows')
    print(f'Baseline source check: {checked} local tracked files, {missing} not present in this checkout, {changed} changed since audit. Local pack resolution and Godot playtests are separate.')
    if errors:
        print('\n'.join(errors),file=sys.stderr);return 1
    print('Narrative manifest validation passed.');return 0
if __name__=='__main__':raise SystemExit(main())
