"""Run the Colab notebooks on a Colab GPU from the Mac's terminal, with Google's own command-line tool.

Once:   uv tool install google-colab-cli      (then `colab usage` signs in and shows the compute units left)

Run 1 (colab_train.ipynb):
        python3 sp493/model/train_on_colab.py --check           prove that checkpoints survive on Google Drive
        python3 sp493/model/train_on_colab.py [--gpu L4]        train (T4, L4, A100, ...)
Run it in a real terminal: every new Colab machine asks in the browser to use your Drive. Allow it and press Enter in the
terminal within two minutes.

The v2 model (colab_train_v2.ipynb: tone, actuality and time; README, "The v2 model"). Build its labels first:
        python3 sp493/model/v2_labels.py --tone <coded sheets>   and   SP493_MODEL=v2 python3 sp493/model/weak_labels.py
        python3 sp493/model/train_on_colab.py --v2 --connect    in a real terminal: starts a GPU machine and connects
                                                                Google Drive (allow it in the browser, press Enter)
        python3 sp493/model/train_on_colab.py --v2 --smoke      smoke test on that machine, writing only to
                                                                model_training/v2_smoke (see SMOKE_V2 below)
        python3 sp493/model/train_on_colab.py --v2              train, evaluate, score and report; at the end, or if a
                                                                step fails, gives the machine back. Rerun to resume.
--smoke and the training need no browser: they use the machine --connect left running. After new codes, rebuild the
labels and run --smoke and the training again (the bundle is rebuilt and resent every time).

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
ROOT = HERE.parents[1]
NOTEBOOK, CODE_TAR = HERE / "colab_train.ipynb", HERE / "out" / "colab_code_and_labels.tar"
BUNDLE = HERE / "out" / "colab_bundle.tar.gz"
DRIVE = "/content/drive/MyDrive/Georgetown Research/model_training"
NOTEBOOK_V2, BUNDLE_V2, SESSION_V2 = HERE / "colab_train_v2.ipynb", HERE / "out" / "colab_v2.tar.gz", "v2"
ENCODER_HERE = ROOT / "training_data_12.12" / "model_training" / "checkpoints" / "encoder_pretrained.pt"  # gitignored

TRAIN = '''
import time, traceback
try:
    {prelude}
    for cell in {cells!r}:
        exec(compile(cell, "{name}", "exec"), globals())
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

# v2 smoke test: the notebook's own setup cells, but with v2's Drive folder moved to model_training/v2_smoke, so the
# real v2 folder is never touched. Then (1) the whole v2 pipeline with the tiny smoke model (README, "Smoke test"),
# every checkpoint and result going to Drive through the notebook's links; (2) a rerun that must skip the finished
# stage; (3) the real-size model, from run 1's encoder on the GPU: 20 steps of stage 1 saved to Drive, then a run to
# 40 steps that must resume from that checkpoint at step 20; (4) the checkpoints read back from Drive. The machine is
# left running for the training. --v2 deletes v2_smoke when it starts.
SMOKE_V2 = '''
import functools, subprocess, sys, time
t0 = time.time()
for cell in {cells!r}:
    exec(compile(cell, "colab_train_v2.ipynb", "exec"), globals())
assert DRIVE.endswith("/v2_smoke"), DRIVE

def out(args, log):
    """Run a command like the notebook's run(), and also return what it printed."""
    p = subprocess.run([sys.executable, "-u", *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(p.stdout, end="")
    open(f"{{DRIVE}}/logs/{{log}}", "a").write(p.stdout)
    if p.returncode:
        raise RuntimeError(f"{{' '.join(args)}} failed")
    return p.stdout

print("\\n>>> 1. the whole v2 pipeline with the tiny smoke model", flush=True)
os.makedirs(f"{{OUT}}/v2/human_labels_smoke", exist_ok=True)
shutil.copy(f"{{OUT}}/v2/human_labels/human_labels.csv", f"{{OUT}}/v2/human_labels_smoke/human_labels.csv")
for cmd in ("pretrain.py --smoke --fresh", "finetune.py --stage weak --smoke --fresh",
            "finetune.py --stage human --smoke --fresh", "evaluate.py --smoke", "score_corpus.py --smoke",
            "tone_time.py --smoke"):
    print(f"\\n>>> {{cmd}}", flush=True)
    run(f"sp493/model/{{cmd}}", "smoke.log")

print("\\n>>> 2. a rerun must skip the finished stage", flush=True)
assert "already finished" in out(["sp493/model/finetune.py", "--stage", "weak", "--smoke"], "smoke.log")

print("\\n>>> 3. the real-size model on the GPU: 20 steps saved to Drive, then resumed to 40", flush=True)
REAL = ("import functools, sys; sys.path.insert(0, 'sp493/model'); import config; "
        "config.FinetuneConfig = functools.partial(config.FinetuneConfig, weak_steps={{}}); "
        "sys.argv = ['finetune.py', '--stage', 'weak']; import finetune; finetune.main()")
out(["-c", REAL.format(20)], "smoke_real.log")
assert "resumed at step 20" in out(["-c", REAL.format(40)], "smoke_real.log"), "stage 1 did not resume from Drive"

print("\\n>>> 4. read the checkpoints back from Drive", flush=True)
sys.path.insert(0, "sp493/model")
import checkpoint as ck
from pathlib import Path
st = ck.load(Path(f"{{DRIVE}}/checkpoints/stage1_latest.pt"))
assert st is not None and st["step"] == 40 and "time" in st["labels"], "the real-size checkpoint on Drive is wrong"
assert ck.load(Path(f"{{DRIVE}}/checkpoints/stage1.pt")) is not None
assert os.path.realpath(f"{{OUT}}/v2/checkpoints") == os.path.realpath(f"{{DRIVE}}/checkpoints")
for root, _, files in sorted(os.walk(DRIVE)):
    for name in sorted(files):
        print(f"  {{os.path.relpath(os.path.join(root, name), DRIVE):45s}} {{os.path.getsize(os.path.join(root, name)) / 1e6:8.1f}} MB")
print(f"\\nSMOKE PASSED in {{(time.time() - t0) / 60:.0f}} min: v2's setup, the whole pipeline, and a real-size "
      "checkpoint saved to Drive and resumed from it. The machine stays on for the training.", flush=True)
'''

# Before training v2: drop the smoke test's folder, so model_training holds only real runs.
V2_PRELUDE = ("import shutil; shutil.rmtree('/content/drive/MyDrive/Georgetown Research/model_training/v2_smoke', "
              "ignore_errors=True)")


def colab(*args):
    subprocess.run(["colab", *args], check=True)


def start(session, gpu=None):
    if subprocess.run(["colab", "status", "-s", session], capture_output=True).returncode:
        colab("new", "-s", session, *(["--gpu", gpu] if gpu else []))
    colab("drivemount", "-s", session)


def ssh(session, command, **kw):
    return subprocess.run(["colab", "ssh", "-s", session, "--", command], **kw)


def connected(session):
    """True if the session is running and has Google Drive mounted (so no browser step is needed)."""
    return (not subprocess.run(["colab", "status", "-s", session], capture_output=True).returncode
            and not ssh(session, "test -d /content/drive/MyDrive", stdin=subprocess.DEVNULL,
                        capture_output=True).returncode)


def execute(session, code):
    with tempfile.NamedTemporaryFile("w", suffix=".py", encoding="utf-8") as f:
        f.write(code)
        f.flush()
        subprocess.run(["caffeinate", "-i", "colab", "exec", "-s", session, "-f", f.name, "--timeout", "0"], check=True)


def send_bundle(session, bundle=BUNDLE):
    digest = hashlib.sha256(bundle.read_bytes()).hexdigest()
    there, temp = f"'{DRIVE}/{bundle.name}'", f"/content/{bundle.name}"
    if digest in ssh(session, f"sha256sum {there}", stdin=subprocess.DEVNULL, capture_output=True, text=True).stdout:
        return print(f"{bundle.name} is already on Drive")
    print(f"copying {bundle.name} to Drive ...", flush=True)
    with open(bundle, "rb") as f:
        ssh(session, f"cat > {temp} && echo '{digest}  {temp}' | sha256sum -c && mkdir -p '{DRIVE}' "
                     f"&& cp {temp} {there}", stdin=f, check=True)


def check():
    subprocess.run([sys.executable, HERE / "pack_for_colab.py", "--no-windows"], check=True, stdout=subprocess.DEVNULL)
    for name, code in (("check-1", CHECK_SAVE), ("check-2", CHECK_LOAD)):
        try:
            start(name)
            colab("upload", "-s", name, str(CODE_TAR), "content/colab_code_and_labels.tar")
            execute(name, code.format(drive=DRIVE))
        finally:
            subprocess.run(["colab", "stop", "-s", name])


def code_cells(notebook):
    nb = json.loads(notebook.read_text(encoding="utf-8"))
    return ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]


def train(gpu):
    start("train", gpu)
    send_bundle("train")
    execute("train", TRAIN.format(prelude="pass", cells=code_cells(NOTEBOOK), name=NOTEBOOK.name))


def connect_v2(gpu):
    """The one step that needs a person: a GPU machine, Drive connected through the browser, and run 1's encoder
    copied here once (pack_for_colab.py --v2 records which encoder the labels were built for)."""
    start(SESSION_V2, gpu)
    if not ENCODER_HERE.exists():
        print("copying run 1's pretrained encoder from Drive to this Mac (once) ...", flush=True)
        there = f"'{DRIVE}/checkpoints/{ENCODER_HERE.name}'"
        remote = ssh(SESSION_V2, f"sha256sum {there}", stdin=subprocess.DEVNULL, capture_output=True, text=True)
        if remote.returncode:
            sys.exit(f"{there} is not on Drive: {remote.stderr.strip()}")
        ENCODER_HERE.parent.mkdir(parents=True, exist_ok=True)
        part, want = ENCODER_HERE.with_suffix(".part"), remote.stdout.split()[0]
        with open(part, "wb") as f:
            ssh(SESSION_V2, f"cat {there}", stdin=subprocess.DEVNULL, stdout=f, check=True)
        if hashlib.sha256(part.read_bytes()).hexdigest() != want:        # the ssh stream mangled it: try the file API
            part.unlink()
            colab("download", "-s", SESSION_V2, f"{DRIVE}/checkpoints/{ENCODER_HERE.name}", str(part))
        if hashlib.sha256(part.read_bytes()).hexdigest() != want:
            part.unlink()
            sys.exit("the encoder copy is damaged: run --connect again")
        part.replace(ENCODER_HERE)
    print(f"\nconnected: session '{SESSION_V2}' has a GPU and Google Drive. Next: --v2 --smoke, then --v2")


def ready_v2():
    if not connected(SESSION_V2):
        sys.exit(f"no Colab machine with Drive connected: run `python3 {Path(__file__).relative_to(ROOT)} --v2 "
                 "--connect` in a real terminal first (it asks in the browser to use your Drive)")
    subprocess.run([sys.executable, HERE / "pack_for_colab.py", "--v2", "--no-encoder"], check=True)
    send_bundle(SESSION_V2, BUNDLE_V2)


def smoke_v2():
    ready_v2()
    cells = code_cells(NOTEBOOK_V2)
    old = "DRIVE = f'{BASE}/v2'"
    assert sum(old in c for c in cells) == 1, f"colab_train_v2.ipynb changed: no single line {old!r} to redirect"
    cells = [c.replace(old, "DRIVE = f'{BASE}/v2_smoke'") for c in cells[:3]]   # setup cells 1-3 only
    execute(SESSION_V2, SMOKE_V2.format(cells=cells))


def train_v2():
    ready_v2()
    execute(SESSION_V2, TRAIN.format(prelude=V2_PRELUDE, cells=code_cells(NOTEBOOK_V2), name=NOTEBOOK_V2.name))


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


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gpu", default="T4")
    ap.add_argument("--check", action="store_true", help="run 1: prove that checkpoints survive on Drive")
    ap.add_argument("--v2", action="store_true", help="the v2 model (colab_train_v2.ipynb)")
    ap.add_argument("--connect", action="store_true", help="with --v2: start the machine and connect Drive")
    ap.add_argument("--smoke", action="store_true", help="with --v2: smoke test into model_training/v2_smoke")
    a = ap.parse_args()
    if (a.connect or a.smoke) and not a.v2:
        ap.error("--connect and --smoke go with --v2")
    try:
        if a.v2:
            connect_v2(a.gpu) if a.connect else smoke_v2() if a.smoke else train_v2()
        else:
            check() if a.check else train(a.gpu)
    except subprocess.CalledProcessError as e:
        sys.exit(f"stopped: `{' '.join(map(str, e.cmd))}` failed")
