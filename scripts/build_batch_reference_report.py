"""List the actual input image paths and purposes for every generated source."""
import argparse
from pathlib import Path
from review_batch_utils import ROOT, read, write, sha, stamp, rel, batch_date

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--batch-date', type=batch_date, required=True)
args = parser.parse_args()
entries, errors = [], []
for folder in ('art', 'animations', 'branding'):
    for path in sorted((ROOT / folder).rglob('*.generation.json')):
        data = read(path)
        prompt = data.get('prompt')
        if not isinstance(prompt, str) or not prompt.startswith(f'prompts/continuation-{args.batch_date}/'):
            continue
        if sha(data['file']) != data['sha256']:
            errors.append(dict(file=data['file'], error='source_sha_changed'))
        refs = []
        for index, reference in enumerate(data.get('references', []), 1):
            source = reference.get('path', reference.get('file'))
            actual = str((ROOT / source).resolve())
            if sha(source) != reference['sha256']:
                errors.append(dict(file=data['file'], reference=source, error='reference_sha_changed'))
            refs.append(dict(inputImageIndex=reference.get('inputImageIndex', index), absolutePath=actual,
                projectPath=source, sha256=reference['sha256'], purpose=reference.get('role', reference.get('purpose')),
                originalAbsolutePath=reference.get('originalAbsolutePath')))
        entries.append(dict(file=data['file'], absolutePath=str((ROOT / data['file']).resolve()),
            generationRecord=rel(path), callId=data.get('callId', data.get('resultId')),
            prompt=prompt, sha256=data['sha256'], nativeCanvas=(data.get('nativeSize') or data.get('sourceNativeCanvas')
                or data.get('nativeCanvas') or [data.get('width'), data.get('height')]),
            references=refs, referenceCount=len(refs), referenceCollageUsed=False,
            noReferencesReason='No image reference recorded; requires investigation' if not refs else None,
            actualModel=data.get('actualModel'), actualQuality=data.get('actualQuality'),
            acceptance=data.get('acceptance', data.get('artAcceptance', 'unknown'))))
report = f'records/continuation-{args.batch_date}/actual-reference-inputs.json'
write(report, dict(recordedAt=stamp(), batchDate=args.batch_date, sources=entries, errors=errors,
    count=len(entries), scope='Actual generation inputs only; composed previews and source frames are linked through processing records.',
    referenceCollagesUsed=False, userVisualReviewStatus='pending'))
lines = ['# 本批图片的实际参考图', '', '按每次真实生成或编辑逐图列出绝对路径和用途。没有使用参考拼图。实际型号/质量未披露时记为未知；此清单不授予视觉通过。', '']
for entry in entries:
    lines += [f"## {entry['file']}", '', f"来源：`{entry['generationRecord']}`；提示词：`{entry['prompt']}`。", '']
    for ref in entry['references']:
        lines.append(f"- 参考 {ref['inputImageIndex']}：`{ref['absolutePath']}` — {ref['purpose']}")
        if ref.get('originalAbsolutePath'):
            lines.append(f"  原始指定来源：`{ref['originalAbsolutePath']}`（本项目副本作为实际图像输入）。")
    if not entry['references']:
        lines.append('没有记录图像参考，待调查。')
    lines += ['']
target = ROOT / f'docs/actual-reference-inputs-{args.batch_date}.md'
target.write_text('\n'.join(lines), encoding='utf-8')
assert not errors, errors
print(dict(report=report, markdown=rel(target), generatedSources=len(entries), referenceHashErrors=len(errors)))
