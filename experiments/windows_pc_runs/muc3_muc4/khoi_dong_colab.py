from pathlib import Path
import subprocess,sys,zipfile
q=Path('/content/muc3_muc4')
q.mkdir(exist_ok=True)
with zipfile.ZipFile('/content/muc3_muc4.zip') as bundle:
    assert all('/' not in n and '\\' not in n for n in bundle.namelist())
    bundle.extractall(q)
with (q/'chay.log').open('w') as f:
    p=subprocess.Popen([sys.executable,'-B','-u','chay.py'],cwd=q,stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
print('START',p.pid)

