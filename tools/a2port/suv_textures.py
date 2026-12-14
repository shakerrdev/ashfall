import pathlib
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mlod

REPO = HERE.parents[1]
OUT = REPO / "Assets/Vehicles/Wheeled/ASH_ArmoredSUV/Data"
PREFIX = "ASH_ArmoredSUV"


def load(path, size=None):
    img = Image.open(path).convert("RGBA")
    if size and img.size != (size, size):
        img = img.resize((size, size), Image.LANCZOS)
    return np.asarray(img).astype(np.float32) / 255


def save(array, name):
    OUT.mkdir(parents=True, exist_ok=True)
    data = (np.clip(array, 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(data, "RGBA").save(OUT / f"{PREFIX}_{name}.png")
    print(OUT / f"{PREFIX}_{name}.png")


def uv_mask(lod, size, predicate):
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    for verts, tex, rvmat in lod.faces:
        if predicate(tex.lower(), rvmat.lower()):
            draw.polygon([(u * size, v * size) for _, _, u, v in verts], fill=255)
    return np.asarray(mask.filter(ImageFilter.MaxFilter(5))).astype(np.float32) / 255


def flat_nmo(size):
    nmo = np.zeros((size, size, 4), np.float32)
    nmo[..., 0] = 0.5
    nmo[..., 1] = 0.5
    nmo[..., 3] = 1.0
    return nmo


def nohq_to_nmo(nohq):
    nmo = np.empty_like(nohq)
    nmo[..., 0] = nohq[..., 3]
    nmo[..., 1] = 1.0 - nohq[..., 1]
    nmo[..., 2] = 0.0
    nmo[..., 3] = 1.0
    return nmo


def body(data, lod):
    size = 2048
    color = load(data / "armoredsuv_body_co.png", size)
    smdi = load(data / "armoredsuv_body_smdi.png", size)
    chrome = uv_mask(lod, size, lambda tex, rvmat: "chrom" in rvmat or "mirror" in rvmat)
    gloss = smdi[..., 2] * np.clip(smdi[..., 1] * 4.0, 0.25, 1.0)
    roughness = 1.0 - 0.7 * gloss
    roughness = roughness * (1 - chrome) + 0.12 * chrome
    bcr = color.copy()
    bcr[..., 3] = roughness
    save(bcr, "Body_BCR")
    nmo = nohq_to_nmo(load(data / "armoredsuv_body_nohq.png", size))
    nmo[..., 2] = chrome
    save(nmo, "Body_NMO")


def glass(data):
    size = 512
    bcr = load(data / "armoredsuv_glass_ca.png", size)
    bcr[..., 3] = 0.05
    save(bcr, "Glass_BCR")
    save(flat_nmo(size), "Glass_NMO")


def main(model):
    model = pathlib.Path(model)
    data = model.parent / "data"
    lod = mlod.read(model)[0]
    body(data, lod)
    glass(data)


if __name__ == "__main__":
    main(sys.argv[1])
