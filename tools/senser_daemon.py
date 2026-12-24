# Senser session with terminal (shell) support. Read-only memory ops + terminal.
import sys, time, json, socket, os, io, hashlib, traceback
sys.path.insert(0, sys.argv[1]); SOCK=sys.argv[2]
import usb.core
from pmca.usb.driver.generic.libusb import UsbBackend
from pmca.usb.driver.generic import GenericUsbDriver
from pmca.usb.sony import SonySenserAuthDevice, SonySenserDevice, SonySenserCamera
def log(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
def find(*p):
    for d in usb.core.find(find_all=True, idVendor=0x054c):
        if d.idProduct in p: return d
def opendrv(d):
    b = UsbBackend(d); b.reset(); return GenericUsbDriver(b)
s = find(0x02a9, 0x0336)
if not s:
    d = find(0x02f9)
    if not d: log('no camera'); sys.exit(2)
    a = SonySenserAuthDevice(opendrv(d)); a.start(); a.authenticate(); log('switch auth OK'); del a,d
    t=time.time()
    while time.time()-t<60:
        time.sleep(.1); s=find(0x02a9,0x0336)
        if s and os.access('/dev/bus/usb/%03d/%03d'%(s.bus,s.address),os.W_OK): break
        s=None
    if not s: log('service device did not appear'); sys.exit(3)
log('service device',hex(s.idProduct))
drv=opendrv(s); a=SonySenserAuthDevice(drv); a.start(); a.authenticate(); log('service auth OK')
dev=SonySenserDevice(drv); cam=SonySenserCamera(dev)
term_on=False
def read_until_quiet(quiet=1.2, maxt=30):
    buf=b''; last=time.time()
    while time.time()-last<quiet and time.time()-last<maxt:
        d=dev.readTerminal()
        if d: buf+=d; last=time.time()
        else: time.sleep(0.03)
    return buf
def op_mem(r,f): cam.readMemory(r['base'],r['size'],f)
def op_hasp(r,f): f.write(cam.readHasp())
def op_termon(r,f):
    global term_on
    cam.setTerminalEnable(False); cam.setTerminalEnable(True); term_on=True
    f.write(read_until_quiet(1.5))
def op_termoff(r,f):
    global term_on
    cam.setTerminalEnable(False); term_on=False
def op_cmd(r,f):
    dev.writeTerminal((r['line']+'\n').encode('latin1'))
    f.write(read_until_quiet(r.get('quiet',1.5), r.get('maxt',60)))
def op_send(r,f):
    # raw bytes (hex), no newline; for interactive prompts
    dev.writeTerminal(bytes.fromhex(r['hex'])); f.write(read_until_quiet(r.get('quiet',1.5)))
OPS=dict(mem=op_mem,hasp=op_hasp,termon=op_termon,termoff=op_termoff,cmd=op_cmd,send=op_send)
if os.path.exists(SOCK): os.unlink(SOCK)
srv=socket.socket(socket.AF_UNIX); srv.bind(SOCK); srv.listen(1); log('ready')
while True:
    c,_=srv.accept(); r=json.loads(c.makefile().readline())
    if r['op']=='quit':
        try:
            if term_on: cam.setTerminalEnable(False)
        except: pass
        a.stop(); c.sendall(b'{"ok":true}\n'); c.close(); log('stopped'); break
    t=time.time()
    try:
        out=r.get('out'); f=open(out,'wb') if out else io.BytesIO()
        OPS[r['op']](r,f)
        if out: f.close(); b=open(out,'rb').read()
        else: b=f.getvalue()
        res=dict(ok=True,size=len(b),sha256=hashlib.sha256(b).hexdigest(),secs=round(time.time()-t,2))
        if not out: res['text']=b.decode('latin1')
    except Exception as e:
        res=dict(ok=False,err=type(e).__name__+': '+str(e),secs=round(time.time()-t,2))
    log({k:r[k] for k in r if k!='out'}, {k:res[k] for k in res if k!='text'})
    c.sendall((json.dumps(res)+'\n').encode()); c.close()
