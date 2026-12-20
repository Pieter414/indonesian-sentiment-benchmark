# Public Track A · exploratory results

A01 Nuansa Base, A02 Nuansa Large, A03 their equal probability ensemble,
A04 Cardiff, A05 mdhugol, A06 Indonesian RoBERTa. Protocols overlap.
Nuansa reports exposure to all sources. A06 reports SmSA fine-tuning.
PRDECT-ID covers the full corpus. IndoLEM uses fold 0.

## Pooled macro-F1

| Population | Rows | A01 | A02 | A03 | A04 | A05 | A06 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| SmSA controlled | 492 | 0.9249 | 0.9281 | 0.9399 | 0.8505 | 0.8878 | 0.9143 |
| SmSA official | 500 | 0.9236 | 0.9236 | 0.9377 | 0.8504 | 0.8889 | 0.9102 |
| NusaX controlled | 396 | 0.6260 | 0.6146 | 0.6315 | 0.5373 | 0.5887 | 0.6286 |
| NusaX official | 4800 | 0.7596 | 0.7466 | 0.7600 | 0.6536 | 0.7123 | 0.7293 |
| IndoLEM controlled unrestricted | 963 | 0.6938 | 0.7497 | 0.7298 | 0.6772 | 0.5784 | 0.6547 |
| IndoLEM controlled polarity only | 963 | 0.8894 | 0.9035 | 0.9056 | 0.8097 | 0.7714 | 0.7504 |
| IndoLEM official unrestricted | 1011 | 0.6782 | 0.7430 | 0.7185 | 0.6699 | 0.5638 | 0.6428 |
| IndoLEM official polarity only | 1011 | 0.8946 | 0.9076 | 0.9096 | 0.8132 | 0.7736 | 0.7502 |
| PRDECT-ID controlled unrestricted | 5333 | 0.9764 | 0.9840 | 0.9854 | 0.9321 | 0.9367 | 0.9404 |
| PRDECT-ID controlled polarity only | 5333 | 0.9868 | 0.9878 | 0.9895 | 0.9617 | 0.9611 | 0.9479 |
| PRDECT-ID official unrestricted | 5400 | 0.9767 | 0.9842 | 0.9855 | 0.9327 | 0.9375 | 0.9406 |
| PRDECT-ID official polarity only | 5400 | 0.9870 | 0.9879 | 0.9896 | 0.9617 | 0.9616 | 0.9480 |

## Ensemble gaps

| Population | Valid draws | A03 − A01 | A03 − A02 |
| --- | ---: | ---: | ---: |
| SmSA controlled | 10000 | 0.0149 [-0.0119, 0.0423] | 0.0117 [-0.0079, 0.0319] |
| SmSA official | 10000 | 0.0142 [-0.0103, 0.0395] | 0.0141 [-0.0047, 0.0342] |
| NusaX controlled | 9594 | 0.0055 [-0.0652, 0.0654] | 0.0169 [-0.0142, 0.0425] |
| NusaX official | 10000 | 0.0004 [-0.0095, 0.0105] | 0.0134 [0.0052, 0.0219] |
| IndoLEM controlled unrestricted | 10000 | 0.0359 [0.0128, 0.0597] | -0.0199 [-0.0382, -0.0014] |
| IndoLEM controlled polarity only | 10000 | 0.0162 [0.0009, 0.0321] | 0.0021 [-0.0117, 0.0159] |
| IndoLEM official unrestricted | 10000 | 0.0403 [0.0170, 0.0639] | -0.0245 [-0.0424, -0.0066] |
| IndoLEM official polarity only | 10000 | 0.0150 [0.0002, 0.0301] | 0.0020 [-0.0108, 0.0153] |
| PRDECT-ID controlled unrestricted | 10000 | 0.0090 [0.0062, 0.0119] | 0.0013 [-0.0007, 0.0034] |
| PRDECT-ID controlled polarity only | 10000 | 0.0026 [0.0002, 0.0051] | 0.0017 [-0.0002, 0.0036] |
| PRDECT-ID official unrestricted | 10000 | 0.0088 [0.0061, 0.0117] | 0.0013 [-0.0008, 0.0034] |
| PRDECT-ID official polarity only | 10000 | 0.0026 [0.0002, 0.0050] | 0.0017 [-0.0002, 0.0035] |

