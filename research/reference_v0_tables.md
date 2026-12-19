# Public reference v0: aggregate tables

N = Nuansa Base, M = mdhugol, C = Cardiff. A dash marks an undefined value.
IndoLEM uses fold 0. PRDECT-ID covers the full corpus. Nuansa reports training
on all four sources, including NusaX ind, jav, sun and eng. Protocols overlap.
Controlled NusaX has only three positive groups. All results are descriptive.

## Pooled macro-F1

| Population | Rows | Groups | Nuansa Base | mdhugol | Cardiff |
| --- | ---: | ---: | ---: | ---: | ---: |
| SmSA controlled | 492 | 492 | 0.9249 | 0.8878 | 0.8505 |
| SmSA official | 500 | 500 | 0.9236 | 0.8889 | 0.8504 |
| NusaX controlled | 396 | 33 | 0.6260 | 0.5887 | 0.5373 |
| NusaX official | 4800 | 399 | 0.7596 | 0.7123 | 0.6536 |
| IndoLEM controlled unrestricted | 963 | 955 | 0.6938 | 0.5784 | 0.6772 |
| IndoLEM controlled polarity only | 963 | 955 | 0.8894 | 0.7714 | 0.8097 |
| IndoLEM official unrestricted | 1011 | 1001 | 0.6782 | 0.5638 | 0.6699 |
| IndoLEM official polarity only | 1011 | 1001 | 0.8946 | 0.7736 | 0.8132 |
| PRDECT-ID controlled unrestricted | 5333 | 5224 | 0.9764 | 0.9367 | 0.9321 |
| PRDECT-ID controlled polarity only | 5333 | 5224 | 0.9868 | 0.9611 | 0.9617 |
| PRDECT-ID official unrestricted | 5400 | 5288 | 0.9767 | 0.9375 | 0.9327 |
| PRDECT-ID official polarity only | 5400 | 5288 | 0.9870 | 0.9616 | 0.9617 |

## Unrestricted neutral prediction rate on binary gold

| Population | Nuansa Base | mdhugol | Cardiff |
| --- | ---: | ---: | ---: |
| IndoLEM controlled unrestricted | 0.3240 | 0.3510 | 0.2710 |
| IndoLEM official unrestricted | 0.3462 | 0.3739 | 0.2878 |
| PRDECT-ID controlled unrestricted | 0.0264 | 0.0600 | 0.0804 |
| PRDECT-ID official unrestricted | 0.0261 | 0.0593 | 0.0802 |

## NusaX controlled: macro-F1 by language

| Language | Nuansa Base | mdhugol | Cardiff |
| --- | ---: | ---: | ---: |
| ind | 0.8658 | 1.0000 | 0.8951 |
| ace | 0.6683 | 0.4619 | 0.5263 |
| ban | 0.6616 | 0.5848 | 0.3987 |
| bjn | 0.6021 | 0.6169 | 0.4616 |
| bug | 0.2564 | 0.3750 | 0.3285 |
| eng | 0.6089 | 0.2564 | 0.8493 |
| jav | 0.8389 | 0.5460 | 0.5693 |
| mad | 0.3892 | 0.6346 | 0.3431 |
| min | 0.8056 | 0.8471 | 0.5793 |
| nij | 0.3687 | 0.4323 | 0.4424 |
| sun | 0.6349 | 0.4945 | 0.6034 |
| bbc | 0.3972 | 0.4574 | 0.3330 |
| Mean | 0.5915 | 0.5589 | 0.5275 |
| Strict leads | 4 | 6 | 2 |
| Neutral F1 strictly lowest | 0 | 0 | 0 |

## NusaX official: macro-F1 by language

| Language | Nuansa Base | mdhugol | Cardiff |
| --- | ---: | ---: | ---: |
| ind | 0.9049 | 0.9546 | 0.8721 |
| ace | 0.7026 | 0.7018 | 0.6046 |
| ban | 0.7523 | 0.7111 | 0.6501 |
| bjn | 0.8227 | 0.7990 | 0.7318 |
| bug | 0.4682 | 0.5232 | 0.3469 |
| eng | 0.8551 | 0.5483 | 0.8441 |
| jav | 0.9004 | 0.7541 | 0.7454 |
| mad | 0.7229 | 0.6794 | 0.5970 |
| min | 0.8333 | 0.8291 | 0.7372 |
| nij | 0.7243 | 0.6446 | 0.5932 |
| sun | 0.8400 | 0.7691 | 0.6935 |
| bbc | 0.5841 | 0.5454 | 0.3929 |
| Mean | 0.7592 | 0.7050 | 0.6507 |
| Strict leads | 10 | 2 | 0 |
| Neutral F1 strictly lowest | 9 | 8 | 10 |

