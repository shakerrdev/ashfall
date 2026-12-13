import hashlib
import pathlib

FOLDER = "Assets/Structures/Ashfall/Houses/Data"
PREFIX = "ASH_House_"

T = {
    "paint": ("{BB440784A103CB06}Assets/_SharedData/Metal/ST_MetalPaint_Coated_1m_BCR.edds", "{839CBC1678749998}Assets/_SharedData/Metal/ST_MetalPaint_Coated_1m_NMO.edds"),
    "paint_mate": ("{6390F3AA091C74E1}Assets/_SharedData/Metal/ST_MetalPaint_Mate_1m_BCR.edds", "{E33A5A9E39D9E660}Assets/_SharedData/Metal/ST_MetalPaint_Mate_1m_NMO.edds"),
    "rust": ("{C5EEAF752073C75C}Assets/_SharedData/Metal/ST_Metal_Rust_Coarse01_1m_BCR.edds", "{FD3614E7F90495C2}Assets/_SharedData/Metal/ST_Metal_Rust_Coarse01_1m_NMO.edds"),
    "rusted_paint": ("{881354997C629FF8}Assets/_SharedData/Metal/ST_metal_painted_rusted_02_BCR.edds", "{B0CBEF0BA515CD66}Assets/_SharedData/Metal/ST_metal_painted_rusted_02_NMO.edds"),
    "galv": ("{6E3195AD6C06CB70}Assets/_SharedData/Metal/ST_Metal_Galv_01_BCR.edds", "{56E92E3FB57199EE}Assets/_SharedData/Metal/ST_Metal_Galv_01_NMO.edds"),
    "steel": ("{FA742FE6A11B2766}Assets/_SharedData/Metal/ST_Steel_Base_01_BCR.edds", "{C2AC9474786C75F8}Assets/_SharedData/Metal/ST_Steel_Base_01_NMO.edds"),
    "wood_rough": ("{12F7DB7333E60620}Assets/_SharedData/Wood/ST_WoodPlain_Rough_01_BCR.edds", "{6E8CE1807D694599}Assets/_SharedData/Wood/ST_WoodPlain_Rough_01_NMO.edds"),
    "wood_mid": ("{1AA12E733F4CD6D9}Assets/_SharedData/Wood/ST_WoodPlain_Mid_01_BCR.edds", "{227995E1E63B8447}Assets/_SharedData/Wood/ST_WoodPlain_Mid_01_NMO.edds"),
    "wood_clean": ("{BC9A8DF1F2EDD684}Assets/_SharedData/Wood/ST_WoodPlain_Clean_01_BCR.edds", "{844236632B9A841A}Assets/_SharedData/Wood/ST_WoodPlain_Clean_01_NMO.edds"),
    "bark": ("{F6E3C973E0AF3334}Assets/_SharedData/Wood/ST_Wood_Bark_01_BCR.edds", "{CE3B72E139D861AA}Assets/_SharedData/Wood/ST_Wood_Bark_01_NMO.edds"),
    "plywood": ("{13363D128E99F591}Assets/_SharedData/Wood/ST_Plywood_03_BCR.edds", "{2BEE868057EEA70F}Assets/_SharedData/Wood/ST_Plywood_03_NMO.edds"),
    "concrete_rough": ("{2483ECDD78B9260E}Assets/_SharedData/Concrete/ST_Concrete_Rough_01_BCR.edds", "{1C5B574FA1CE7490}Assets/_SharedData/Concrete/ST_Concrete_Rough_01_NMO.edds"),
    "concrete_bare": ("{1624A684A875CD76}Assets/_SharedData/Concrete/ST_Concrete_Bare_01_BCR.edds", "{2EFC1D1671029FE8}Assets/_SharedData/Concrete/ST_Concrete_Bare_01_NMO.edds"),
    "tar": ("{90D434717C26D063}Assets/_SharedData/Roof/ST_TarPaper_BCR.edds", "{A80C8FE3A55182FD}Assets/_SharedData/Roof/ST_TarPaper_NMO.edds"),
    "cloth_pattern": ("{4122799330BA4FBB}Assets/_SharedData/Fabric/ST_Cloth_02_Pattern_BCR.edds", "{419234DA52D53AE0}Assets/_SharedData/Fabric/ST_Fabric_Rough01_1m_NMO.edds"),
    "fabric": ("{794A8F488BA2687E}Assets/_SharedData/Fabric/ST_Fabric_Rough01_1m_BCR.edds", "{419234DA52D53AE0}Assets/_SharedData/Fabric/ST_Fabric_Rough01_1m_NMO.edds"),
    "plaster": ("{9C568F5695FC2681}Assets/_SharedData/Plaster/ST_Plaster_Clean_White_01_BCR.edds", "{A48E34C44C8B741F}Assets/_SharedData/Plaster/ST_Plaster_Clean_White_01_NMO.edds"),
    "plastic": ("{5F54C1714DAA5E23}Assets/_SharedData/Plastic/ST_Plastic_Fine01_1m_BCR.edds", "{678C7AE394DD0CBD}Assets/_SharedData/Plastic/ST_Plastic_Fine01_1m_NMO.edds"),
    "bricks": ("{EB2D99D39E874CE7}Assets/_SharedData/Brick/ST_Bricks_Rough_01_BCR.edds", "{D3F5224147F01E79}Assets/_SharedData/Brick/ST_Bricks_Rough_01_NMO.edds"),
    "plastic_wrinkle": ("{AA5CBBA49E90B60B}Assets/_SharedData/Plastic/ST_PlasticCanvas_01_BCR.edds", "{F9AA69A6CF613C5F}Assets/_SharedData/Plastic/ST_PlasticWrinkle_01_NMO.edds"),
}

