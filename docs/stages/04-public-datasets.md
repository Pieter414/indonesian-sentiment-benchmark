# Stage 4: Integrate public datasets and audit overlap

[Previous: correctness](03-correctness.md) · [Roadmap](../roadmap.md) · [Next: independent benchmark](05-independent-benchmark.md)

Preserve each source's task definition. Maintain an official protocol for published conditions and an overlap-controlled protocol for transfer claims.

## Integration order

| Source | Task | Use and constraint |
| --- | --- | --- |
| [IndoNLU SmSA](https://huggingface.co/datasets/indonlp/indonlu) | Three classes | Shared training, development, and public evaluation. Preserve the official split as a reference. |
| [NusaX-Senti](https://github.com/IndoNLP/nusax) | Three classes | Parallel regional-language evaluation. Link translations to SmSA sources. |
| [PRDECT-ID](https://data.mendeley.com/datasets/574v66hf2v/1) | Binary sentiment | Product reviews. Keep emotion labels separate. |
| [IndoLEM sentiment](https://huggingface.co/datasets/SEACrowd/indolem_sentiment) | Binary sentiment | Social-media transfer under a declared binary protocol. |
| [Original Nuansa evaluation sets](https://git.rasyidanaf.com/0xrsydn/nuansa/src/branch/main/docs/BENCHMARK_REPORT.md) | Varies by set | Reproduce only when authorized files and the exact protocol are available. Otherwise mark unreplicated. |

For each source, record its revision, license, split origin, class counts, group counts, fields, and permitted uses. Label reconstructed splits separately.

## Audit related examples

The [NusaX paper, section 3.2](https://aclanthology.org/2023.eacl-main.57.pdf) describes translating sampled SmSA examples. Exact Indonesian matching alone misses translated counterparts.

1. Identify exact duplicates and normalized matches without altering the text used for inference.
2. Flag near duplicates for review. Record the matching method, threshold, review decisions, and unresolved candidates.
3. Link the Indonesian NusaX source to SmSA, then propagate that source group to all translations. Include derived diagnostic variants in the group.
4. Preserve thread and pair links. Audit connected groups across training, development, and test boundaries.
5. For controlled adaptation, remove evaluation-linked groups from training and development. Recheck the boundary and record attrition by class and source.
6. Withhold confirmatory transfer claims for unresolved source links. Keep the official comparison visibly distinct.

## Released-system exposure

Create a model-by-source matrix with evidence for supervision, known split overlap, and unknown exposure. The [Nuansa card](https://huggingface.co/0xrsydn/nuansa-base) reports training on SmSA, IndoLEM, PRDECT-ID, and selected NusaX languages. A familiar source alone does not prove test leakage.

## Completion checklist

- [ ] Remote validation reports class distributions, groups, invalid records, and split fingerprints.
- [ ] Official and controlled protocols have distinct manifests and audit counts.
- [ ] Related groups cannot cross controlled boundaries.
- [ ] The training-provenance matrix distinguishes known, unknown, and verified exposure.
- [ ] Freeze eligible training and development IDs privately before Track B.