## Three-class F1: negative / neutral / positive

| Population | Gold | Nuansa Base | mdhugol | Cardiff |
| --- | ---: | ---: | ---: | ---: |
| SmSA controlled | 204/80/208 | 0.9690/0.8514/0.9544 | 0.9573/0.7761/0.9299 | 0.9381/0.6944/0.9190 |
| SmSA official | 204/88/208 | 0.9644/0.8519/0.9544 | 0.9551/0.7838/0.9277 | 0.9336/0.7006/0.9169 |
| NusaX controlled | 120/240/36 | 0.6635/0.8538/0.3607 | 0.6360/0.7966/0.3333 | 0.5916/0.6481/0.3721 |
| NusaX controlled ace | 10/20/3 | 0.5556/0.8780/0.5714 | 0.6429/0.7429/0.0000 | 0.5600/0.6857/0.3333 |
| NusaX controlled ban | 10/20/3 | 0.6667/0.8182/0.5000 | 0.6364/0.7179/0.4000 | 0.5517/0.4444/0.2000 |
| NusaX controlled bbc | 10/20/3 | 0.4000/0.7917/0.0000 | 0.6154/0.7568/0.0000 | 0.4828/0.5161/0.0000 |
| NusaX controlled bjn | 10/20/3 | 0.5882/0.8182/0.4000 | 0.6087/0.8421/0.4000 | 0.4800/0.5714/0.3333 |
| NusaX controlled bug | 10/20/3 | 0.0000/0.7692/0.0000 | 0.3333/0.7917/0.0000 | 0.4000/0.5854/0.0000 |
| NusaX controlled eng | 10/20/3 | 0.9000/0.9268/0.0000 | 0.0000/0.7692/0.0000 | 0.9091/0.8889/0.7500 |
| NusaX controlled ind | 10/20/3 | 0.9000/0.9474/0.7500 | 1.0000/1.0000/1.0000 | 0.9091/0.9189/0.8571 |
| NusaX controlled jav | 10/20/3 | 0.9000/0.9500/0.6667 | 0.5714/0.6667/0.4000 | 0.6429/0.6207/0.4444 |
| NusaX controlled mad | 10/20/3 | 0.4286/0.7391/0.0000 | 0.6667/0.8372/0.4000 | 0.4667/0.5625/0.0000 |
| NusaX controlled min | 10/20/3 | 0.8000/0.9500/0.6667 | 0.8182/0.9231/0.8000 | 0.5926/0.6452/0.5000 |
| NusaX controlled nij | 10/20/3 | 0.3333/0.7727/0.0000 | 0.5600/0.7368/0.0000 | 0.4800/0.6250/0.2222 |
| NusaX controlled sun | 10/20/3 | 0.9524/0.9524/0.0000 | 0.7407/0.7429/0.0000 | 0.6897/0.6207/0.5000 |
| NusaX official | 1836/1152/1812 | 0.7610/0.6961/0.8218 | 0.6973/0.6570/0.7827 | 0.7092/0.5279/0.7236 |
| NusaX official ace | 153/96/151 | 0.6520/0.6702/0.7857 | 0.6646/0.6778/0.7632 | 0.5839/0.5363/0.6935 |
| NusaX official ban | 153/96/151 | 0.7179/0.7077/0.8313 | 0.7077/0.6243/0.8013 | 0.6944/0.5106/0.7453 |
| NusaX official bbc | 153/96/151 | 0.5306/0.5726/0.6491 | 0.5945/0.6139/0.4279 | 0.5304/0.3744/0.2740 |
| NusaX official bjn | 153/96/151 | 0.8328/0.7565/0.8790 | 0.8053/0.7294/0.8624 | 0.7524/0.6108/0.8323 |
| NusaX official bug | 153/96/151 | 0.3687/0.4955/0.5403 | 0.3836/0.5473/0.6386 | 0.4589/0.3280/0.2538 |
| NusaX official eng | 153/96/151 | 0.8716/0.8211/0.8726 | 0.2796/0.5705/0.7947 | 0.9028/0.7486/0.8808 |
| NusaX official ind | 153/96/151 | 0.9481/0.8324/0.9342 | 0.9801/0.9189/0.9649 | 0.9265/0.7778/0.9121 |
| NusaX official jav | 153/96/151 | 0.9359/0.8427/0.9226 | 0.7778/0.6294/0.8552 | 0.7941/0.5957/0.8464 |
| NusaX official mad | 153/96/151 | 0.7045/0.6419/0.8224 | 0.6367/0.5959/0.8056 | 0.6549/0.4467/0.6894 |
| NusaX official min | 153/96/151 | 0.8328/0.8042/0.8627 | 0.8179/0.8066/0.8627 | 0.7915/0.5988/0.8212 |
| NusaX official nij | 153/96/151 | 0.7133/0.6484/0.8113 | 0.6870/0.5987/0.6480 | 0.6667/0.4417/0.6711 |
| NusaX official sun | 153/96/151 | 0.8766/0.7760/0.8673 | 0.7826/0.7176/0.8070 | 0.7459/0.5775/0.7569 |

