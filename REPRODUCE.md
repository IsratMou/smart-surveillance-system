# Reproducing this work

## What ran where

| Stage | Machine | Time | Output |
|---|---|---|---|
| Module 1 weapon export (532 videos) | RTX 4080, PyTorch 2.14.1+cu126 | 914.4 s | CSV + NPZ + manifest |
| Module 2 behaviour export | trained earlier, frozen | — | 532 × 53 CSV, hash-pinned |
| Module 3 pairing | CPU | seconds | 532 × 66 paired table |
| Module 3 fit (2 arms) | CPU | 21.8 s | out-of-fold predictions |
| Module 3 audit | CPU | 35.6 s | bootstrap, controls |
| Module 3 five-seed replication | CPU | 256.9 s, 100 fits | per-seed results |
| Parameter-free baseline | CPU | **0.02 s, 0 fits** | rule scores |
| UCA feasibility | any machine, CPU | < 1 s | annotation statistics |

Only Module 1 needs a GPU. Everything in Module 3 is CPU-only and fast.

---

## Environment

The lab used Windows with an RTX 4080 (16 GB) and PyTorch 2.14.1+cu126. For the analysis
and Module 3 code, any Python 3.10+ works:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate     Linux/macOS: source .venv/bin/activate
pip install numpy pandas scikit-learn torch --index-url https://download.pytorch.org/whl/cpu
pip install cairosvg          # only needed to regenerate figures
```

Module 1 additionally needs `ultralytics`, `opencv-python` and a CUDA build of PyTorch.

---

## Fastest check — the synthetic harnesses

These need **no real data**. They build random synthetic artifacts and exercise the guard
logic, so you can confirm the code behaves as documented in a few minutes.

```bash
python tests/_test_m3_mock.py
python tests/_test_tan_diag.py
python tests/_test_uca_feas.py
python tests/_test_seedrep_mock.py
python tests/_test_seedrep_e2e.py     # slower, ~6 minutes
```

**Their outputs are random. They are not results.** Never quote a number from a harness.

---

## The UCA feasibility study — fully reproducible from public data

This is the one study anyone can reproduce end to end without the lab machine.

```bash
mkdir -p uca_source
# download UCFCrime_Train.json from
#   https://github.com/Xuange923/Surveillance-Video-Understanding
#   folder: UCF Annotation/json/
# place it at uca_source/UCFCrime_Train.json
#
# DO NOT download UCFCrime_Test.json. It was never used.

python analysis/UCA_noise_feasibility.py
```

Verify the input before trusting the output:

| Property | Expected |
|---|---|
| Bytes | 3,091,246 |
| SHA-256 | `0df6a6e5e1e1b17b87e229edb865c9dea3e23505fd29256a894660687ff4eba2` |
| Videos | 1,165 (576 abnormal, 589 normal) |
| Intervals | 15,677 |

Expected headline output: union coverage 77.2%, Route A noise removed 22.8%, Route B 8.1%,
Route C matches 313/576 (54.3%). Compare against `analysis/UCA_feasibility_output.txt`.

---

## Regenerating the figures

```bash
pip install cairosvg
python analysis/figures/make_figures.py      # figures 1-5
python analysis/figures/make_fig04b.py       # figure 4b, presentation style
```

Both write `.svg` and `.png`. Box heights auto-centre their text, so editing a label will
not overflow a panel. The generators write into their own directory — move the outputs to
`figures/` if you want them side by side.

To render the Mermaid version, paste `figures/mermaid/fig01_system_overview.mmd` into
https://mermaid.live.

---

## Running the lab cells

The files in `src/` are **notebook cells**, not standalone scripts. Each one:

- prints a `CELL_BUILD` stamp at the start,
- writes only to a **new exclusive versioned directory**,
- refuses to run if that directory already exists,
- re-reads its own output and verifies it before finishing.

To run one, paste it into a Jupyter cell in the corresponding notebook and set `ROOT` at
the top to your project root.

**Order matters.** The Module 3 chain is:

```
M3_paired_features      -> paired table + contract
M3_verify_and_brief     -> hash verification + briefing
M3_plan_prereg          -> plan and draft pre-registration
M3_prereg_freeze        -> freeze taxonomy, labels, recipe
M3_fit_prereg           -> fit B0 and W1
M3_fit_audit            -> bootstrap, fold stability, controls
M3_closeout             -> re-verify the whole chain
M3_seedrep_prereg       -> declare seeds 42-46
M3_seedrep_fit          -> 100 fits, anchor check
M3_tan_diag             -> parameter-free baseline
```

### Rules that were followed, and should be again

- **Never "Run All".** One GPU job at a time.
- **Batch 16.** Batch 32 caused WDDM paging collapse on this machine.
- **Never overwrite** an existing run, checkpoint or feature file. Use a new version.
- **Do not re-run** a cell whose output already exists. The guards will refuse anyway.
- **Restart the kernel** after a failed cell that may have polluted globals.
- **Never** `from common import *` in a cell that defines its own paths — it clobbers them.
  This caused one recorded failure (`WEXP-GPU-01-v1`).
- The sealed test split stays sealed. No cell reads it.

### Cells that must not be run

`src/superseded_never_run/` contains four cells that were delivered but never executed and
are superseded. They are kept for provenance only:

| File | Why superseded |
|---|---|
| `M3_fusion_design_contract.py` | folded into `M3_prereg_freeze.py` |
| `M3_cell01_pairing_gate.py` | replaced by `M3_paired_features.py` |
| `M3_phaseA_readonly_preflight.py` | v1 violated constraints and was retracted |
| `M3_arch_candidates.py` | architecture candidates; the parameter-free baseline made them unnecessary |

`src/module2_behaviour/M2_uca_feasibility.py` was also never run. It is now optional: the
UCA question was answered directly from the public annotation file, and full overlap with
our 532 videos would not change the verdict.

---

## Verifying a run

Every run directory contains a manifest with SHA-256 hashes. `MANIFEST.json` in this
repository lists the hash of every shipped file:

```bash
python - <<'PY'
import json, hashlib
from pathlib import Path
m = json.loads(Path("MANIFEST.json").read_text())["files"]
bad = [k for k, v in m.items()
       if hashlib.sha256(Path(k).read_bytes()).hexdigest() != v["sha256"]]
print("mismatched:", bad or "none")
PY
```

Note on wording used throughout the docs: CSV and NPZ outputs were **hash-verified against
the contract**; the contract, audit and addendum were **loaded and cross-checked**. Earlier
notes said "4/4 hashes match", which overstated what was checked, and that phrasing was
withdrawn.
