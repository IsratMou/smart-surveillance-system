# How to push today's work — step by step

Three destinations, three different jobs. Do them in this order.

| Destination | What goes there | What does NOT |
|---|---|---|
| **GitHub** `IsratMou/smart-surveillance-system` | code, docs, figures | data, weights, split lists |
| **HF Space** `MOUcat/weapon-detection-thesis-model` | the Module 1 demo app + weights | thesis docs, other modules |
| **HF Dataset** `MOUcat/weapon-detection-thesis-dataset` | weapon training images | UCF-Crime videos, sealed test |

---

## Step 0 — check what is already in the repo

Before adding anything, look at what Module 1 left behind, so you extend rather than
duplicate.

```bash
git clone https://github.com/IsratMou/smart-surveillance-system.git
cd smart-surveillance-system
git log --oneline -10
ls -la
```

If Module 1 code already sits at the root or in a folder, **keep it where it is**. Put the
new material alongside it. Do not move existing files — that breaks links in your own
notes and makes the diff unreadable.

---

## Step 1 — copy the bundle in

Copy the contents of `repo_bundle/` into the repository root. On Windows:

```powershell
# from the repo root, with the bundle downloaded to your Downloads folder
xcopy /E /I /Y "%USERPROFILE%\Downloads\repo_bundle\*" .
```

Or with Git Bash:

```bash
cp -r ~/Downloads/repo_bundle/. .
```

This adds `docs/`, `src/`, `analysis/`, `tests/`, `figures/`, `README.md`,
`REPRODUCE.md`, `LICENSE_NOTE.md`, `.gitignore`, `MANIFEST.json`.

**If the repo already has a README**, do not blind-overwrite it. Open both and merge:
keep your existing setup instructions, add the new results table and figure links.

---

## Step 2 — verify nothing dangerous is staged

This is the step people skip and regret.

```bash
git add -A
git status --short

# these four commands must all return NOTHING
git diff --cached --name-only | grep -Ei '\.(mp4|avi|mkv|mov|pt|pth|npz|npy|pkl)$'
git diff --cached --name-only | grep -Ei 'test_001|Anomaly_Test|sealed'
git diff --cached --name-only | grep -Ei 'UCFCrime_.*\.json'
git diff --cached --name-only | grep -Ei '^(raw|runs|artifacts)/'
```

If any of them prints a filename, **stop**:

```bash
git restore --staged <that-file>
```

then add a matching line to `.gitignore` and re-check.

Also confirm the total size is sane — this bundle is about 3.8 MB:

```bash
git diff --cached --stat | tail -1
```

If it says hundreds of megabytes, something large slipped in.

---

## Step 3 — commit in logical pieces

One giant commit is hard to review. Five small ones tell the story:

```bash
git reset                       # unstage everything, then add piece by piece

git add .gitignore LICENSE_NOTE.md
git commit -m "Add gitignore and licensing notes; exclude data, weights and sealed split"

git add src/
git commit -m "Add Module 2 and Module 3 cells: pairing, pre-registration, fit, audit, closeout, replication"

git add docs/
git commit -m "Add Module 3 findings: five-seed replication, parameter-free baseline, UCA feasibility"

git add figures/ analysis/
git commit -m "Add architecture figures (SVG/PNG/Mermaid) and UCA feasibility analysis"

git add tests/ README.md REPRODUCE.md MANIFEST.json
git commit -m "Add synthetic test harnesses, project README and file manifest"

git push origin main
```

Change `main` to `master` if that is your default branch (`git branch --show-current`).

---

## Step 4 — tag the state

So you can always point your supervisor at exactly this version:

```bash
git tag -a v0.3-experiments-complete -m "Experimental phase complete: M2 closed, M3 closed, replication and parameter-free baseline done, UCA rejected"
git push origin v0.3-experiments-complete
```

---

## Step 5 — Hugging Face Space (Module 1 demo)

The Space is a **demo app**, not a document store. Only touch it if the app itself changed.
If Module 1 is unchanged since you last pushed, **leave the Space alone**.

If you do want to refresh it:

```bash
pip install -U huggingface_hub
huggingface-cli login          # paste a WRITE token from hf.co/settings/tokens

git clone https://huggingface.co/spaces/MOUcat/weapon-detection-thesis-model
cd weapon-detection-thesis-model
# update app.py / requirements.txt / README.md as needed
git add -A
git commit -m "Refresh demo; link to thesis repository and report"
git push
```

**A useful small addition:** put the honest caveat in the Space's `README.md` card, so
anyone who opens the demo sees it:

```yaml
---
title: Weapon Detection — Thesis Module 1
emoji: 🔍
colorFrom: yellow
colorTo: red
sdk: gradio
app_file: app.py
pinned: false
license: other
---

Validation mAP50 0.9152 on weapon photographs.

**Known limitation:** this detector does not transfer to CCTV footage. Applied to 532
UCF-Crime videos it flagged a weapon in every video, including all 38 normal videos, and
its alignment with the normal/abnormal label was near chance (AUC 0.5622). This is a
documented cross-domain transfer failure, not a deployment-ready system.

Thesis repository: https://github.com/IsratMou/smart-surveillance-system
```

That last paragraph protects you. A demo without it looks like a working weapon detector.

---

## Step 6 — Hugging Face Dataset

**Do not add UCF-Crime videos here.** The dataset repo is for your *weapon training images*
only. UCF-Crime has its own distribution terms, and the sealed test split must never be
uploaded anywhere.

If the weapon images are unchanged, **do nothing**. If you add images:

```bash
git clone https://huggingface.co/datasets/MOUcat/weapon-detection-thesis-dataset
cd weapon-detection-thesis-dataset
# add images, then
git add -A && git commit -m "Add weapon training images (batch 2)" && git push
```

Add a dataset card noting provenance and licence per source. If you cannot state where an
image came from, do not upload it.

---

## What NOT to do

- **Do not** upload the 660 KB master context to the HF Space. It is an internal working
  document, not app content.
- **Do not** commit `uca_source/UCFCrime_Train.json`. Ship the script and the hash.
- **Do not** `git push --force`. If history already contains a large file, ask before
  rewriting — force-pushing a shared repo can destroy work.
- **Do not** make the repo public until you have read `LICENSE_NOTE.md`. Ultralytics YOLO
  is AGPL-3.0, which has consequences for public distribution.
- **Do not** delete the old Module 1 files to "clean up". Extend, do not replace.

---

## If you already committed something large by mistake

Removing it from the working tree is not enough — it stays in history.

```bash
# see what is big in history
git rev-list --objects --all \
  | git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' \
  | awk '$1=="blob" && $3>1000000 {print $3, $4}' | sort -rn | head
```

If a video or weight file is in there, the clean fix is `git filter-repo` (or BFG). That
rewrites history, so **back up the repo first** and only do it on a private repo nobody
else has cloned. Ask if you want the exact commands.

---

## Quick sanity check after pushing

Open the GitHub page and confirm:

- [ ] README shows the results table and the overview figure renders
- [ ] `figures/` has both `.svg` and `.png`
- [ ] No `.mp4`, `.pt`, `.npz` anywhere in the file browser
- [ ] `docs/01_SUPERVISOR_STATUS_REPORT_v3.md` opens and reads correctly
- [ ] The tag `v0.3-experiments-complete` appears under Releases/Tags
- [ ] Repo is still **Private**