## Paired macro-F1 gaps and 95% intervals

| Population | Valid | N − M | N − C | M − C |
| --- | ---: | ---: | ---: | ---: |
| SmSA controlled | 10000 | 0.0371 [0.0039, 0.0719] | 0.0744 [0.0345, 0.1172] | 0.0373 [-0.0026, 0.0782] |
| SmSA official | 10000 | 0.0347 [0.0028, 0.0675] | 0.0732 [0.0335, 0.1138] | 0.0385 [0.0019, 0.0773] |
| NusaX controlled | 9594 | 0.0373 [-0.0358, 0.1173] | 0.0887 [-0.0045, 0.1935] | 0.0514 [-0.0240, 0.1339] |
| NusaX controlled ace | 9594 | 0.2064 [-0.0573, 0.4418] | 0.1420 [-0.0924, 0.3960] | -0.0644 [-0.2743, 0.1487] |
| NusaX controlled ban | 9594 | 0.0768 [-0.1175, 0.2594] | 0.2629 [0.0433, 0.4625] | 0.1860 [0.0202, 0.3582] |
| NusaX controlled bbc | 9594 | -0.0602 [-0.2057, 0.0843] | 0.0643 [-0.0861, 0.2116] | 0.1244 [0.0188, 0.2346] |
| NusaX controlled bjn | 9594 | -0.0148 [-0.1970, 0.1622] | 0.1406 [-0.0426, 0.3281] | 0.1553 [-0.0006, 0.3188] |
| NusaX controlled bug | 9594 | -0.1186 [-0.2405, 0.0096] | -0.0720 [-0.1955, 0.0616] | 0.0465 [-0.1236, 0.2164] |
| NusaX controlled eng | 9594 | 0.3525 [0.2795, 0.4074] | -0.2404 [-0.3825, -0.0672] | -0.5929 [-0.7422, -0.4140] |
| NusaX controlled ind | 9594 | -0.1342 [-0.2960, 0.0000] | -0.0293 [-0.1790, 0.0972] | 0.1049 [0.0000, 0.2516] |
| NusaX controlled jav | 9594 | 0.2929 [0.1000, 0.5438] | 0.2696 [-0.0505, 0.5633] | -0.0233 [-0.2938, 0.2270] |
| NusaX controlled mad | 9594 | -0.2454 [-0.4751, -0.0144] | 0.0462 [-0.1086, 0.1980] | 0.2916 [0.0571, 0.5191] |
| NusaX controlled min | 9594 | -0.0415 [-0.1844, 0.0632] | 0.2263 [0.0257, 0.4455] | 0.2678 [0.0872, 0.4502] |
| NusaX controlled nij | 9594 | -0.0636 [-0.2052, 0.0860] | -0.0737 [-0.2831, 0.1235] | -0.0101 [-0.2015, 0.1574] |
| NusaX controlled sun | 9594 | 0.1404 [0.0530, 0.2455] | 0.0315 [-0.1588, 0.2501] | -0.1089 [-0.3182, 0.1194] |
| NusaX official | 10000 | 0.0473 [0.0293, 0.0656] | 0.1061 [0.0805, 0.1327] | 0.0587 [0.0342, 0.0841] |
| NusaX official ace | 10000 | 0.0008 [-0.0467, 0.0503] | 0.0981 [0.0417, 0.1545] | 0.0973 [0.0443, 0.1497] |
| NusaX official ban | 10000 | 0.0412 [-0.0065, 0.0896] | 0.1022 [0.0485, 0.1587] | 0.0610 [0.0049, 0.1165] |
| NusaX official bbc | 10000 | 0.0387 [-0.0162, 0.0949] | 0.1912 [0.1274, 0.2549] | 0.1525 [0.0904, 0.2155] |
| NusaX official bjn | 10000 | 0.0237 [-0.0217, 0.0711] | 0.0909 [0.0420, 0.1415] | 0.0672 [0.0176, 0.1163] |
| NusaX official bug | 10000 | -0.0550 [-0.1072, -0.0024] | 0.1213 [0.0596, 0.1835] | 0.1763 [0.1110, 0.2420] |
| NusaX official eng | 10000 | 0.3068 [0.2561, 0.3562] | 0.0110 [-0.0346, 0.0570] | -0.2958 [-0.3528, -0.2380] |
| NusaX official ind | 10000 | -0.0498 [-0.0771, -0.0247] | 0.0327 [-0.0013, 0.0687] | 0.0825 [0.0447, 0.1230] |
| NusaX official jav | 10000 | 0.1463 [0.1031, 0.1920] | 0.1550 [0.1065, 0.2061] | 0.0087 [-0.0447, 0.0619] |
| NusaX official mad | 10000 | 0.0436 [-0.0037, 0.0914] | 0.1260 [0.0681, 0.1826] | 0.0824 [0.0279, 0.1366] |
| NusaX official min | 10000 | 0.0042 [-0.0328, 0.0411] | 0.0961 [0.0484, 0.1463] | 0.0919 [0.0420, 0.1423] |
| NusaX official nij | 10000 | 0.0798 [0.0287, 0.1316] | 0.1312 [0.0743, 0.1869] | 0.0514 [-0.0051, 0.1073] |
| NusaX official sun | 10000 | 0.0709 [0.0248, 0.1180] | 0.1465 [0.0951, 0.1995] | 0.0756 [0.0217, 0.1296] |
| IndoLEM controlled unrestricted | 10000 | 0.1154 [0.0805, 0.1496] | 0.0166 [-0.0162, 0.0499] | -0.0988 [-0.1334, -0.0633] |
| IndoLEM controlled polarity only | 10000 | 0.1180 [0.0878, 0.1484] | 0.0797 [0.0519, 0.1090] | -0.0383 [-0.0667, -0.0090] |
| IndoLEM official unrestricted | 10000 | 0.1144 [0.0809, 0.1488] | 0.0083 [-0.0235, 0.0408] | -0.1061 [-0.1408, -0.0719] |
| IndoLEM official polarity only | 10000 | 0.1210 [0.0915, 0.1511] | 0.0814 [0.0543, 0.1095] | -0.0396 [-0.0680, -0.0121] |
| PRDECT-ID controlled unrestricted | 10000 | 0.0397 [0.0341, 0.0456] | 0.0443 [0.0387, 0.0500] | 0.0046 [-0.0018, 0.0108] |
| PRDECT-ID controlled polarity only | 10000 | 0.0257 [0.0207, 0.0308] | 0.0251 [0.0202, 0.0302] | -0.0006 [-0.0063, 0.0050] |
| PRDECT-ID official unrestricted | 10000 | 0.0392 [0.0336, 0.0448] | 0.0440 [0.0383, 0.0497] | 0.0048 [-0.0016, 0.0110] |
| PRDECT-ID official polarity only | 10000 | 0.0254 [0.0205, 0.0304] | 0.0253 [0.0203, 0.0304] | -0.0001 [-0.0057, 0.0055] |

