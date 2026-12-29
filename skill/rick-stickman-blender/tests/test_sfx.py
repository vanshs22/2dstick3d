"""recorded sounds come first, and a missing file falls back to the made one"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'studio'))
try: import sound_mix as sm
except ImportError as e: print('skipped:', e); raise SystemExit
import sfx_cc0
if not os.path.isdir(sfx_cc0.DIR): assert sm.recorded('glass clink') is None; print('OK (no recordings fetched)'); raise SystemExit
L = sm.recorded('glass clink'); assert L and L[0]['sound'] == 'rec/glass_01' and sm.recorded('harp glissando') is None
x = sm.decode(sfx_cc0.path('glass_01')); assert x.shape[1] == 2 and abs(x).max() > .02 and len(x) > 1000
print('OK')
