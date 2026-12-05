from pathlib import Path

from vehicle_table import VEHICLES

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "Scripts/Game/Ashfall/Vehicles/ASH_VehicleTable.c"


def main():
    lines = [
        "enum ASH_EVehiclePlace",
        "{",
        "\tTOWN,",
        "\tMILITARY,",
        "\tAIR,",
        "\tWATER",
        "}",
        "",
        "class ASH_VehicleTable",
        "{",
        "\tstatic const ref array<string> ENTRIES = {",
    ]
    rows = [f'\t\t"{name}|{prefab}|{place}|{weight:g}"' for name, prefab, place, weight in VEHICLES]
    lines.append(",\n".join(rows))
    lines += ["\t};", "}", ""]
    OUTPUT.write_text("\n".join(lines), newline="\n")
    print(f"{len(VEHICLES)} vehicles -> {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