Individual percentile intervals use 10,000 paired connected-group draws
with seed 20261215. Draws missing a gold class are invalid. Gaps with intervals
covering zero are indistinguishable from sampling noise. No multiplicity adjustment.

## Neutral contribution to each pooled macro-F1 gap

| Population | N − M | N − C | M − C |
| --- | ---: | ---: | ---: |
| SmSA controlled | 0.0251 | 0.0523 | 0.0272 |
| SmSA official | 0.0227 | 0.0504 | 0.0277 |
| NusaX controlled | 0.0191 | 0.0686 | 0.0495 |
| NusaX official | 0.0130 | 0.0561 | 0.0430 |

Each entry is the difference in neutral F1 divided by three, in macro-F1 units.
The negative and positive contributions can reinforce or offset it.

## Ordering reversals across protocols

| Source and rule | N − M | N − C | M − C |
| --- | ---: | ---: | ---: |
| SmSA | none | none | none |
| NusaX | bbc, bjn, mad, min, nij | bug, eng, ind, nij | ace, jav, nij, sun |
| IndoLEM unrestricted | none | none | none |
| IndoLEM polarity only | none | none | none |
| PRDECT-ID unrestricted | none | none | none |
| PRDECT-ID polarity only | none | none | none |

Reversals use opposite signs of unrounded gaps. Ties are labeled separately.
A reversal alone cannot distinguish a real change from sampling noise.

