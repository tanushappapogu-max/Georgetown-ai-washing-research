"""Run colab_train.ipynb on a Colab GPU from the Mac's terminal, with Google's own command-line tool.

Once:   uv tool install google-colab-cli      (then `colab usage` signs in and shows the compute units left)
Usage:  python3 sp493/model/train_on_colab.py --check           prove that checkpoints survive on Google Drive
        python3 sp493/model/train_on_colab.py [--gpu L4]        train (T4, L4, A100, ...)
Run it in a real terminal: every new Colab machine asks in the browser to use your Drive. Allow it and press Enter in the
terminal within two minutes.

Training    Copies out/colab_bundle.tar.gz to Drive, unless the same file is already there (after changing code or labels,
            rebuild it with pack_for_colab.py). Then the whole notebook is sent as a single command, so once it has started it runs on Colab even if the Mac sleeps
            or goes offline. Checkpoints, logs and results go to Drive > Georgetown Research > model_training. At the end,
            or if a step fails, it waits until everything has reached Drive and then gives the GPU back, so a finished
            run cannot keep using up compute units. Run the same command again to resume.
--check     On a CPU (nearly free): saves a checkpoint as big as a real one to Drive twice, through the same code as
            training, kills the machine without any clean-up, starts a new one, and loads the checkpoint there.
"""
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
NOTEBOOK, CODE_TAR = HERE / "colab_train.ipynb", HERE / "out" / "colab_code_and_labels.tar"
BUNDLE = HERE / "out" / "colab_bundle.tar.gz"
DRIVE = "/content/drive/MyDrive/Georgetown Research/model_training"

TRAIN = '''
import time, traceback
try:
    for cell in {cells!r}:
        exec(compile(cell, "colab_train.ipynb", "exec"), globals())
except BaseException:
    traceback.print_exc()
    print("STOPPED. Everything saved so far is on Drive: fix the problem above and run the same command again.", flush=True)
finally:
    from google.colab import drive, runtime
    drive.flush_and_unmount()
    print("Everything is on Drive. Giving the machine back.", flush=True)
    time.sleep(10)                                # let these messages reach the Mac first
    runtime.unassign()
'''

CHECK = '''
import os, shutil, sys, tarfile, time
DRIVE = {drive!r}
assert os.path.isdir(os.path.dirname(DRIVE)), "Colab cannot see Georgetown Research: add a shortcut to it in My Drive"
folder = DRIVE + "/cli_check"
os.makedirs(folder, exist_ok=True)
tarfile.open("/content/colab_code_and_labels.tar").extractall("/content/check", filter="data")
sys.path.insert(0, "/content/check/sp493/model")
import torch, checkpoint
from pathlib import Path
path = Path(folder) / "latest.pt"
'''

CHECK_SAVE = CHECK + '''
print(f"{{shutil.disk_usage('/content/drive').free / 1e9:.0f}} GB free on Drive")
torch.manual_seed(0)
for step in (1, 2):
    t = time.time()
    checkpoint.save({{"step": step, "weights": torch.randn(3, 20_400_000) + step}}, path)
    print(f"saved step {{step}} ({{path.stat().st_size / 1e6:.0f}} MB) in {{time.time() - t:.0f}}s", flush=True)
for _ in range(9):                               # training carries on for minutes between checkpoints; so wait, saying so
    time.sleep(10)
    print(".", end="", flush=True)
print(" now the machine gets killed")
'''

CHECK_LOAD = CHECK + '''
st = checkpoint.load(path)
torch.manual_seed(0)
want = [torch.randn(3, 20_400_000) + s for s in (1, 2)]
assert st is not None and st["step"] == 2 and torch.equal(st["weights"], want[1]), "the checkpoint did not survive"
prev = torch.load(path.with_name("latest_prev.pt"), weights_only=False)
assert prev["step"] == 1 and torch.equal(prev["weights"], want[0]), "the backup did not survive"
shutil.rmtree(folder)
from google.colab import drive
drive.flush_and_unmount()
print("PASSED: a new machine loaded the checkpoint and its backup from Drive, identical to what the dead one saved")
'''


def colab(*args):
    subprocess.run(["colab", *args], check=True)


def start(session, gpu=None):
    if subprocess.run(["colab", "status", "-s", session], capture_output=True).returncode:
        colab("new", "-s", session, *(["--gpu", gpu] if gpu else []))
    colab("drivemount", "-s", session)


def execute(session, code):
    with tempfile.NamedTemporaryFile("w", suffix=".py", encoding="utf-8") as f:
        f.write(code)
        f.flush()
        subprocess.run(["caffeinate", "-i", "colab", "exec", "-s", session, "-f", f.name, "--timeout", "0"], check=True)


def send_bundle(session):
    digest = hashlib.sha256(BUNDLE.read_bytes()).hexdigest()
    there, temp = f"'{DRIVE}/{BUNDLE.name}'", f"/content/{BUNDLE.name}"
    ssh = ["colab", "ssh", "-s", session, "--"]
    if digest in subprocess.run([*ssh, f"sha256sum {there}"], stdin=subprocess.DEVNULL, capture_output=True,
                                text=True).stdout:
        return print("the bundle is already on Drive")
    print("copying the bundle to Drive ...", flush=True)
    with open(BUNDLE, "rb") as f:
        subprocess.run([*ssh, f"cat > {temp} && echo '{digest}  {temp}' | sha256sum -c && mkdir -p '{DRIVE}' "
                              f"&& cp {temp} {there}"], stdin=f, check=True)


def check():
    subprocess.run([sys.executable, HERE / "pack_for_colab.py", "--no-windows"], check=True, stdout=subprocess.DEVNULL)
    for name, code in (("check-1", CHECK_SAVE), ("check-2", CHECK_LOAD)):
        try:
            start(name)
            colab("upload", "-s", name, str(CODE_TAR), "content/colab_code_and_labels.tar")
            execute(name, code.format(drive=DRIVE))
        finally:
            subprocess.run(["colab", "stop", "-s", name])


def train(gpu):
    nb = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
    start("train", gpu)
    send_bundle("train")
    execute("train", TRAIN.format(cells=cells))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gpu", default="T4")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    try:
        check() if a.check else train(a.gpu)
    except subprocess.CalledProcessError as e:
        sys.exit(f"stopped: `{' '.join(map(str, e.cmd))}` failed")
