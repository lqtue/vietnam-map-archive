# How neighbouring Tonkin 1950 sheets meet on the ground (Tue's hand-edited masks in annotations-live/).
# The general tool is scripts/series/seams.py; this runs it on this series' lattice.json.
import subprocess, sys
H = __file__.rsplit('/', 1)[0]
sys.exit(subprocess.call([sys.executable, f'{H}/../../scripts/series/seams.py', f'{H}/annotations-live', f'{H}/lattice.json', *sys.argv[1:]]))
