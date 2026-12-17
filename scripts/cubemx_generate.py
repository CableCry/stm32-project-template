"""Regenerates cubemx/<chip>/ from its .ioc with STM32CubeMX, without opening the window.

    python scripts/cubemx_generate.py                 every chip
    python scripts/cubemx_generate.py example_c092    one chip

A chip is any folder under cubemx/ that holds a .ioc file. Opening the .ioc in CubeMX and pressing
GENERATE CODE does exactly the same thing: use whichever you prefer.

CubeMX is found in its default install folder, or set the CUBEMX environment variable to the
folder that holds STM32CubeMX.exe. The first run for a chip family downloads its firmware package
(over 1 GB for some), so it can take several minutes.
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
TIMEOUT_S = 1800


def chips():
    """{chip name: its .ioc}, one per folder under cubemx/."""
    found = {}
    for folder in sorted((PROJECT / "cubemx").iterdir()):
        iocs = sorted(folder.glob("*.ioc")) if folder.is_dir() else []
        if iocs:
            found[folder.name] = iocs[0]
    return found


def find_cubemx():
    candidates = [os.environ.get("CUBEMX"),
                  Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "STM32CubeMX",
                  Path("C:/Program Files/STMicroelectronics/STM32Cube/STM32CubeMX"),
                  Path.home() / "STM32CubeMX",
                  Path("/usr/local/STMicroelectronics/STM32Cube/STM32CubeMX"),
                  Path("/Applications/STMicroelectronics/STM32CubeMX.app/Contents/Resources")]
    for candidate in candidates:
        if candidate and any((Path(candidate) / name).exists() for name in ("STM32CubeMX.exe", "STM32CubeMX")):
            return Path(candidate)
    raise SystemExit("STM32CubeMX not found. Set CUBEMX to the folder that holds STM32CubeMX.exe")


def generate(chip, ioc, cubemx):
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as script:
        script.write(f"config load {ioc}\nproject generate\nexit\n")
    windows = os.name == "nt"
    java = cubemx / "jre" / "bin" / ("java.exe" if windows else "java")
    program = cubemx / ("STM32CubeMX.exe" if windows else "STM32CubeMX")
    print(f"{chip}: generating from {ioc.relative_to(PROJECT)} ...", flush=True)
    try:
        result = subprocess.run([str(java), "-jar", str(program), "-q", script.name], cwd=cubemx,
                                capture_output=True, text=True, timeout=TIMEOUT_S)
    except subprocess.TimeoutExpired:
        raise SystemExit(f"{chip}: CubeMX did not finish in {TIMEOUT_S} s. Open the .ioc in CubeMX and "
                         "generate there to see what it is asking for.")
    finally:
        os.unlink(script.name)
    # CubeMX prints OK after each script line that worked: the load, then the generate
    if result.stdout.count("OK") < 2:
        print(result.stdout[-3000:])
        raise SystemExit(f"{chip}: generation failed, see the CubeMX output above")
    print(f"{chip}: done")


def main():
    known = chips()
    wanted = sys.argv[1:] or list(known)
    unknown = [chip for chip in wanted if chip not in known]
    if unknown:
        raise SystemExit(f"no .ioc found for {unknown}. Chips here: {list(known)}")
    cubemx = find_cubemx()
    for chip in wanted:
        generate(chip, known[chip], cubemx)


if __name__ == "__main__":
    main()
