# Track B · final seeds on controlled SmSA validation

Macro-F1 on the 1,252 development examples used for tuning. SD is the
sample standard deviation across the three fresh seeds. This measures
training variability conditional on the selected settings and split.

| Encoder | Rate | Epoch | Seed 13 | Seed 37 | Seed 71 | Mean | SD |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| B02 indobert | 5e-05 | 4 | 0.9188 | 0.9061 | 0.9156 | 0.9135 | 0.0066 |
| B03 indobertweet | 5e-05 | 3 | 0.9268 | 0.9160 | 0.9099 | 0.9176 | 0.0086 |
| B04 nusabert | 5e-05 | 2 | 0.9176 | 0.9172 | 0.9098 | 0.9149 | 0.0044 |
| B05 xlm_roberta | 2e-05 | 5 | 0.9181 | 0.9153 | 0.9180 | 0.9172 | 0.0016 |
| B06 modernbert | 5e-05 | 3 | 0.8091 | 0.8411 | 0.8131 | 0.8211 | 0.0175 |
| B07 mmbert | 5e-05 | 4 | 0.9143 | 0.9064 | 0.9038 | 0.9082 | 0.0055 |
| B08 sea_lion_modernbert | 5e-05 | 3 | 0.8818 | 0.8797 | 0.8733 | 0.8783 | 0.0044 |

Highest observed scores for seeds 13, 37 and 71 respectively: B03, B04, B05.
IndoBERTweet minus XLM-R: mean paired difference +0.0004, sample SD 0.0084.

## Verification

21 distinct checkpoint hashes, 23,688 optimizer updates.
Maximum absolute probability change after reload: 0.

GPU 0: 0.9026 h. GPU 1: 0.8746 h.
Total: 1.7771 GPU-hours. Elapsed: 54.15 minutes.

Prepared specification SHA-256: `0e3f8549e69ffa7b25774360cfad36ae2f61a03a29764a26f9509a079ff37882`.

Canonical reports SHA-256: `9625e457de922a227004b661e725789dd9f67a5fba062c780076d5c639cf3996`.
