"""Create native-pixel foot grids for manual hero03 observations only."""
import argparse

from PIL import Image, ImageDraw

from hero03_motion_plan import CONFIG, MASTER, ROOT, selected_sources
from review_batch_utils import sha, stamp, write


CROP = (200, 1000, 800, 254)  # x, y, width, height in the original source
HEADER_HEIGHT = 24
THEMES = (
    ("light", "#eee6d4", "#123c36", "#b5aa91"),
    ("dark", "#123c36", "#eee6d4", "#52746a"),
)


def build(action):
    selected = selected_sources()["actions"].get(action, {})
    if not selected:
        raise ValueError(f"No selected hero03 {action} sources")
    frames = sorted(selected, key=int)
    names = [("accepted master", MASTER)] + [
        (f"frame-{int(frame):02d} {CONFIG[action]['phases'][int(frame) - 1]}", selected[frame])
        for frame in frames
    ]
    x0, y0, width, height = CROP
    row_height = HEADER_HEIGHT + height
    result = Image.new("RGB", (width, row_height * len(names) * len(THEMES)))
    sources = []
    views = []
    for index, (label, name) in enumerate(names):
        with Image.open(ROOT / name) as opened:
            if opened.size != (1254, 1254) or opened.mode != "RGBA":
                raise ValueError(f"Expected unscaled1254 RGBA source: {name}")
            crop = opened.crop((x0, y0, x0 + width, y0 + height))
        source_hash = sha(name)
        sources.append(dict(path=name, sha256=source_hash, nativeSize=[1254, 1254]))
        for theme_index, (theme, background, foreground, grid_color) in enumerate(THEMES):
            row = index * len(THEMES) + theme_index
            top = row * row_height
            pane = Image.new("RGBA", (width, height), background)
            pane.alpha_composite(crop)
            pane = pane.convert("RGB")
            draw = ImageDraw.Draw(pane)
            for x in range(x0, x0 + width, 50):
                local_x = x - x0
                draw.line((local_x, 0, local_x, height - 1), fill=grid_color)
                draw.text((local_x + 2, 2), str(x), fill=foreground)
            for y in range(y0, y0 + height, 50):
                local_y = y - y0
                draw.line((0, local_y, width - 1, local_y), fill=grid_color)
                # y1000 is printed in the header so it does not obscure x200.
                if local_y:
                    label_y = min(local_y + 2, height - 13)
                    draw.text((2, label_y), str(y), fill=foreground)
            result.paste(background, (0, top, width, top + row_height))
            result.paste(pane, (0, top + HEADER_HEIGHT))
            ImageDraw.Draw(result).text(
                (5, top + 6), f"{label} / {theme} / native1:1 / source x200..999 y1000..1253", fill=foreground
            )
            views.append(dict(
                source=name, sourceSha256=source_hash, theme=theme,
                outputCropRect=[0, top + HEADER_HEIGHT, width, height],
                sourceCropRect=list(CROP), pixelScale=1,
            ))
    target = f"qa/continuation-20261127/hero-03-{action}-foot-observation.png"
    if (ROOT / target).exists() or (ROOT / (target + ".processing.json")).exists():
        raise FileExistsError(f"Refusing to overwrite existing measurement: {target}")
    (ROOT / target).parent.mkdir(parents=True, exist_ok=True)
    result.save(ROOT / target)
    write(target + ".processing.json", dict(
        file=target, sha256=sha(target), entityId="hero-03", actionId=action,
        recordedAt=stamp(), formalAsset=False,
        operation="native1to1_foot_crop_light_dark_single_vertical_stack_with50px_source_grid_preview_only",
        cropRect=list(CROP), pixelScale=1, coordinateOrigin="top-left", units="pixels",
        gridSpacingPixels=[50, 50], canvas=list(result.size),
        derivedFrom=sources, views=views,
        sourcePixelsRescaled=False, sourcePixelsTranslatedForRegistration=False,
        registrationPerformed=False, artAcceptance="not_assessed", userReviewConfirmed=False,
        purpose="Manual visual foot observation only; no root, registration, anatomy, motion or acceptance conclusion.",
    ))
    return dict(action=action, file=target, sha256=sha(target), sourceCount=len(names),
                canvas=list(result.size), pixelScale=1, userReviewConfirmed=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--action", choices=("idle", "hurt", "cast"), required=True)
    print(build(parser.parse_args().action))
