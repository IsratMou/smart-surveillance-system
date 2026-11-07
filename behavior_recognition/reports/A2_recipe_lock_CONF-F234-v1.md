# A2 Recipe-Lock Record — CONF-F234-v1

**Decision date:** 2026-11-05  
**Decision:** A2 is adopted as the thesis recipe for the single final official-test scoring.  
**Approval:** Explicit user approval given in this chat before any official-test scoring.  
**Status:** Recipe locked; official test remains sealed and has not been scored.

## 1. Selected recipe

- **Arm:** A2 — reduced Video Swin backbone learning rate.
- **Backbone:** `swin3d_t`, Kinetics-400 pretrained checkpoint `swin3d_t-7615ae03.pth`; fresh 14-way head.
- **Trainable parameters:** all 27,861,236.
- **Backbone learning rate:** `3e-5`.
- **Label smoothing:** `0.00`.
- **All other settings:** unchanged from the locked D2 recipe: AdamW; head LR `1e-3`; weight decay `0.05`; cosine schedule with 3 warm-up epochs; batch size 4; bf16; 50-epoch cap; patience 10.

This is a recipe-selection record. It does not authorise retraining, retuning, changing the protocol, or running more than one official-test scoring.

## 2. Pre-declared selection rule

The choice follows **CONF-F234-v1**, declared before the confirmation runs. An arm is confirmed only if its mean macro-F1 difference from the fold-matched D2 baseline is at least **+0.020** and it wins on at least **2 of 3 folds**.

- Protocol SHA-256: `f699905b9b2de269c4f16a8cd2cadc4588537bd352c558d065dc90bfcec63c16`
- T39 confirmation-summary file: `reports/t39_v1_confirmation_summary_output.txt`
- T39 summary SHA-256: `686922a9b546557c35b05db7154d28b17aec5189fab24e07fbd123bddc6d5e76`

## 3. Observed validation result

| Fold | A2 macro-F1 | D2 baseline macro-F1 | Delta | Correct videos (A2 / D2) |
|---|---:|---:|---:|---:|
| 2 | 0.434640 | 0.354167 | +0.080473 | 24 / 20 |
| 3 | 0.303571 | 0.343032 | −0.039460 | 18 / 19 |
| 4 | 0.325113 | 0.246887 | +0.078226 | 20 / 14 |
| **Mean** | **0.354441** | **0.314695** | **+0.039746** | — |

A2 exceeded the +0.020 threshold by **+0.019746** and won on **2/3 folds**. It therefore met the pre-declared confirmation rule on validation.

## 4. Required caveats

1. **Fold 3 is negative** (−0.039460 = exactly one video in accuracy terms). The pass rests on folds 2 and 4.
2. **Best epochs 12 / 3 / 2** — two of three folds stopped best at epoch ≤ 3. This is the same pattern that produced the known early-stopping noise; it does not invalidate the pre-declared rule but must be stated.
3. **Leave-one-fold-out means: +0.0194 / +0.0793 / +0.0205.** Dropping fold 2 leaves +0.0194, just under the +0.020 threshold. The confirmation is real but thin, and honesty requires saying so.
4. Validation is checkpoint-selected on 56 videos per fold. This is **not a test estimate**.

## 5. Test-set boundary and permitted claim

**No official test data was used to choose A2.** The confirmation and recipe choice used validation only. At the time of this lock, the official test remains sealed: no test clips have been tensorized or scored for this decision.

Permitted wording for the confirmation result: **“A2 met the pre-declared CONF-F234-v1 rule on validation.”** Do not describe this validation result as test performance, proven generalisation, or an unqualified improvement claim.

The official test may be scored **once**, only after this record exists. The resulting score must not be used to retune or select a recipe; it must receive one independent audit.
