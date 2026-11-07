# Behavior recognition — honest closeout

Status: exploratory research prototype, not independently validated for deployment.

## 14-class recognition
- Pooled video macro-F1: 28.2549% (five-fold development OOF); fold mean 26.6176%.
- Development folds were repeatedly inspected; they are not an independent test. The 50–70% target was not demonstrated.

## Separate binary head
- Pooled ROC-AUC: 0.896388, not 90% accuracy or normal recall.
- At post-hoc threshold 0.30: 9/38 normals correct; 9/494 abnormalities missed.
- At threshold 0.50: 13/38 normals correct; 11/494 abnormalities missed.
- No independent threshold calibration or abnormal-miss guarantee.

## Temporal candidate
- Cell54 temporal + CLIP pooled macro-F1 27.4996%; fold mean 26.7892%.
- Train-grid head F1 99.3466% vs heldout head fold mean 22.5659%; clip sampling differs.
- At 0.30: 23/38 normals correct and 45/494 abnormalities missed. At 0.50: 31/38 normals correct and 126/494 abnormalities missed.
- Cell54 completion and summary checksummed, not independently audited.

## Model and safety
- Video Swin remains the shared backbone; CLIP complements 14-way recognition; Head B is separate.
- Five-fold ensemble inference, full-data refit and raw-video decoder have not been independently evaluated; OOF results are not ensemble performance.
- No generalization or <=2% abnormal miss guarantee. Not suitable as an autonomous safety alarm.
- No test or mirror data accessed in closeout. Candidate normal source/test separation remains unverified; exact hashes do not rule out near duplicates.
- Independent source-separated labelled data and threshold calibration are needed to establish performance.
