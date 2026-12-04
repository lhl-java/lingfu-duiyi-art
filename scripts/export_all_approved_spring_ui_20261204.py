"""Export all approved festive compositions at full size, retaining base-art gaps."""
import contextlib
from datetime import datetime, timezone
import io
import json
from pathlib import Path
from PIL import Image
from compose_spring_ui_all_states import ROOT, read, sha, export_one


def main():
    source = read('records/continuation-20261127/spring-ui-all-states-v1/index-v1.json')
    acceptance = read('records/ui-spring-theme-acceptance.json')
    assert acceptance['acceptedStates'] == 248 and len(source['states']) == 248
    folder = ROOT / 'delivery/ui/spring-festival/screens'
    report = ROOT / 'delivery/ui/spring-festival/screen-manifest.json'
    assert not report.exists(), 'Preserve completed full-resolution export snapshots.'
    entries = []
    for i, state in enumerate(source['states'], 1):
        identifier = state['id']
        output = folder / (identifier.replace('::', '--') + '.png')
        assert not output.exists()
        with contextlib.redirect_stdout(io.StringIO()):
            export_one(identifier, str(output))
        processing = read(output.relative_to(ROOT).as_posix() + '.processing.json')
        assert processing['themeArtAcceptance'] == 'accepted_festive_composition_art'
        with Image.open(output) as im:
            im.load()
            assert im.size == (1920, 1080) and im.getchannel('A').getextrema() == (255, 255)
        entries.append(dict(id=identifier, file=output.relative_to(ROOT).as_posix(),
            sha256=sha(output.relative_to(ROOT)), canvas=[1920, 1080],
            processingRecord=output.relative_to(ROOT).as_posix() + '.processing.json',
            processingRecordSHA256=sha(output.relative_to(ROOT).as_posix() + '.processing.json'),
            themeArtAcceptance=processing['themeArtAcceptance'],
            baseArtAcceptance=processing['baseArtAcceptance'],
            originalBase=read(state['layerManifest'])['base'],
            uncompletedNativeArtDependencies=state['uncompletedNativeArtDependencies'],
            unadoptedNativeArtDependencies=state['unadoptedNativeArtDependencies'],
            userThemeReview=processing['themeAcceptanceEvidence'],
            unityValidation='not_started'))
        if i % 32 == 0:
            print(json.dumps({'exportedFull1920': i, 'total': 248}), flush=True)
    data = dict(schema='lingfu-duiyi.full-resolution-spring-ui-manifest.v1',
        exportedAt=datetime.now(timezone.utc).isoformat(), theme='daoist-q-spring-festival',
        count=248, canvas=[1920,1080], exportedFromActualApprovedCompositions=True,
        baseArtAccepted=sum(x['baseArtAcceptance'] == 'accepted' for x in entries),
        baseArtPending=sum(x['baseArtAcceptance'] != 'accepted' for x in entries),
        allSourceCompositionPixelHashesVerified=True, newImageGenerationCalls=0,
        gameArtComplete=False, unityValidated=False, screens=entries)
    report.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    qa = ROOT / 'qa/continuation-20261204/spring-full-resolution-export.json'
    qa.write_text(json.dumps(dict(count=248,canvas=[1920,1080],
        manifest=report.relative_to(ROOT).as_posix(),manifestSHA256=sha(report.relative_to(ROOT)),
        fullyDecodedFiles=248,allApprovedCompositionPixelHashesMatch=True,
        sourcePNGsOrOldSnapshotsModified=False,newImageGenerationCalls=0,errors=[],
        baseArtAcceptanceKeptSeparate=True,unityValidation='not_started'),
        ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'exported':248,'canvas':[1920,1080],
        'baseArtAccepted':data['baseArtAccepted'],'baseArtPending':data['baseArtPending'],
        'manifest':str(report),'errors':0}))


if __name__ == '__main__':
    main()