MASK = {
    "leaks": "{FC2938952113721E}Assets/_SharedData/DetailMask/ST_Leaks_03_Mask1.edds",
    "leaks2": "{68CF530039E6EFAD}Assets/_SharedData/DetailMask/ST_Leaks_02_Mask1.edds",
    "rust": "{8FA1F0FA3228E55D}Assets/_SharedData/DetailMask/ST_Rust_01_Mask1.edds",
    "rust2": "{A585D759C4C68372}Assets/_SharedData/DetailMask/ST_Rust_02_Mask1.edds",
    "peel": "{441DC3A3D68D971E}Assets/_SharedData/DetailMask/ST_Metal_Peel_01_Mask1.edds",
    "dirt": "{A074608E879A25CB}Assets/_SharedData/DetailMask/ST_Dirt_01_Mask1.edds",
    "paint_peel": "{37524A19D6A23FC6}Assets/_SharedData/DetailMask/ST_Paint_peeling_02_Mask1.edds",
}

RUST = ("rust", (0.42, 0.27, 0.17), 1.4, 0.5)

SPEC = {
    "Concrete": [("concrete_rough", (0.62, 0.6, 0.56), 2.0, 0.0, 1.0), ("concrete_bare", (0.4, 0.38, 0.34), "dirt", 1.2, 0.45)],
    "TinGreen": [("paint", (0.035, 0.085, 0.045), 1.5, 0.25, 1.0), ("rust", (0.42, 0.25, 0.15), "leaks", 1.6, 0.42), ("rust", (0.3, 0.17, 0.1), "rust", 2.5, 0.55)],
    "TinGreenInner": [("paint", (0.025, 0.055, 0.035), 1.7, 0.2, 1.0), ("rust", (0.3, 0.19, 0.12), "leaks2", 1.5, 0.35)],
    "TinBlue": [("paint", (0.32, 0.5, 0.62), 1.5, 0.2, 1.0), ("rust", (0.45, 0.25, 0.14), "leaks", 1.3, 0.3), ("rust", (0.35, 0.18, 0.1), "rust", 2.0, 0.45)],
    "TinPatch": [("paint", (0.78, 0.76, 0.7), 1.6, 0.1, 1.0), ("rust", (0.45, 0.28, 0.17), "leaks2", 1.6, 0.5)],
    "RoofPale": [("galv", (0.72, 0.75, 0.68), 1.6, 0.5, 1.0), ("rust", (0.4, 0.3, 0.22), "rust2", 1.4, 0.55)],
    "WoodDark": [("wood_rough", (0.14, 0.08, 0.045), 2.2, 0.0, 1.0)],
    "WoodGrey": [("wood_rough", (0.24, 0.2, 0.16), 2.3, 0.0, 1.0), ("wood_mid", (0.09, 0.075, 0.06), "dirt", 1.0, 0.5)],
    "WoodBleached": [("wood_rough", (0.42, 0.39, 0.34), 2.3, 0.0, 1.0), ("wood_mid", (0.17, 0.15, 0.12), "dirt", 1.0, 0.55)],
    "WoodFloor": [("wood_mid", (0.055, 0.05, 0.045), 2.0, 0.0, 1.0)],
    "WoodYellow": [("wood_rough", (0.6, 0.36, 0.02), 2.0, 0.0, 1.0), ("wood_rough", (0.22, 0.19, 0.15), "paint_peel", 1.5, 0.5)],
    "WoodFurniture": [("wood_clean", (0.2, 0.07, 0.02), 1.6, 0.0, 1.0)],
    "Log": [("bark", (0.36, 0.26, 0.18), 2.2, 0.0, 1.0)],
    "Ceiling": [("wood_rough", (0.03, 0.025, 0.02), 2.4, 0.0, 1.0)],
    "DoorWhite": [("paint", (0.74, 0.72, 0.67), 1.5, 0.2, 1.0), ("rust", (0.45, 0.25, 0.14), "rust2", 2.2, 0.28), ("rust", (0.4, 0.24, 0.14), "leaks2", 1.4, 0.3)],
    "FrameWhite": [("paint", (0.82, 0.82, 0.78), 1.4, 0.2, 1.0), ("rust", (0.45, 0.28, 0.17), "rust", 2.0, 0.6)],
    "SteelRust": [("rust", (0.2, 0.13, 0.09), 2.0, 0.3, 1.0), ("steel", (0.06, 0.055, 0.05), "peel", 1.2, 0.5)],
    "SteelDark": [("steel", (0.12, 0.12, 0.12), 1.4, 0.7, 1.0)],
    "SteelGrey": [("steel", (0.17, 0.17, 0.165), 1.2, 0.8, 1.0)],
    "Slot": [("paint_mate", (0.008, 0.008, 0.008), 2.5, 0.0, 1.0)],
    "Switch": [("plastic", (0.78, 0.78, 0.75), 1.4, 0.0, 1.0)],
    "OSB": [("plywood", (0.5, 0.36, 0.2), 2.2, 0.0, 1.0), ("wood_mid", (0.2, 0.14, 0.08), "dirt", 1.0, 0.55)],
    "Plywood": [("plywood", (0.45, 0.43, 0.39), 2.2, 0.0, 1.0), ("wood_mid", (0.14, 0.13, 0.11), "leaks2", 1.3, 0.5)],
    "Blocks": [("concrete_rough", (0.46, 0.45, 0.42), 2.2, 0.0, 1.0), ("concrete_bare", (0.2, 0.19, 0.17), "dirt", 1.2, 0.4)],
    "Mortar": [("concrete_bare", (0.08, 0.075, 0.068), 2.5, 0.0, 1.0)],
    "TarPaper": [("tar", (0.16, 0.15, 0.14), 2.0, 0.0, 1.0)],
    "Brick": [("concrete_rough", (0.3, 0.06, 0.025), 2.2, 0.0, 1.0)],
    "Quilt": [("cloth_pattern", (0.85, 0.38, 0.1), 2.4, 0.0, 1.0)],
    "Mattress": [("fabric", (0.33, 0.28, 0.2), 2.4, 0.0, 1.0)],
    "Pillow": [("fabric", (0.05, 0.09, 0.02), 2.4, 0.0, 1.0)],
    "Sack": [("fabric", (0.55, 0.45, 0.28), 2.4, 0.0, 1.0)],
    "Poster": [("plaster", (0.58, 0.33, 0.12), 2.2, 0.0, 1.0)],
    "Paper": [("plaster", (0.85, 0.84, 0.8), 2.2, 0.0, 1.0)],
    "Map": [("plaster", (0.33, 0.43, 0.27), 2.2, 0.0, 1.0)],
    "FlagRed": [("fabric", (0.4, 0.008, 0.008), 2.4, 0.0, 1.0)],
    "FlagWhite": [("fabric", (0.85, 0.85, 0.82), 2.4, 0.0, 1.0)],
    "FlagBlue": [("fabric", (0.01, 0.02, 0.2), 2.4, 0.0, 1.0)],
    "Postcard": [("plaster", (0.28, 0.33, 0.36), 2.0, 0.0, 1.0)],
    "Bulb": [("plastic", (1.0, 0.98, 0.9), 0.4, 0.0, 1.0)],
    "Cable": [("plastic", (0.02, 0.02, 0.02), 1.6, 0.0, 1.0)],
    "MailBlue": [("paint", (0.02, 0.09, 0.45), 1.3, 0.2, 1.0), ("rust", (0.3, 0.18, 0.1), "rust", 3.0, 0.3)],
    "BagBlue": [("plastic_wrinkle", (0.04, 0.16, 0.5), 1.0, 0.0, 1.0)],
    "Keypad": [("plastic", (0.45, 0.45, 0.43), 1.4, 0.0, 1.0)],
    "Keys": [("plastic", (0.22, 0.27, 0.32), 1.4, 0.0, 1.0)],
    "Screen": [("plastic", (0.35, 0.45, 0.3), 0.6, 0.0, 1.0)],
    "BrickWall": [("bricks", (0.55, 0.42, 0.38), 2.2, 0.0, 1.0), ("concrete_bare", (0.12, 0.1, 0.08), "dirt", 1.2, 0.35)],
    "Whitewash": [("plaster", (0.62, 0.6, 0.56), 2.2, 0.0, 1.0), ("concrete_bare", (0.25, 0.22, 0.18), "leaks2", 1.4, 0.35)],
    "Plaster": [("plaster", (0.38, 0.36, 0.33), 2.2, 0.0, 1.0), ("concrete_bare", (0.15, 0.13, 0.11), "dirt", 1.2, 0.4)],
    "Stone": [("concrete_rough", (0.32, 0.29, 0.22), 2.2, 0.0, 1.0), ("concrete_bare", (0.12, 0.11, 0.08), "dirt", 1.2, 0.45)],
    "RoofGrey": [("concrete_rough", (0.3, 0.31, 0.3), 2.0, 0.0, 1.0), ("concrete_bare", (0.1, 0.1, 0.08), "leaks", 1.4, 0.4)],
    "RoofRust": [("rust", (0.35, 0.22, 0.14), 1.8, 0.3, 1.0)],
    "TinRed": [("paint", (0.25, 0.02, 0.012), 1.5, 0.2, 1.0), ("rust", (0.3, 0.18, 0.1), "rust", 2.0, 0.35)],
    "TinOrange": [("paint", (0.42, 0.14, 0.02), 1.5, 0.2, 1.0), ("rust", (0.3, 0.18, 0.1), "rust2", 2.0, 0.4)],
    "TinYellowBoard": [("wood_rough", (0.55, 0.42, 0.06), 2.0, 0.0, 1.0), ("wood_rough", (0.2, 0.17, 0.13), "paint_peel", 1.5, 0.4)],
    "TinLightBlue": [("paint", (0.2, 0.38, 0.5), 1.5, 0.2, 1.0), ("rust", (0.3, 0.18, 0.1), "leaks", 1.5, 0.35)],
    "WoodGreen": [("wood_rough", (0.025, 0.08, 0.035), 2.0, 0.0, 1.0), ("wood_rough", (0.15, 0.13, 0.1), "paint_peel", 1.5, 0.3)],
    "FloorTile": [("concrete_bare", (0.3, 0.1, 0.04), 1.6, 0.0, 1.0)],
    "Tire": [("plastic", (0.02, 0.02, 0.02), 2.2, 0.0, 1.0)],
    "Gutter": [("paint", (0.12, 0.22, 0.17), 1.4, 0.3, 1.0), ("rust", (0.3, 0.18, 0.1), "leaks2", 1.6, 0.3)],
}


