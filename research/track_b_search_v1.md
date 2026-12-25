# Track B · controlled SmSA development search

Seed 42. Each cell is validation macro-F1. Bold marks the setting selected
for that encoder using unrounded scores, then earlier epoch and lower rate.
These scores were used for selection and cannot establish a test ranking.

| Encoder | Rate | Epoch 1 | Epoch 2 | Epoch 3 | Epoch 4 | Epoch 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B02 indobert | 1e-05 | 0.9042 | 0.9171 | 0.9092 | 0.9128 | 0.9109 |
| B02 indobert | 2e-05 | 0.8986 | 0.9165 | 0.9037 | 0.9119 | 0.9084 |
| B02 indobert | 5e-05 | 0.8831 | 0.9045 | 0.9130 | **0.9185** | 0.9141 |
| B03 indobertweet | 1e-05 | 0.9125 | 0.9233 | 0.9262 | 0.9231 | 0.9224 |
| B03 indobertweet | 2e-05 | 0.9121 | 0.9306 | 0.9222 | 0.9330 | 0.9293 |
| B03 indobertweet | 5e-05 | 0.9157 | 0.9254 | **0.9344** | 0.9199 | 0.9196 |
| B04 nusabert | 1e-05 | 0.8791 | 0.9093 | 0.9200 | 0.9228 | 0.9240 |
| B04 nusabert | 2e-05 | 0.8923 | 0.9134 | 0.9130 | 0.9170 | 0.9221 |
| B04 nusabert | 5e-05 | 0.8986 | **0.9257** | 0.9189 | 0.9163 | 0.9194 |
| B05 xlm_roberta | 1e-05 | 0.8411 | 0.9105 | 0.9020 | 0.9145 | 0.9148 |
| B05 xlm_roberta | 2e-05 | 0.8771 | 0.9071 | 0.9237 | 0.9077 | **0.9240** |
| B05 xlm_roberta | 5e-05 | 0.8661 | 0.9109 | 0.9063 | 0.9112 | 0.9093 |
| B06 modernbert | 1e-05 | 0.7050 | 0.7321 | 0.7724 | 0.7845 | 0.7916 |
| B06 modernbert | 2e-05 | 0.7329 | 0.7549 | 0.7971 | 0.7941 | 0.7979 |
| B06 modernbert | 5e-05 | 0.7758 | 0.7890 | **0.8144** | 0.8141 | 0.8128 |
| B07 mmbert | 1e-05 | 0.8841 | 0.9084 | 0.9034 | 0.9024 | 0.8982 |
| B07 mmbert | 2e-05 | 0.8955 | 0.9005 | 0.9008 | 0.9000 | 0.8969 |
| B07 mmbert | 5e-05 | 0.8789 | 0.8939 | 0.8988 | **0.9096** | 0.9071 |
| B08 sea_lion_modernbert | 1e-05 | 0.8012 | 0.8555 | 0.8578 | 0.8699 | 0.8722 |
| B08 sea_lion_modernbert | 2e-05 | 0.8384 | 0.8597 | 0.8734 | 0.8759 | 0.8719 |
| B08 sea_lion_modernbert | 5e-05 | 0.8585 | 0.8719 | **0.8935** | 0.8785 | 0.8840 |

## Execution

GPU 0: 1.4948 h. GPU 1: 1.4843 h.
Total: 2.9791 GPU-hours.
Elapsed: 89.69 minutes.

Canonical selection SHA-256: `289c0370a341dfc26a05f4b7058be1e8ffac23208ca2cc4fbb899a92c9bc4989`.

Canonical trial reports SHA-256: `5d2b12b11c09e225a32fc1dd1d16d786b0540662015616e90473657d5553cc9e`.
