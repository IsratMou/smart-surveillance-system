# License and redistribution — read before making this repository public

## This repository

Code, documentation and figures produced for this thesis. **No license file has been
added yet** — that is a deliberate choice, because the right license depends on your
university's policy. Ask your supervisor before choosing. Common options:

- `MIT` — permissive, simplest, allows reuse with attribution.
- `Apache-2.0` — permissive plus an explicit patent grant.
- `CC-BY-4.0` — suits documentation and figures rather than code.
- **No license** — default copyright, nobody may reuse. Fine while the repo is private.

If your university claims ownership of thesis work, you may not be able to pick a license
unilaterally. Check first.

## Third-party material — do NOT commit

| Material | Why not | What to do instead |
|---|---|---|
| **UCF-Crime videos** | Released for research use by the original authors; redistribution is not granted | Link to the official source; ship only your split *logic*, not the media |
| **Sealed test split list** | Publishing the 168 member names breaks the seal and invalidates any future evaluation | Keep it on the lab machine only |
| **UCA annotations** (`UCFCrime_Train.json`) | Derived from UCF-Crime; terms inherited and unclear | Ship `analysis/UCA_noise_feasibility.py` plus the SHA-256, and instructions to download |
| **Weapon training images** | Depends on the source of each image; many weapon-image sets are non-commercial | Keep in the private HF dataset repo; document provenance there |
| **Video Swin / CLIP weights** | Each has its own license (MIT for Swin, MIT for OpenAI CLIP) | Download at runtime; do not vendor |
| **YOLO11 (Ultralytics)** | **AGPL-3.0** — copyleft. Linking it into a distributed application can require releasing your source under AGPL | Be aware before any public or commercial release; keep weights on HF |

The AGPL point matters most. If this repository ever becomes public and includes code that
imports Ultralytics, consider whether AGPL obligations attach to your own code. For a
private academic repository this is normally not an issue, but confirm with your
supervisor before publishing.

## The UCA annotation file

The feasibility study needs `UCFCrime_Train.json`. It is **not** included. To reproduce:

1. Download from `https://github.com/Xuange923/Surveillance-Video-Understanding`,
   folder `UCF Annotation/json/`, file `UCFCrime_Train.json`.
2. **Do not download `UCFCrime_Test.json`.** It was never used in this work.
3. Place it at `uca_source/UCFCrime_Train.json` (gitignored).
4. Verify: SHA-256 must equal
   `0df6a6e5e1e1b17b87e229edb865c9dea3e23505fd29256a894660687ff4eba2`
   and the file must be 3,091,246 bytes.
5. Run `python analysis/UCA_noise_feasibility.py`.

## Before flipping the repo to public

- [ ] Supervisor has approved publication and the license choice.
- [ ] `docs/internal/` reviewed — it contains working notes and self-corrections. Useful
      for provenance, but you may prefer to keep it private.
- [ ] Lab paths (`D:\mou-129\thesis_project`) appear in 37 files. Not secret, but they
      reveal a username. Consider a find-and-replace to a neutral placeholder.
- [ ] Confirm no media, weights, or split lists were ever committed — check the **history**,
      not just the working tree: `git log --all --name-only | sort -u`.
- [ ] Confirm the Hugging Face Space and dataset are still set to private if they should be.