def guid(name):
    return hashlib.sha1(f"ashfall/house-material/{name}".encode()).hexdigest()[:16].upper()


def path(name):
    return f"{FOLDER}/{PREFIX}{name}.emat"


def resource(name):
    return f"{{{guid(name)}}}{path(name)}"


def emat(name):
    lines = ["MatPBRMulti {"]
    layers = SPEC[name]
    base_tex, color, rough, metal, tiling = layers[0]
    bcr, nmo = T[base_tex]
    lines += [
        f" Color_1 {color[0]:g} {color[1]:g} {color[2]:g} 1",
        f' BCR_1 "{bcr}"',
        f' NMO_1 "{nmo}"',
        f' UVTransform_1 MatUVTransform "{{{guid(name + "/uv1")}}}" {{',
        f"  TilingU {tiling:g}",
        f"  TilingV {tiling:g}",
        " }",
        f" Roughness_1 {rough:g}",
        f" Metalness_1 {metal:g}",
    ]
    for i, (tex, color, mask, sharp, offset) in enumerate(layers[1:], start=2):
        bcr, nmo = T[tex]
        lines += [
            f" Enabled_{i} 1",
            f" Color_{i} {color[0]:g} {color[1]:g} {color[2]:g} 1",
            f' BCR_{i} "{bcr}"',
            f' NMO_{i} "{nmo}"',
            f" MaskSharpness_{i} {sharp:g}",
            f" MaskOffset_{i} {offset:g}",
            f' Mask_{i} "{MASK[mask]}"',
            f" MaskUVScale_{i} 0.5",
            f" Roughness_{i} 2",
            f" Metalness_{i} 0.1",
        ]
    lines.append("}")
    return "\n".join(lines) + "\n"


def meta(name):
    return "\n".join([
        "MetaFileClass {",
        f' Name "{resource(name)}"',
        " Configurations {",
        "  EMATResourceClass PC {",
        "  }",
        "  EMATResourceClass XBOX_ONE : PC {",
        "  }",
        "  EMATResourceClass PS4 : PC {",
        "  }",
        "  EMATResourceClass HEADLESS : PC {",
        "  }",
        " }",
        "}",
    ]) + "\n"


def write(repo):
    folder = pathlib.Path(repo) / FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    for name in SPEC:
        (folder / f"{PREFIX}{name}.emat").write_text(emat(name), newline="\n")
        meta_path = folder / f"{PREFIX}{name}.emat.meta"
        if not meta_path.exists():
            meta_path.write_text(meta(name), newline="\n")
    return len(SPEC)


if __name__ == "__main__":
    import sys
    repo = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[2]
    print(write(repo), "materials")
