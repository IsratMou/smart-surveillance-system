# risk_assessment/ (Module 3 — planned)

Fusion vector `F` (25-d) → rule (§6, teacher) + MLP (§7, student) → {Low, Medium, High}.

## Planned notebooks (weapon_detection/ pattern মেনে)

- `00_pool_audit.ipynb` — Pool A/B rating sheets QC (Fleiss kappa, agreement)
- `01_fused_dataset.ipynb` — দুই module-এর manifest পড়ে held-out fused vectors বানানো
- `02_rule_tuning.ipynb` — α, τ_high, τ_med grid-search (val only)
- `03_mlp_training.ipynb` — weak pretrain (rule labels) + finetune (Pool A)
- `04_risk_eval.ipynb` — Pool B eval: macro-F1, High recall@P, cost, baselines table
- `05_latency.ipynb` — per-stage mean/p95 + glass-to-alert

Contract: দুই module-এর `manifest.json` পড়ে; কোনো module-এর notebook/variable ধরে না।
