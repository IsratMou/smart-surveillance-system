# ShanghaiTech Isolated `clips_grid16_v1` Build Record (`MT-SPEC-03`)

- **Timestamp:** `2026-11-05 23:33:07`
- **Protocol:** `CAMP-SHT-MT-v1` (`094d0f986b1987f2f88d34a53a547caa658afeb9b6d7b76bfb0e6c3e73e7b3dc`)
- **Cache path:** `data/shanghaitech_v1/clips_grid16_v1/` (isolated from `data/ucf_crime/`)
- **Videos / Clips / Shards:** `329` / `5,264` / `21` (`SHARD_SIZE=256`)
- **Tensor contract:** `(n, 16, 224, 224, 3)` `uint8` OpenCV BGR, Option-A `cv2.INTER_AREA`
- **Decoder:** `decode_clips_single_pass_grab` (`0` random seeks; `12/12` independent full-read re-decode checks byte-identical)
- **Total `.npy` shard bytes:** `12,678,072,960` B (`11.8074` GiB)
- **Short clips / Static clips:** `0` / `0`
- **`clips_grid16_v1_manifest.csv`:** `650,679` B, SHA-256 `36e548ac2e9e8a10d9d1c3083cda8478967492a49181a0baa47449cb53d17649`
- **`state.json`:** `6,177` B, SHA-256 `72c5f733e9e8a93900dd8254da28b3b278e1edae990bbae39ceac1d627140eac`
- **Wall time:** build `378.1s` | total cell `412.5s`
