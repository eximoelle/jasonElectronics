"""Check the staged app and simulate a missing transitive dependency."""
from pathlib import Path
import shutil
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.package_macos import LOCAL, dependencies, verify_bundle


app = Path(sys.argv[1])
verify_bundle(app)
with tempfile.TemporaryDirectory() as tmp:
    copy = Path(tmp) / app.name
    shutil.copytree(app, copy)
    frameworks = copy / 'Contents/Frameworks'
    # Prefer the exact dependency missing from 0.1.0 when linked by this build.
    nested = [link for lib in frameworks.iterdir()
              for link in dependencies(lib) if link.startswith(LOCAL)]
    if nested:
        missing = next((link for link in nested if 'brotlicommon' in link), nested[0])
        (frameworks / Path(missing).name).unlink()
        try:
            verify_bundle(copy)
        except ValueError as error:
            if missing not in str(error):
                raise
        else:
            raise AssertionError(f'Accepted missing dependency {missing}')
        print(f'Detected missing dependency {missing}')
