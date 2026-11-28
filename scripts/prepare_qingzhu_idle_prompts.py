"""Prepare four real-image idle pose requests for the newly approved sword minion."""
from review_batch_utils import ROOT, write
entity='collectible-f01-minion-02'
base='art/characters/'+entity+'-master-v1.png'
phases=[
    'Frame1 neutral ready-stance: open amber eyes, relaxed mouth, quiet two-handed sword guard, breathe naturally; not attacking. Keep baseline boot positions and face/head scale exactly aligned with input1.',
    'Frame2 inhale: chest and shoulders rise a very small natural amount, elbows flex subtly while BOTH hands stay on the same sword grip; eyes open, weight stays on both original planted boots. Ponytail/green ribbons and red sword tassel lag gently. No step or weapon swing.',
    'Frame3 blink at the inhale-to-exhale transition: eyelids closed naturally for one blink, chest settles slightly; same face, no smile change. Tiny sleeve/hair/tassel response, both hands and sword stay in the same ready guard, feet stay planted. No attack.',
    'Frame4 exhale and return toward frame1: eyes reopen, shoulders settle to the frame1 baseline, hair/ribbons and tassel gently ease back. Preserve two planted boots and the same stance; forward cyclic timing should naturally connect frame4 to frame1. Do not reverse or duplicate another frame.'
]
for index,phase in enumerate(phases,1):
    text='''Use case: identity-preserve. ONE independently drawn full-body 2D animation key pose for 灵符对弈 青竹剑客 collectible-f01-minion-02 idle. Input1 is the exact user-approved native master and fixes identity, camera, anatomy, outfit and hand ownership. Preserve the youthful male chibi proportions, amber eyes, dark-brown long high ponytail with jade/green hair tie, green bamboo-patterned ivory/gold robe and split skirt, gold/jade belt ornaments, paired green boots, round woven bamboo travelling hat strapped behind him, and ONE straight silver blade with green/gold hilt and red tassel. Both hands grip the same hilt on viewer-right, blade points diagonally across the torso toward viewer-left. No additional weapon, blade, hand, fingers or leg. No mirroring.
'''
    if index==1:
        text+='Inputs2/3 are actual accepted Daoist material/palette references only; no UI or text.\n'
        refs=[dict(path=base,role='exact user-approved native identity master, body scale, clothing, sword hand ownership and camera'),
              dict(path='references/art/mail-ui.png',role='primary Daoist jade/ivory/gold hand-painted material direction; no UI'),
              dict(path='references/art/team-ui.png',role='primary rounded form/material finishing direction; no UI')]
    else:
        text+='Input2 is the actual new idle frame1 candidate, used only to keep the full-body ready stance, scale and screen registration consistent. Input1 remains the approved identity authority.\n'
        refs=[dict(path=base,role='exact approved identity and outfit/sword hand ownership authority'),
              dict(path=f'animations/{entity}/front3q/idle/source/frame-01-v1.png',role='actual idle-frame1 candidate for matching baseline stance, body scale and canvas registration; not visually approved')]
    text+=phase+'\n'
    text+='''Technical: native square1254x1254 real transparent RGBA, one complete isolated figure. Preserve input1 whole-canvas subject position and scale; foot/face coordinates should stay consistent, no zoom/reframe. All ponytail tips, sword tip, tassel, robe and boots fully inside the image with visible clear margin. No floor, shadow, particles, aura, background haze, UI, text, numbers, grid, sheet, watermark or multiple variants. Fully redraw the requested pose with subtle actual anatomical and cloth motion, not a static-image shift or scale. High-definition Daoist hand-painted chibi rendering matching the inputs.'''
    target=ROOT/f'prompts/continuation-20261127/{entity}-idle-frame-{index:02d}-v1.txt'
    assert not target.exists()
    target.write_text(text,encoding='utf-8')
    write(f'records/continuation-20261127/{entity}-idle-frame-{index:02d}-reference-inputs.json',refs)
print({'framePromptsPrepared':4,'actualImagesGenerated':0})
