# Stage 1 hypotheses and contrasts

[Initial expectations](../../research/experiment_log.md) · [Analysis rules](protocol.md) · [Research questions](questions.md)

The researcher nominated three encoders and two difficult phenomena. The definitions below are proposed tests of those expectations. They do not assign the researcher a mechanism or a numerical prediction.

## Primary family for the proposed freeze

| ID | Question and population | Predicted positive contrast | Competing explanation |
| --- | --- | --- | --- |
| C1 | RQ2: Which packages transfer to the independent three-class pilot? | Mean macro-F1 of B04, B07, and B08 minus B03 | Informal-domain specialization may favor IndoBERTweet over broader language coverage. |
| C2 | RQ4: Does informal language amplify the sarcasm penalty? | Informal minus formal drop in negative recall for sarcasm, relative to literal complaints | Informal phrasing may hurt all complaints equally, or explicit failure cues may rescue sarcastic cases. |
| C3 | RQ4: Does informal language amplify the implicit-complaint penalty? | Informal minus formal drop in negative recall for implicit complaints, relative to explicit complaints | Missing sentiment words may hurt equally in both registers. |

For C1, B04 = NusaBERT, B07 = mmBERT, B08 = SEA-LION ModernBERT, and B03 = IndoBERTweet. Calculate macro-F1 for each seed, average within each encoder, then give each nominated encoder equal weight. **Do not average class scores into an ensemble.** Report the actual top-three membership across all seven encoders descriptively. A positive group contrast alone cannot establish membership.

## Matched register design for C2 and C3

Start from one scenario, target, author stance, and failure outcome. Have speakers write formal and informal versions of each condition. These are trial illustrations, not test items.

| Condition | Formal | Informal |
| --- | --- | --- |
| Literal, explicit negative | Saya kecewa karena produk ini rusak setelah satu hari. | Kecewa banget, baru sehari udah rusak. |
| Ironic praise with explicit failure | Luar biasa, produk ini sudah rusak setelah satu hari. | Hebat banget, baru sehari udah rusak. |
| Implicit negative, no praise | Setelah satu hari digunakan, produk ini tidak dapat dinyalakan. | Baru sehari dipake, udah nggak bisa nyala. |

Validate sentiment, register, sarcasm, and implicitness separately with two independent speakers. Match length where feasible. Keep the same topic and platform cues across versions. Exclude ambiguous families from the corresponding matched contrast before predictions. Report attrition. Add genuine praise as a separate positive control to detect an always-negative strategy.

For each challenge and register, compute `penalty = recall(explicit literal) − recall(challenge)`. The interaction is `penalty(informal) − penalty(formal)`. Use the same eligible scenario families in all four cells. Compute each interaction separately per seed and encoder, then average seeds and weight the seven Track B encoders equally. Report each encoder alongside the mean. Resample complete scenario families, including both registers and all models.

A negative contrast contradicts the proposed direction when uncertainty supports the reversal. A precise effect inside the practical tolerance challenges a meaningful advantage. A wide interval spanning both possibilities is inconclusive. Do not equate a low absolute score with an interaction.

## Secondary and exploratory questions

- **RQ1 and RQ3:** Report within-track changes in model gaps and ranking uncertainty between compatible public and independent sets. Describe the tentative Nuansa advantage separately, naming the variant and training history. The idea that its advantage shrinks on unfamiliar sources is a follow-up hypothesis.
- **RQ3:** Compare NusaBERT and IndoBERT on speaker-validated regional code mixing, with mmBERT and SEA-LION as additional references. Keep translated NusaX results distinct.
- **RQ4:** Explore combined sarcasm and implicit dissatisfaction only when speakers validate both tags. A distinct fourth condition is needed to estimate a joint effect. Report quoted opinions and mixed sentiment separately.
- **RQ5–RQ7:** Compare raw and documented preprocessing, shared nested training subsets, and compute costs as specified in [Stage 8](../stages/08-extensions.md).

Open reasoning prompts: What makes each nominated encoder competitive? Which fine-tuning comparison did the Nuansa prediction assume? Which cue in “Bagus banget, baru sehari udah rusak” distinguishes it from genuine praise?
