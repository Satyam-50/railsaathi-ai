"""Stage only runtime source and JSON assets for SAM."""
from pathlib import Path
from shutil import copyfile

here = Path(__file__).resolve().parent
for glob in ("backend/*/*.py","data/*.json"):
    for source in here.parent.glob(glob):
        if source.parent.name=="tests":
            continue
        target=here/"package"/source.relative_to(here.parent)
        target.parent.mkdir(exist_ok=True,parents=True)
        copyfile(source,target)
