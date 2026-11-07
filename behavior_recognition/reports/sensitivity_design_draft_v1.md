# Confirmed-Group Sensitivity Evaluation — Design Draft

**Status:** Draft; not frozen. No training has started.

## Purpose

Compare the official UCF-Crime action-recognition folds with a separate
sensitivity evaluation addressing two confirmed sequence/event groups.
The official protocol remains unchanged for benchmark comparability.

## Proposed procedure

For each fold, retain the official test set unchanged. If members of a
confirmed group occur in both train and test, exclude the train member
from that fold's sensitivity training set. Do not relabel any video.

| Fold | Proposed train exclusions | Train | Test |
|---|---|---:|---:|
| 1 | Shooting015, RoadAccidents043 | 530 | 168 |
| 2 | Arrest009 | 531 | 168 |
| 3 | None | 532 | 168 |
| 4 | RoadAccidents005 | 531 | 168 |

The affected training classes have 37 videos; other classes have 38.
Each test class retains 12 videos. Read-only checks confirmed that
neither confirmed group crosses train/test in the proposed folds.

## Evaluation considerations

- Train and evaluate the official and sensitivity protocols separately
  using the same documented model and evaluation settings.
- Because the test sets are unchanged, results can be compared on the
  same test examples. Differences may also reflect the smaller training
  sets, not leakage removal alone.
- Fold 3 has no proposed exclusion; its data are identical under both
  protocols.
- Arrest009 and Shooting015 have different class labels; this label
  inconsistency is not resolved by excluding a training counterpart.

## Limitations

This design addresses only the two confirmed groups, not all possible
shared sources or scenes. The 2,314 unreviewed pHash candidates remain
unresolved; do not describe the sensitivity folds as fully leakage-free.
The group rules, class counts, and final manifests require review before
freezing. No official split file or dataset video has been modified.
