"""Run with python tests/hc245_test.py /path/to/jasonElectronics."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

exe = Path(sys.argv[1]).resolve()

def session():
    process = subprocess.Popen([exe, '--mcp', '--standalone'], stdin=-1, stdout=-1,
                               text=True, env=dict(os.environ, JE_HISTORY_DIR=str(here/'history'),
                                                    JE_PARTS_DIR=str(here/'parts')))
    processes.append(process)

    def call(name, **args):
        msg = dict(jsonrpc='2.0', id=1, method='tools/call',
                   params=dict(name=name, arguments=args))
        print(json.dumps(msg), file=process.stdin, flush=True)
        result = json.loads(process.stdout.readline())['result']
        assert not result.get('isError'), result
        return json.loads(result['content'][0]['text'])
    return call

def setup(forward):
    c=session()
    c('new_design',title='74HC245 | '+('A to B' if forward else 'B to A'))
    c('add_part',type='arduino_uno',label='UNO1',x=-3500,y=0,properties={'outputs':''})
    c('add_part',type='74hc245',label='B1',x=0,y=0)
    wires=[['UNO1.'+s,'B1.pin'+str(p)] for s,p in [('5V',20),('GND',10),('D2',1),('D3',19)]]
    for i in range(8):
        r=f'R{i+1}'
        c('add_part',type='resistor',label=r,x=2200,y=i*500,properties={'resistance':'10kΩ'})
        src,dst=pair(i,forward)
        wires.extend([[f'UNO1.D{4+i}',src],[dst,r+'.pin0'],[r+'.pin1','UNO1.D12']])
    c('connect',wires=wires,views=['breadboard'])
    return c
def pair(i,forward):
    pins=[f'B1.pin{2+i}',f'B1.pin{18-i}']
    return pins if forward else pins[::-1]
def outputs(c,forward,off,data,pull):
    bits=[forward,off]+[(data>>i)&1 for i in range(8)]+[pull]
    out=', '.join(f'D{j}='+('HIGH' if b else 'LOW') for j,b in enumerate(bits,2))
    c('set_part_properties',part='UNO1',properties={'outputs':out})
def test(forward):
    c=setup(forward)
    path='A-to-B.dez' if forward else 'B-to-A.dez'
    outputs(c,forward,False,0xa5,0)
    c('save_design',path=str(here/path))
    c=session()
    c('open_design',path=str(here/path))
    names={p:g['net'] for g in c('get_design')['nets'] for p in g['pins']}
    def read(pin):return v[names[pin]]
    def bit(pin):
        x=read(pin)
        assert x<0.15 or x>4.85,(path,pin,x,data,off,pull)
        return int(x>2.5)
    results=[]
    for off in (False,True):
        for pull in (0,1):
            for data in ([0,255,85,170] if off else range(256)):
                outputs(c,forward,off,data,pull)
                result=c('simulate',seconds=.01)
                assert not result.get('warnings'),result
                v=result['netVoltages']
                assert bit('B1.pin1')==forward and bit('B1.pin19')==off
                a,b=[[pair(i,forward)[k] for i in range(8)] for k in (0,1)]
                src,dst=[sum(bit(p)<<i for i,p in enumerate(side)) for side in (a,b)]
                assert src==data and dst==(255*pull if off else data),(path,data,src,dst,off,pull,v)
                results.append([int(off),pull,src,dst,[read(p) for p in b]])
    assert len(results)==520
    print(path,len(results),'passed',flush=True)

if __name__ == '__main__':
    processes = []
    with tempfile.TemporaryDirectory() as tmp:
        here = Path(tmp)
        try:
            test(True)
            test(False)
        finally:
            for process in processes:
                process.stdin.close()
                process.wait(timeout=5)
