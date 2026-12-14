import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paa
import pbo

REPO = HERE.parents[1]
WORK = REPO / "work" / "a2port"
UPSTREAM = "https://github.com/yegorovi/odol2mlod"
COMMIT = "842be29a7f3e568c7a66a5af89abd4dc21cc01bb"


def converter():
    src = WORK / "odol2mlod"
    exe = src / "odol2mlod"
    if exe.exists():
        return exe
    WORK.mkdir(parents=True, exist_ok=True)
    if not src.exists():
        subprocess.run(["git", "clone", "-q", UPSTREAM, str(src)], check=True)
    subprocess.run(["git", "-C", str(src), "checkout", "-q", COMMIT], check=True)
    subprocess.run(["patch", "-s", "-p0", "-i", str(HERE / "odol2mlod.patch")], cwd=src, check=True)
    subprocess.run(["g++", "-O2", "-std=c++17", "-o", str(exe), "odol2mlod.cpp"], cwd=src, check=True)
    return exe


def convert(pbo_path, out):
    out = pathlib.Path(out)
    files = [pathlib.Path(p) for p in pbo.extract(pbo_path, out)]
    exe = converter()
    for path in files:
        if path.suffix.lower() == ".p3d":
            target = path.with_name(path.stem + "_mlod.p3d")
            with open(path.with_name(path.stem + "_proxies.txt"), "w") as log:
                subprocess.run([str(exe), str(path), str(target)], stdout=subprocess.DEVNULL, stderr=log, env={"PROXYDUMP": "1"}, check=True)
            print("model", target)
        elif path.suffix.lower() == ".paa":
            paa.read(path).save(path.with_suffix(".png"))
            print("texture", path.with_suffix(".png"))


if __name__ == "__main__":
    convert(sys.argv[1], sys.argv[2])
