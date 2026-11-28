"""Prepare prompts for actual matching open-shell edits, without rendering."""
from review_batch_utils import ROOT, read, write

template = (ROOT/'prompts/continuation-20261127/pack-01-open-shell-v1.txt').read_text(encoding='utf-8-sig')
base_refs = read('records/continuation-20261127/pack-01-open-shell-reference-inputs.json')
motifs = {'pack-02':'bamboo leaves and straight sword relief, jade bead and red tassel',
          'pack-03':'folded talisman relief and hanging bronze bell, red cord',
          'pack-04':'round alchemy cauldron relief and gourd ornament, red cord'}
for pack_id, motif in motifs.items():
    prompt = template.replace('pack-01', pack_id).replace('gold cloud seal/corners and red cord/tassel',
        motif + ', gold corners').replace('the SAME gold cloud seal/tassel', 'the SAME existing faction ornament/tassel')
    prompt += '\nIdentity invariant: retain the exact faction emblem and its position from input1: ' + motif + '.\n'
    target = ROOT/f'prompts/continuation-20261127/{pack_id}-open-shell-v1.txt'
    assert not target.exists()
    target.write_text(prompt, encoding='utf-8', newline='\n')
    refs = [dict(entry) for entry in base_refs]
    refs[0]['path'] = f'art/props/{pack_id}-sealed-v1.png'
    write(f'records/continuation-20261127/{pack_id}-open-shell-reference-inputs.json', refs)
print({'promptsPrepared':3, 'imagesGenerated':0})
