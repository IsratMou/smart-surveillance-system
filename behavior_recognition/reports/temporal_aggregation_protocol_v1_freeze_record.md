# Temporal Aggregation Protocol Freeze Record — `CAMP-TA-v1`

- **Status:** `FROZEN`
- **Frozen local timestamp:** `2026-11-06 03:34:57`
- **Frozen by:** `07_temporal_aggregation.ipynb` Cell 2 (`TA-F1-02`)
- **Protocol JSON:** `data/ucf_crime/manifests/temporal_aggregation_protocol_v1_frozen.json` (`6,808` B, SHA-256 `614fa3e26fd847b0cfeb74b9e447bf8ea41347b1311e3d0c236c30e1f7946924`)
- **Firewall:** `test_001.txt` permanently sealed (`0` test rows opened). Phase A restricted strictly to Fold 1 (`476` train bags / `56` val bags); Folds 2–4 held blind for Phase B confirmation.
- **Tier-1 candidates:** `T1_00`..`T1_08` (parameter-free LSE, negative-entropy sharpness, norm-safe adaptive top-half, and Arm-B Head-B anomaly-gated pooling).
- **Tier-2 candidates:** `T2_01_ResGatedMIL` and `T2_02_ResTempConvGatedMIL` (stopping epoch `E*` selected strictly via 5-fold inner CV on the `476` Fold-1 training bags with zero Fold-1 validation peeking).