Individual 95% intervals from 10,000 paired group draws, seed 20261215.
Intervals that include zero are consistent with sampling noise. No multiplicity adjustment.

## IndoLEM binary decisions

| Subset | Rows | Forced correct | Forced wrong | Unrestricted | Polarity only | Δ F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| controlled with ? A01 | 170 | 82 | 22 | 0.4979 | 0.8392 | 0.3413 |
| controlled with ? A02 | 170 | 51 | 12 | 0.6690 | 0.8511 | 0.1821 |
| controlled with ? A03 | 170 | 69 | 13 | 0.5889 | 0.8568 | 0.2679 |
| controlled with ? A04 | 170 | 72 | 22 | 0.4976 | 0.7909 | 0.2934 |
| controlled with ? A05 | 170 | 87 | 22 | 0.3649 | 0.7715 | 0.4066 |
| controlled with ? A06 | 170 | 24 | 15 | 0.6868 | 0.7505 | 0.0637 |
| controlled without ? A01 | 793 | 178 | 30 | 0.7337 | 0.8997 | 0.1660 |
| controlled without ? A02 | 793 | 143 | 23 | 0.7617 | 0.9149 | 0.1532 |
| controlled without ? A03 | 793 | 168 | 28 | 0.7562 | 0.9161 | 0.1599 |
| controlled without ? A04 | 793 | 112 | 55 | 0.7107 | 0.8102 | 0.0995 |
| controlled without ? A05 | 793 | 174 | 55 | 0.6185 | 0.7696 | 0.1512 |
| controlled without ? A06 | 793 | 126 | 45 | 0.6425 | 0.7479 | 0.1054 |
| official with ? A01 | 182 | 92 | 22 | 0.4836 | 0.8503 | 0.3668 |
| official with ? A02 | 182 | 56 | 13 | 0.6671 | 0.8557 | 0.1886 |
| official with ? A03 | 182 | 74 | 14 | 0.5922 | 0.8611 | 0.2689 |
| official with ? A04 | 182 | 80 | 24 | 0.4839 | 0.7945 | 0.3105 |
| official with ? A05 | 182 | 95 | 23 | 0.3564 | 0.7765 | 0.4201 |
| official with ? A06 | 182 | 26 | 17 | 0.6596 | 0.7267 | 0.0672 |
| official without ? A01 | 829 | 204 | 32 | 0.7189 | 0.9035 | 0.1846 |
| official without ? A02 | 829 | 159 | 23 | 0.7546 | 0.9191 | 0.1645 |
| official without ? A03 | 829 | 193 | 28 | 0.7427 | 0.9203 | 0.1775 |
| official without ? A04 | 829 | 128 | 59 | 0.7061 | 0.8139 | 0.1078 |
| official without ? A05 | 829 | 197 | 63 | 0.6041 | 0.7713 | 0.1672 |
| official without ? A06 | 829 | 145 | 47 | 0.6353 | 0.7541 | 0.1188 |

Correct and wrong refer to binary gold for previously neutral decisions.
Punctuation alone cannot establish intent. Both F1 columns use the same predictions.

## NusaX macro-F1 by language

