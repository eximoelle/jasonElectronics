"""Stage, relocate and ad hoc sign the local macOS application."""
from pathlib import Path
import shutil
import subprocess
import tempfile


def run(*args):
    subprocess.run(args, check=True)


SYSTEM = ('/usr/lib/', '/System/Library/')
LOCAL = '@executable_path/../Frameworks/'


def dependencies(binary):
    lines = subprocess.check_output(['otool', '-L', binary], text=True).splitlines()
    # The first entry of a dylib is its own LC_ID_DYLIB.
    start = 2 if binary.suffix == '.dylib' else 1
    return [line.strip().split(' (')[0] for line in lines[start:]]


def resolve(link, source):
    if link.startswith('@rpath/'):
        name = link[len('@rpath/'):]
        candidates = [source.parent / name, Path('/opt/homebrew/lib') / name]
    elif link.startswith('@loader_path/'):
        candidates = [source.parent / link[len('@loader_path/'):]]
    elif link.startswith('/opt/homebrew/'):
        candidates = [Path(link)]
    else:
        raise ValueError(f'Unsupported dependency {link} in {source}')
    for path in candidates:
        if path.is_file():
            return path
    raise FileNotFoundError(f'Cannot bundle {link} from {source}')


def bundle_dependencies(binary, frameworks, source, sources):
    options = []
    library = binary.parent == frameworks
    if library:
        options.extend(['-id', '@loader_path/' + binary.name])

    for original in dependencies(binary):
        if original.startswith(SYSTEM):
            continue
        path = resolve(original, source)
        target = frameworks / path.name
        if target not in sources:
            sources[target] = path.resolve()
            shutil.copyfile(path, target)
            bundle_dependencies(target, frameworks, path, sources)
        elif sources[target] != path.resolve():
            raise ValueError(f'Conflicting libraries: {sources[target]} and {path}')
        options.extend(['-change', original, LOCAL + target.name])

    if options:
        run('install_name_tool', *options, binary)
    if library:
        run('codesign', '--force', '--sign', '-', binary)


def verify_bundle(app):
    contents = app / 'Contents'
    frameworks = contents / 'Frameworks'
    for binary in [contents / 'MacOS/jasonElectronics', *frameworks.iterdir()]:
        run('lipo', '-verify_arch', 'arm64', binary)
        for link in dependencies(binary):
            if link.startswith(SYSTEM):
                continue
            target = frameworks / Path(link).name
            if link != LOCAL + target.name or not target.is_file() or target.is_symlink():
                raise ValueError(f'External or missing dependency {link} in {binary}')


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
        exe = contents / 'MacOS/jasonElectronics'
        bundle_dependencies(exe, frameworks, exe, {})
        verify_bundle(app)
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
