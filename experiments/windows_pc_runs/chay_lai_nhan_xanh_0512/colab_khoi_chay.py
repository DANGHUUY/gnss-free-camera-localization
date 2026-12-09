# Chay tren Colab: khoi chay nen script co san trong /content (ghep hoac nghieng, tuy tep nao da tai len).
import os, subprocess, sys
s = "colab_ghep.py" if os.path.exists("/content/colab_ghep.py") else "colab_nghieng.py"
env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
log = open("/content/run.log", "w")
p = subprocess.Popen([sys.executable, "-u", "/content/" + s], stdout=log, stderr=subprocess.STDOUT, cwd="/content", env=env, start_new_session=True)
import time, numpy, scipy, cv2
time.sleep(20)
print("STARTED", s, p.pid, "poll", p.poll(), "numpy", numpy.__version__, "scipy", scipy.__version__, "cv2", cv2.__version__)
print(open("/content/run.log").read()[-1500:])
