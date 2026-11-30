"""Jalankan: python spice.py nama.cir (libngspice diperlukan)."""
import ctypes as C, ctypes.util, sys, os
from pathlib import Path
p=Path(sys.argv[1]).resolve()
os.chdir(p.parent)
lib=C.CDLL(ctypes.util.find_library('ngspice') or 'libngspice.so.0')
cb=C.CFUNCTYPE(C.c_int,C.c_char_p,C.c_int,C.c_void_p)
@cb
def output(msg, ident, user):
    print(msg.decode(errors='replace'),flush=True)
    return 0
lib.ngSpice_Init(output,None,None,None,None,None,None)
lib.ngSpice_Command(('source '+p.name).encode())