## Shared errors

| Population | N & M | N & C | M & C | All | Same wrong label | Gold −/0/+ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SmSA controlled | 18 | 14 | 25 | 13 | 10 | 0/9/4 |
| SmSA official | 19 | 15 | 27 | 14 | 11 | 0/10/4 |
| NusaX controlled | 55 | 52 | 71 | 38 | 25 | 14/7/17 |
| NusaX official | 697 | 688 | 767 | 471 | 297 | 169/148/154 |
| IndoLEM controlled unrestricted | 294 | 241 | 281 | 217 | 177 | 101/0/116 |
| IndoLEM controlled polarity only | 48 | 48 | 94 | 32 | 32 | 13/0/19 |
| IndoLEM official unrestricted | 330 | 273 | 311 | 247 | 204 | 113/0/134 |
| IndoLEM official polarity only | 49 | 49 | 97 | 33 | 33 | 13/0/20 |
| PRDECT-ID controlled unrestricted | 111 | 123 | 233 | 88 | 67 | 32/0/56 |
| PRDECT-ID controlled polarity only | 42 | 44 | 90 | 34 | 34 | 8/0/26 |
| PRDECT-ID official unrestricted | 111 | 123 | 233 | 88 | 67 | 32/0/56 |
| PRDECT-ID official polarity only | 42 | 44 | 90 | 34 | 34 | 8/0/26 |

Pair counts include errors shared by all three. The final columns refer to all-three
errors. Binary gold has no neutral examples.

## Truncation and macro-F1 on common untruncated inputs

| Population | Truncated N/M/C | Common rows | Nuansa Base | mdhugol | Cardiff |
| --- | ---: | ---: | ---: | ---: | ---: |
| SmSA controlled | 6/0/1 | 486 | 0.9233 | 0.8852 | 0.8510 |
| SmSA official | 6/0/1 | 494 | 0.9221 | 0.8865 | 0.8509 |
| NusaX controlled | 0/0/0 | 396 | 0.6260 | 0.5887 | 0.5373 |
| NusaX official | 257/51/54 | 4543 | 0.7667 | 0.7141 | 0.6653 |
| IndoLEM controlled unrestricted | 2/0/0 | 961 | 0.6936 | 0.5800 | 0.6770 |
| IndoLEM controlled polarity only | 2/0/0 | 961 | 0.8893 | 0.7732 | 0.8096 |
| IndoLEM official unrestricted | 2/0/0 | 1009 | 0.6779 | 0.5653 | 0.6696 |
| IndoLEM official polarity only | 2/0/0 | 1009 | 0.8946 | 0.7753 | 0.8130 |
| PRDECT-ID controlled unrestricted | 144/28/49 | 5189 | 0.9764 | 0.9369 | 0.9316 |
| PRDECT-ID controlled polarity only | 144/28/49 | 5189 | 0.9871 | 0.9620 | 0.9619 |
| PRDECT-ID official unrestricted | 144/28/49 | 5256 | 0.9767 | 0.9377 | 0.9322 |
| PRDECT-ID official polarity only | 144/28/49 | 5256 | 0.9872 | 0.9625 | 0.9619 |