| Population | A01 | A02 | A03 | A04 | A05 | A06 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| controlled ind | 0.8658 | 0.8906 | 0.8658 | 0.8951 | 1.0000 | 1.0000 |
| controlled ace | 0.6683 | 0.4903 | 0.6156 | 0.5263 | 0.4619 | 0.4365 |
| controlled ban | 0.6616 | 0.5867 | 0.5444 | 0.3987 | 0.5848 | 0.5788 |
| controlled bjn | 0.6021 | 0.5942 | 0.6405 | 0.4616 | 0.6169 | 0.5708 |
| controlled bug | 0.2564 | 0.4177 | 0.4177 | 0.3285 | 0.3750 | 0.2917 |
| controlled eng | 0.6089 | 0.5857 | 0.5857 | 0.8493 | 0.2564 | 0.6035 |
| controlled jav | 0.8389 | 0.7998 | 0.7998 | 0.5693 | 0.5460 | 0.7806 |
| controlled mad | 0.3892 | 0.5326 | 0.5666 | 0.3431 | 0.6346 | 0.6268 |
| controlled min | 0.8056 | 0.5503 | 0.6843 | 0.5793 | 0.8471 | 0.7315 |
| controlled nij | 0.3687 | 0.6057 | 0.5362 | 0.4424 | 0.4323 | 0.4791 |
| controlled sun | 0.6349 | 0.5897 | 0.5344 | 0.6034 | 0.4945 | 0.8474 |
| controlled bbc | 0.3972 | 0.5873 | 0.5444 | 0.3330 | 0.4574 | 0.5277 |
| official ind | 0.9049 | 0.9265 | 0.9145 | 0.8721 | 0.9546 | 0.9348 |
| official ace | 0.7026 | 0.6795 | 0.6921 | 0.6046 | 0.7018 | 0.6684 |
| official ban | 0.7523 | 0.7378 | 0.7507 | 0.6501 | 0.7111 | 0.7128 |
| official bjn | 0.8227 | 0.8026 | 0.8179 | 0.7318 | 0.7990 | 0.7661 |
| official bug | 0.4682 | 0.4656 | 0.4887 | 0.3469 | 0.5232 | 0.5251 |
| official eng | 0.8551 | 0.8735 | 0.8798 | 0.8441 | 0.5483 | 0.7039 |
| official jav | 0.9004 | 0.8532 | 0.8795 | 0.7454 | 0.7541 | 0.7599 |
| official mad | 0.7229 | 0.7106 | 0.7247 | 0.5970 | 0.6794 | 0.7290 |
| official min | 0.8333 | 0.8008 | 0.8152 | 0.7372 | 0.8291 | 0.8134 |
| official nij | 0.7243 | 0.7332 | 0.7356 | 0.5932 | 0.6446 | 0.7369 |
| official sun | 0.8400 | 0.8063 | 0.8375 | 0.6935 | 0.7691 | 0.7249 |
| official bbc | 0.5841 | 0.5166 | 0.5640 | 0.3929 | 0.5454 | 0.6391 |

Only three positive groups contribute to controlled NusaX.

## Controlled to official ordering changes

| Task | Reversals | Ties on either side |
| --- | ---: | ---: |
| SmSA argmax pooled | none | none |
| NusaX argmax pooled | A01/A06, A02/A06 | none |
| NusaX argmax ace | A02/A04, A02/A05, A03/A05, A04/A05, A04/A06 | none |
| NusaX argmax ban | A02/A03, A03/A05, A03/A06, A05/A06 | none |
| NusaX argmax bbc | A01/A02, A01/A03, A01/A05, A02/A03, A02/A05, A02/A06, A03/A06 | none |
| NusaX argmax bjn | A01/A03, A01/A05, A02/A05 | none |
| NusaX argmax bug | A01/A02, A01/A04, A02/A05, A02/A06, A03/A05, A03/A06, A04/A06, A05/A06 | A02/A03 |
| NusaX argmax eng | A01/A02, A01/A03, A01/A04, A02/A04, A02/A06, A03/A04, A03/A06 | A02/A03 |
| NusaX argmax ind | A01/A04, A02/A04, A03/A04 | A01/A03, A05/A06 |
| NusaX argmax jav | A04/A05 | A02/A03 |
| NusaX argmax mad | A01/A02, A01/A05, A02/A05, A03/A05, A05/A06 | none |
| NusaX argmax min | A01/A05, A02/A04, A03/A06 | none |
| NusaX argmax nij | A01/A04, A01/A05, A02/A03, A02/A06, A03/A06, A04/A05 | none |
| NusaX argmax sun | A01/A06, A02/A03, A02/A04, A02/A06, A03/A04, A03/A06, A04/A05, A05/A06 | none |
| IndoLEM unrestricted pooled | none | none |
| IndoLEM polarity_only pooled | none | none |
| PRDECT-ID unrestricted pooled | none | none |
| PRDECT-ID polarity_only pooled | none | none |

Signs use unrounded macro-F1. A reversal alone does not establish a reliable change.
