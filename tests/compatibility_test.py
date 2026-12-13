"""Round-trip .dez and .dezpart files through two independent MCP processes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from contextlib import contextmanager


@contextmanager
def editor(binary, folder):
    env = os.environ.copy()
    for prefix in ('JE', 'DE'):
        for name in ('HISTORY', 'PARTS', 'LIVE'):
            env[f'{prefix}_{name}_DIR'] = str(folder / name)
    with subprocess.Popen([binary, '--mcp', '--standalone'], env=env,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as proc:
        def call(name, **args):
            request = dict(jsonrpc='2.0', id=1, method='tools/call',
                           params=dict(name=name, arguments=args))
            print(json.dumps(request), file=proc.stdin, flush=True)
            result = json.loads(proc.stdout.readline())['result']
            assert not result.get('isError'), result
            return json.loads(result['content'][0]['text'])
        try:
            yield call
        finally:
            proc.stdin.close()
            proc.wait(timeout=10)


def roundtrip(new, original, root):
    block = ('[JECHIP]\ntitle = JE Chip\ncategory = Logic\npackage = DIP-8\n'
             'pins = A B C D E F G H\nsim = logic\nsimParams = NAND 1,2>3\n')
    for i, binary in enumerate((original, new, original)):
        here = root / str(i)
        here.mkdir()
        with editor(binary, here) as call:
            if i == 0:
                call('new_design', title='Compatibility')
                call('import_part_model', block=block)
                call('add_part', type='jechip', label='U1', x=0, y=0)
                call('add_part', type='resistor', label='R1', x=1600, y=0)
                call('connect', from_part='U1', from_pin='A', to_part='R1', to_pin='pin0', views=['breadboard'])
            else:
                call('open_design', path=str(previous / 'board.dez'))
                call('import_part_model', overwrite=True, path=str(previous / 'chip.dezpart'))
            call('save_design', path=str(here / 'board.dez'))
            call('export_part_model', type='jechip', path=str(here / 'chip.dezpart'))
            board = json.loads((here / 'board.dez').read_text())
            part = json.loads((here / 'chip.dezpart').read_text())
            assert (board['format'], board['version']) == ('designElectronics', 3)
            assert (part['format'], part['version']) == ('designElectronics-part', 2)
            if binary == new:
                assert board['app'] == 'jasonElectronics 0.1.0'
            nets = [sorted(n['pins']) for n in call('get_design')['nets']]
            assert ['R1.pin0', 'U1.A'] in nets, nets
            state = (part['meta']['id'], part['part'], board['parts'], sorted(nets))
            if i:
                assert state == baseline, binary
            else:
                baseline = state
            previous = here
    print('DEZ and DEZPART round trip passed')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        roundtrip(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else sys.argv[1], Path(tmp))
