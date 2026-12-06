"""Step 9: pack solution/ into one zip (exact folder structure, no hidden/system files)."""

import zipfile

from stimuli import ROOT, SOLUTION

ZIP = ROOT / "CompVP_Part2.zip"

with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(SOLUTION.rglob("*")):
        if p.is_file() and not p.name.startswith("."):
            z.write(p, p.relative_to(SOLUTION))
print(f"saved {ZIP}  ({ZIP.stat().st_size / 1e6:.1f} MB)")
