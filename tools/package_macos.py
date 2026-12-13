"""Stage, relocate and ad hoc sign the local macOS application."""
from pathlib import Path
import shutil
import subprocess
import tempfile


def run(*args):
    subprocess.run(args, check=True)


def bundle_dependencies(binary, frameworks):
    options = []
    library = binary.parent == frameworks
    if library:
        options.extend(['-id', '@loader_path/' + binary.name])

    links = subprocess.check_output(['otool', '-L', binary], text=True)
    for line in links.splitlines()[1:]:
        original = line.strip().split(' (')[0]
        if not original.startswith('/opt/homebrew/'):
            continue
        target = frameworks / Path(original).name
        if not target.exists():
            shutil.copyfile(original, target)
            bundle_dependencies(target, frameworks)
        if target != binary:
            options.extend(['-change', original, '@executable_path/../Frameworks/' + target.name])

    if options:
        run('install_name_tool', *options, binary)
    if library:
        run('codesign', '--force', '--sign', '-', binary)


def main():
    root = Path(__file__).resolve().parents[1] / 'build-macos'
    dist = root / 'dist'
    dist.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        app = Path(tmp) / 'jasonElectronics.app'
        shutil.copytree(root / app.name, app)
        contents = app / 'Contents'
        frameworks = contents / 'Frameworks'
        frameworks.mkdir(exist_ok=True)
        bundle_dependencies(contents / 'MacOS/jasonElectronics', frameworks)
        run('codesign', '--force', '--sign', '-', app)
        run('codesign', '--verify', '--deep', '--strict', app)

        target = dist / app.name
        previous = Path(tmp) / 'previous.app'
        if target.exists():
            target.rename(previous)
        try:
            app.rename(target)
        except OSError:
            if previous.exists():
                previous.rename(target)
            raise
        print(target)


if __name__ == '__main__':
    main()
