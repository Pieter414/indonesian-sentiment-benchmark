# Track B · public results

B00 majority, B01 word and character TF-IDF, B02 IndoBERT, B03 IndoBERTweet,
B04 NusaBERT, B05 XLM-R, B06 ModernBERT, B07 mmBERT, B08 SEA-LION ModernBERT.
All encoders use the same controlled SmSA supervision. Each score averages
the metric across seeds 13, 37 and 71. The baselines each have one fit.
The two protocols share examples. IndoLEM uses fold 0; PRDECT-ID uses the full corpus.
Binary scores count neutral as an error unless marked forced. Keep tasks separate.

## Primary macro-F1

| Population | Rows | B00 | B01 | B02 | B03 | B04 | B05 | B06 | B07 | B08 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| SmSA official | 500 | 0.1959 | 0.7429 | 0.8783 | 0.9120 | 0.9050 | 0.8943 | 0.7023 | 0.8898 | 0.8260 |
| SmSA controlled | 492 | 0.1981 | 0.7457 | 0.8782 | 0.9116 | 0.9041 | 0.9036 | 0.7099 | 0.8903 | 0.8317 |
| NusaX official | 4800 | 0.1827 | 0.6953 | 0.6548 | 0.7158 | 0.7182 | 0.7372 | 0.6226 | 0.6949 | 0.6611 |
| NusaX controlled | 396 | 0.0556 | 0.5336 | 0.5324 | 0.6283 | 0.5710 | 0.6584 | 0.4915 | 0.5959 | 0.6088 |
| IndoLEM official | 1011 | 0.2277 | 0.5858 | 0.5648 | 0.5859 | 0.6089 | 0.5847 | 0.4656 | 0.5558 | 0.5196 |
| IndoLEM controlled | 963 | 0.2209 | 0.5939 | 0.5767 | 0.6001 | 0.6206 | 0.5966 | 0.4780 | 0.5679 | 0.5306 |
| PRDECT-ID official | 5400 | 0.3232 | 0.8315 | 0.9354 | 0.9443 | 0.9482 | 0.9405 | 0.7299 | 0.9245 | 0.8469 |
| PRDECT-ID controlled | 5333 | 0.3208 | 0.8308 | 0.9348 | 0.9438 | 0.9478 | 0.9402 | 0.7306 | 0.9237 | 0.8463 |

## Seed SD of macro-F1

| Population | B02 | B03 | B04 | B05 | B06 | B07 | B08 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| SmSA official | 0.0197 | 0.0034 | 0.0120 | 0.0136 | 0.0180 | 0.0208 | 0.0170 |
| SmSA controlled | 0.0197 | 0.0019 | 0.0111 | 0.0132 | 0.0194 | 0.0210 | 0.0158 |
| NusaX official | 0.0116 | 0.0070 | 0.0232 | 0.0028 | 0.0144 | 0.0112 | 0.0509 |
| NusaX controlled | 0.0266 | 0.0240 | 0.0097 | 0.0214 | 0.0185 | 0.0130 | 0.0125 |
| IndoLEM official | 0.0291 | 0.0193 | 0.0200 | 0.0160 | 0.0294 | 0.0202 | 0.0179 |
| IndoLEM controlled | 0.0310 | 0.0206 | 0.0176 | 0.0166 | 0.0315 | 0.0214 | 0.0176 |
| PRDECT-ID official | 0.0107 | 0.0060 | 0.0085 | 0.0051 | 0.0282 | 0.0039 | 0.0161 |
| PRDECT-ID controlled | 0.0107 | 0.0059 | 0.0087 | 0.0053 | 0.0268 | 0.0039 | 0.0169 |

## Encoder rank by mean (13, 37, 71)

| Population | B02 | B03 | B04 | B05 | B06 | B07 | B08 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| SmSA official | 5 (4,4,5) | 1 (2,1,1) | 2 (1,2,4) | 3 (3,3,3) | 7 (7,7,7) | 4 (5,5,2) | 6 (6,6,6) |
| SmSA controlled | 5 (4,4,5) | 1 (2,1,1) | 2 (1,2,4) | 3 (3,3,2) | 7 (7,7,7) | 4 (5,5,3) | 6 (6,6,6) |
| NusaX official | 6 (5,6,6) | 3 (2,3,3) | 2 (4,2,2) | 1 (1,1,1) | 7 (6,7,7) | 4 (3,5,4) | 5 (7,4,5) |
| NusaX controlled | 6 (6,6,7) | 2 (2,2,3) | 5 (5,5,4) | 1 (1,1,1) | 7 (7,7,6) | 4 (3,4,5) | 3 (4,3,2) |
| IndoLEM official | 4 (5,4,3) | 2 (4,3,2) | 1 (1,1,1) | 3 (2,2,4) | 7 (7,7,7) | 5 (3,5,5) | 6 (6,6,6) |
| IndoLEM controlled | 4 (5,4,3) | 2 (4,3,2) | 1 (1,1,1) | 3 (2,2,4) | 7 (7,7,7) | 5 (3,6,5) | 6 (6,5,6) |
| PRDECT-ID official | 4 (4,4,3) | 2 (1,3,2) | 1 (2,1,1) | 3 (3,2,4) | 7 (7,7,7) | 5 (5,5,5) | 6 (6,6,6) |
| PRDECT-ID controlled | 4 (4,4,3) | 2 (1,3,2) | 1 (2,1,1) | 3 (3,2,4) | 7 (7,7,7) | 5 (5,5,5) | 6 (6,6,6) |

Ranks use unrounded scores, with equal ranks for ties. Include every rank ≤3 in the top three.

## Observed first and second encoders

| Population | Pair | Gap [95% interval] / paired seed SD | Valid draws |
| --- | ---: | ---: | ---: |
| SmSA official | B03 − B04 | +0.0070 [-0.0119, +0.0260] / 0.0128 | 10000 |
| SmSA controlled | B03 − B04 | +0.0075 [-0.0123, +0.0280] / 0.0105 | 10000 |
| NusaX official | B05 − B04 | +0.0190 [+0.0037, +0.0340] / 0.0205 | 10000 |
| NusaX controlled | B05 − B03 | +0.0301 [-0.0427, +0.0977] / 0.0453 | 9594 |
| IndoLEM official | B04 − B03 | +0.0231 [+0.0027, +0.0440] / 0.0026 | 10000 |
| IndoLEM controlled | B04 − B03 | +0.0205 [+0.0001, +0.0411] / 0.0031 | 10000 |
| PRDECT-ID official | B04 − B03 | +0.0039 [-0.0006, +0.0083] / 0.0099 | 10000 |
| PRDECT-ID controlled | B04 − B03 | +0.0040 [-0.0006, +0.0086] / 0.0098 | 10000 |

These pairs were selected by observed rank. The intervals are descriptive, conditional on the
fitted models and unadjusted for selection or multiple comparisons. Use the same caution for
all language contrasts below. Resampling used 10,000 paired connected-group draws, seed 20261215.

## Official to controlled reversals

| Source | Reversed pairs out of 21 | Encoder pairs |
| --- | ---: | ---: |
| SmSA | 0 | — |
| NusaX | 4 | B03/B04, B04/B07, B04/B08, B07/B08 |
| IndoLEM | 0 | — |
| PRDECT-ID | 0 | — |

Only strictly opposite signs count. These changes can reflect filtering and sampling noise.

## NusaX macro-F1

| Protocol and language | B00 | B01 | B02 | B03 | B04 | B05 | B06 | B07 | B08 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| official pooled | 0.1827 | 0.6953 | 0.6548 | 0.7158 | 0.7182 | 0.7372 | 0.6226 | 0.6949 | 0.6611 |
| official ind | 0.1827 | 0.8601 | 0.9005 | 0.9146 | 0.8965 | 0.8963 | 0.7741 | 0.9055 | 0.8932 |
| official ace | 0.1827 | 0.6387 | 0.6457 | 0.6815 | 0.6385 | 0.7093 | 0.5762 | 0.6662 | 0.5617 |
| official ban | 0.1827 | 0.7166 | 0.7144 | 0.7384 | 0.7059 | 0.7322 | 0.6189 | 0.6953 | 0.6388 |
| official bjn | 0.1827 | 0.7627 | 0.7622 | 0.7918 | 0.7349 | 0.7889 | 0.6931 | 0.7607 | 0.7256 |
| official bug | 0.1827 | 0.5274 | 0.3327 | 0.3628 | 0.5171 | 0.4900 | 0.4992 | 0.3220 | 0.3099 |
| official eng | 0.1827 | 0.4309 | 0.4370 | 0.7822 | 0.6911 | 0.8832 | 0.6023 | 0.8928 | 0.8665 |
| official jav | 0.1827 | 0.7826 | 0.8050 | 0.8712 | 0.8476 | 0.8222 | 0.6660 | 0.8505 | 0.8261 |
| official mad | 0.1827 | 0.7014 | 0.5693 | 0.6361 | 0.6989 | 0.7037 | 0.5915 | 0.5842 | 0.5170 |
| official min | 0.1827 | 0.7921 | 0.7921 | 0.7849 | 0.7875 | 0.8107 | 0.7000 | 0.7678 | 0.7265 |
| official nij | 0.1827 | 0.7499 | 0.6487 | 0.6853 | 0.6768 | 0.6874 | 0.5667 | 0.6692 | 0.6191 |
| official sun | 0.1827 | 0.7198 | 0.7090 | 0.7867 | 0.8020 | 0.7845 | 0.5827 | 0.6792 | 0.7428 |
| official bbc | 0.1827 | 0.6165 | 0.4283 | 0.5034 | 0.5635 | 0.4802 | 0.5437 | 0.4643 | 0.3678 |
| official equal | 0.1827 | 0.6916 | 0.6454 | 0.7116 | 0.7134 | 0.7324 | 0.6179 | 0.6881 | 0.6496 |
| controlled pooled | 0.0556 | 0.5336 | 0.5324 | 0.6283 | 0.5710 | 0.6584 | 0.4915 | 0.5959 | 0.6088 |
| controlled ind | 0.0556 | 0.6684 | 0.8278 | 0.9190 | 0.8347 | 0.9140 | 0.5604 | 0.8592 | 0.8175 |
| controlled ace | 0.0556 | 0.4104 | 0.3155 | 0.5863 | 0.4066 | 0.5940 | 0.3704 | 0.4811 | 0.4538 |
| controlled ban | 0.0556 | 0.5516 | 0.4917 | 0.5129 | 0.5884 | 0.4877 | 0.4888 | 0.4358 | 0.5066 |
| controlled bjn | 0.0556 | 0.5944 | 0.5310 | 0.6356 | 0.5999 | 0.5963 | 0.6134 | 0.5712 | 0.6378 |
| controlled bug | 0.0556 | 0.4849 | 0.3485 | 0.3002 | 0.3363 | 0.4640 | 0.3374 | 0.3043 | 0.3930 |
| controlled eng | 0.0556 | 0.3560 | 0.2952 | 0.7038 | 0.5461 | 0.8238 | 0.4903 | 0.8140 | 0.8215 |
| controlled jav | 0.0556 | 0.6273 | 0.6398 | 0.7928 | 0.6918 | 0.6871 | 0.6091 | 0.8043 | 0.8143 |
| controlled mad | 0.0556 | 0.5020 | 0.4418 | 0.4153 | 0.4787 | 0.6237 | 0.4367 | 0.4457 | 0.5040 |
| controlled min | 0.0556 | 0.5430 | 0.6376 | 0.7789 | 0.7002 | 0.8213 | 0.5887 | 0.4379 | 0.5091 |
| controlled nij | 0.0556 | 0.5328 | 0.5026 | 0.4909 | 0.3159 | 0.5810 | 0.3217 | 0.5227 | 0.4759 |
| controlled sun | 0.0556 | 0.5311 | 0.5829 | 0.5853 | 0.6595 | 0.5092 | 0.4768 | 0.4892 | 0.6198 |
| controlled bbc | 0.0556 | 0.4876 | 0.4434 | 0.4695 | 0.4063 | 0.4865 | 0.4238 | 0.4764 | 0.4782 |
| controlled equal | 0.0556 | 0.5241 | 0.5048 | 0.5992 | 0.5470 | 0.6324 | 0.4765 | 0.5535 | 0.5859 |

‘Equal’ is the mean of 12 language scores. The controlled set has 33 connected groups,
including three positive groups. Translations do not measure natural code mixing.

## NusaX contrasts: gap [95% interval] / paired seed SD

| Protocol and language | Valid draws | B04 − B02 | B07 − B05 | B08 − B03 |
| --- | ---: | ---: | ---: | ---: |
| official pooled | 10000 | +0.0634 [+0.0488, +0.0784] / 0.0252 | -0.0423 [-0.0587, -0.0263] / 0.0129 | -0.0547 [-0.0688, -0.0408] / 0.0515 |
| official ind | 10000 | -0.0040 [-0.0194, +0.0111] / 0.0083 | +0.0092 [-0.0076, +0.0269] / 0.0102 | -0.0214 [-0.0389, -0.0056] / 0.0147 |
| official ace | 10000 | -0.0073 [-0.0431, +0.0287] / 0.0229 | -0.0431 [-0.0821, -0.0037] / 0.0360 | -0.1198 [-0.1597, -0.0806] / 0.0603 |
| official ban | 10000 | -0.0085 [-0.0422, +0.0272] / 0.0454 | -0.0370 [-0.0689, -0.0046] / 0.0107 | -0.0996 [-0.1369, -0.0624] / 0.0629 |
| official bjn | 10000 | -0.0273 [-0.0609, +0.0069] / 0.0616 | -0.0281 [-0.0579, +0.0022] / 0.0160 | -0.0663 [-0.1039, -0.0289] / 0.0420 |
| official bug | 10000 | +0.1844 [+0.1487, +0.2192] / 0.1126 | -0.1680 [-0.2122, -0.1241] / 0.0419 | -0.0530 [-0.0872, -0.0178] / 0.1950 |
| official eng | 10000 | +0.2541 [+0.2147, +0.2941] / 0.0741 | +0.0097 [-0.0097, +0.0298] / 0.0119 | +0.0844 [+0.0539, +0.1163] / 0.0063 |
| official jav | 10000 | +0.0426 [+0.0099, +0.0770] / 0.0142 | +0.0283 [-0.0041, +0.0615] / 0.0120 | -0.0451 [-0.0756, -0.0144] / 0.0276 |
| official mad | 10000 | +0.1295 [+0.0922, +0.1678] / 0.0278 | -0.1196 [-0.1616, -0.0781] / 0.0419 | -0.1191 [-0.1587, -0.0797] / 0.1040 |
| official min | 10000 | -0.0046 [-0.0323, +0.0232] / 0.0236 | -0.0429 [-0.0773, -0.0085] / 0.0025 | -0.0585 [-0.0937, -0.0231] / 0.0545 |
| official nij | 10000 | +0.0281 [-0.0130, +0.0693] / 0.0296 | -0.0182 [-0.0570, +0.0213] / 0.0298 | -0.0662 [-0.1097, -0.0231] / 0.0561 |
| official sun | 10000 | +0.0930 [+0.0575, +0.1291] / 0.0278 | -0.1053 [-0.1437, -0.0672] / 0.0072 | -0.0439 [-0.0772, -0.0111] / 0.0261 |
| official bbc | 10000 | +0.1353 [+0.0979, +0.1715] / 0.0543 | -0.0158 [-0.0560, +0.0237] / 0.0203 | -0.1356 [-0.1757, -0.0953] / 0.1520 |
| controlled pooled | 9594 | +0.0386 [-0.0338, +0.1117] / 0.0362 | -0.0625 [-0.1235, +0.0024] / 0.0344 | -0.0196 [-0.0988, +0.0498] / 0.0361 |
| controlled ind | 9594 | +0.0069 [-0.0730, +0.1417] / 0.0076 | -0.0549 [-0.1750, +0.0333] / 0.0451 | -0.1015 [-0.2162, -0.0297] / 0.0374 |
| controlled ace | 9594 | +0.0912 [-0.0302, +0.1941] / 0.1862 | -0.1128 [-0.3729, +0.1303] / 0.1997 | -0.1326 [-0.2561, -0.0066] / 0.1139 |
| controlled ban | 9594 | +0.0968 [-0.0825, +0.2345] / 0.1797 | -0.0519 [-0.1503, +0.0443] / 0.0514 | -0.0063 [-0.1443, +0.1219] / 0.0719 |
| controlled bjn | 9594 | +0.0688 [-0.1061, +0.2467] / 0.0377 | -0.0251 [-0.1065, +0.0539] / 0.0554 | +0.0023 [-0.1355, +0.1401] / 0.0687 |
| controlled bug | 9594 | -0.0121 [-0.1430, +0.1169] / 0.0914 | -0.1597 [-0.2722, -0.0295] / 0.0387 | +0.0928 [+0.0033, +0.1737] / 0.0211 |
| controlled eng | 9594 | +0.2509 [+0.0997, +0.3639] / 0.1880 | -0.0098 [-0.0516, +0.0267] / 0.0472 | +0.1177 [-0.0255, +0.2929] / 0.0313 |
| controlled jav | 9594 | +0.0521 [-0.0831, +0.2399] / 0.0099 | +0.1173 [-0.0514, +0.3289] / 0.0567 | +0.0215 [-0.1437, +0.2511] / 0.0220 |
| controlled mad | 9594 | +0.0369 [-0.1011, +0.1624] / 0.1799 | -0.1781 [-0.3836, +0.0694] / 0.0416 | +0.0888 [-0.0974, +0.2436] / 0.1184 |
| controlled min | 9594 | +0.0626 [-0.1119, +0.2583] / 0.0362 | -0.3834 [-0.5244, -0.2210] / 0.0320 | -0.2698 [-0.4441, -0.0631] / 0.0534 |
| controlled nij | 9594 | -0.1867 [-0.3050, -0.0517] / 0.1261 | -0.0583 [-0.2051, +0.0815] / 0.1616 | -0.0150 [-0.2006, +0.1794] / 0.0622 |
| controlled sun | 9594 | +0.0766 [-0.0937, +0.2433] / 0.0918 | -0.0200 [-0.1547, +0.1259] / 0.0664 | +0.0345 [-0.1185, +0.1700] / 0.0858 |
| controlled bbc | 9594 | -0.0372 [-0.1114, +0.0329] / 0.0617 | -0.0101 [-0.1122, +0.0953] / 0.0122 | +0.0087 [-0.1307, +0.1400] / 0.1253 |

## Binary label space

| Population | Family | Neutral rate | Unrestricted F1 | Forced F1 | Δ F1 | Forced correct / wrong | Correct among forced |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| IndoLEM official | B00 | 0.0000 | 0.2277 | 0.2277 | 0.0000 | — | — |
| IndoLEM official | B01 | 0.2700 | 0.5858 | 0.6725 | 0.0867 | 175 / 98 | 0.6410 |
| IndoLEM official | B02 | 0.3406 | 0.5648 | 0.7052 | 0.1404 | 694 / 339 | 0.6718 |
| IndoLEM official | B03 | 0.3656 | 0.5859 | 0.7811 | 0.1952 | 837 / 272 | 0.7547 |
| IndoLEM official | B04 | 0.3106 | 0.6089 | 0.7310 | 0.1220 | 639 / 303 | 0.6783 |
| IndoLEM official | B05 | 0.3267 | 0.5847 | 0.7161 | 0.1314 | 646 / 345 | 0.6519 |
| IndoLEM official | B06 | 0.3617 | 0.4656 | 0.5737 | 0.1081 | 581 / 516 | 0.5296 |
| IndoLEM official | B07 | 0.3412 | 0.5558 | 0.7002 | 0.1444 | 664 / 371 | 0.6415 |
| IndoLEM official | B08 | 0.3449 | 0.5196 | 0.6473 | 0.1277 | 667 / 379 | 0.6377 |
| IndoLEM controlled | B00 | 0.0000 | 0.2209 | 0.2209 | 0.0000 | — | — |
| IndoLEM controlled | B01 | 0.2565 | 0.5939 | 0.6725 | 0.0786 | 158 / 89 | 0.6397 |
| IndoLEM controlled | B02 | 0.3181 | 0.5767 | 0.7075 | 0.1308 | 625 / 294 | 0.6801 |
| IndoLEM controlled | B03 | 0.3399 | 0.6001 | 0.7824 | 0.1823 | 749 / 233 | 0.7627 |
| IndoLEM controlled | B04 | 0.2866 | 0.6206 | 0.7291 | 0.1085 | 557 / 271 | 0.6727 |
| IndoLEM controlled | B05 | 0.3029 | 0.5966 | 0.7172 | 0.1206 | 575 / 300 | 0.6571 |
| IndoLEM controlled | B06 | 0.3385 | 0.4780 | 0.5767 | 0.0987 | 526 / 452 | 0.5378 |
| IndoLEM controlled | B07 | 0.3174 | 0.5679 | 0.6979 | 0.1300 | 582 / 335 | 0.6347 |
| IndoLEM controlled | B08 | 0.3212 | 0.5306 | 0.6434 | 0.1128 | 584 / 344 | 0.6293 |
| PRDECT-ID official | B00 | 0.0000 | 0.3232 | 0.3232 | 0.0000 | — | — |
| PRDECT-ID official | B01 | 0.0596 | 0.8315 | 0.8476 | 0.0161 | 223 / 99 | 0.6925 |
| PRDECT-ID official | B02 | 0.0378 | 0.9354 | 0.9479 | 0.0125 | 490 / 122 | 0.8007 |
| PRDECT-ID official | B03 | 0.0269 | 0.9443 | 0.9546 | 0.0103 | 371 / 64 | 0.8529 |
| PRDECT-ID official | B04 | 0.0360 | 0.9482 | 0.9615 | 0.0132 | 492 / 91 | 0.8439 |
| PRDECT-ID official | B05 | 0.0298 | 0.9405 | 0.9511 | 0.0107 | 404 / 79 | 0.8364 |
| PRDECT-ID official | B06 | 0.1149 | 0.7299 | 0.7599 | 0.0301 | 1156 / 706 | 0.6208 |
| PRDECT-ID official | B07 | 0.0471 | 0.9245 | 0.9355 | 0.0110 | 535 / 228 | 0.7012 |
| PRDECT-ID official | B08 | 0.1014 | 0.8469 | 0.8806 | 0.0337 | 1233 / 409 | 0.7509 |
| PRDECT-ID controlled | B00 | 0.0000 | 0.3208 | 0.3208 | 0.0000 | — | — |
| PRDECT-ID controlled | B01 | 0.0600 | 0.8308 | 0.8469 | 0.0160 | 221 / 99 | 0.6906 |
| PRDECT-ID controlled | B02 | 0.0381 | 0.9348 | 0.9474 | 0.0126 | 489 / 121 | 0.8016 |
| PRDECT-ID controlled | B03 | 0.0271 | 0.9438 | 0.9542 | 0.0104 | 370 / 64 | 0.8525 |
| PRDECT-ID controlled | B04 | 0.0362 | 0.9478 | 0.9611 | 0.0132 | 488 / 91 | 0.8428 |
| PRDECT-ID controlled | B05 | 0.0302 | 0.9402 | 0.9509 | 0.0108 | 404 / 79 | 0.8364 |
| PRDECT-ID controlled | B06 | 0.1159 | 0.7306 | 0.7610 | 0.0304 | 1153 / 701 | 0.6219 |
| PRDECT-ID controlled | B07 | 0.0476 | 0.9237 | 0.9346 | 0.0110 | 533 / 228 | 0.7004 |
| PRDECT-ID controlled | B08 | 0.1023 | 0.8463 | 0.8804 | 0.0341 | 1228 / 409 | 0.7502 |

The final two columns pool previously neutral decisions across fits within each family.
A dash means no changes or fewer than five correct or incorrect forced decisions.

## Exploratory binary gaps: IndoBERTweet minus NusaBERT

| Population | Rule | Seeds 13, 37, 71 | Pooled gap | Valid draws | Gap with ? minus gap without ? | Valid draws |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| IndoLEM official | unrestricted | -0.0219, -0.0260, -0.0213 | -0.0231 [-0.0440, -0.0027] / 0.0026 | 10000 | -0.0719 [-0.1340, -0.0091] / 0.0423 | 10000 |
| IndoLEM official | polarity_only | +0.0882, +0.0104, +0.0518 | +0.0501 [+0.0316, +0.0693] / 0.0389 | 10000 | -0.0039 [-0.0559, +0.0498] / 0.0368 | 10000 |
| IndoLEM controlled | unrestricted | -0.0238, -0.0201, -0.0177 | -0.0205 [-0.0411, -0.0001] / 0.0031 | 10000 | -0.0812 [-0.1476, -0.0182] / 0.0362 | 10000 |
| IndoLEM controlled | polarity_only | +0.0908, +0.0140, +0.0552 | +0.0533 [+0.0339, +0.0731] / 0.0384 | 10000 | -0.0116 [-0.0653, +0.0414] / 0.0375 | 10000 |
| PRDECT-ID official | unrestricted | +0.0069, -0.0124, -0.0061 | -0.0039 [-0.0083, +0.0006] / 0.0099 | 10000 | -0.0353 [-0.0529, -0.0182] / 0.0419 | 10000 |
| PRDECT-ID official | polarity_only | -0.0007, -0.0169, -0.0030 | -0.0069 [-0.0111, -0.0026] / 0.0088 | 10000 | -0.0371 [-0.0545, -0.0202] / 0.0362 | 10000 |
| PRDECT-ID controlled | unrestricted | +0.0069, -0.0122, -0.0065 | -0.0040 [-0.0086, +0.0006] / 0.0098 | 10000 | -0.0366 [-0.0545, -0.0194] / 0.0418 | 10000 |
| PRDECT-ID controlled | polarity_only | -0.0007, -0.0166, -0.0032 | -0.0068 [-0.0113, -0.0026] / 0.0086 | 10000 | -0.0383 [-0.0562, -0.0208] / 0.0363 | 10000 |

This pair was selected after observing the rankings. Entries show macro-F1 differences
[95% paired group interval] / paired seed SD. Each interval concerns one scoring rule.
The question contrast measures whether the model gap differs by punctuation.

## Indonesian surface cues

| Population | Cue | Rows | Negative gold share | Neutral rate | Primary F1 | Forced F1 | Correct among forced |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| SmSA official | question word | 68 / 432 | 0.6324 / 0.3727 | 0.0539 / 0.1353 | 0.8190 / 0.8610 | — / — | — / — |
| SmSA official | contrast | 88 / 412 | 0.7386 / 0.3374 | 0.0514 / 0.1397 | 0.8763 / 0.8531 | — / — | — / — |
| SmSA controlled | question word | 68 / 424 | 0.6324 / 0.3797 | 0.0539 / 0.1269 | 0.8190 / 0.8648 | — / — | — / — |
| NusaX official | contrast | 86 / 314 | 0.4767 / 0.3567 | 0.0742 / 0.2257 | 0.8447 / 0.8876 | — / — | — / — |
| IndoLEM official | ? | 182 / 829 | 0.5604 / 0.7370 | 0.4772 / 0.3119 | 0.4255 / 0.5822 | 0.6273 / 0.7076 | 0.6557 / 0.6506 |
| IndoLEM official | question word | 54 / 957 | 0.7407 / 0.7032 | 0.2778 / 0.3452 | 0.4951 / 0.5575 | 0.5897 / 0.6969 | 0.7175 / 0.6489 |
| IndoLEM official | contrast | 178 / 833 | 0.7584 / 0.6939 | 0.0894 / 0.3955 | 0.6561 / 0.5284 | 0.6769 / 0.6967 | 0.5988 / 0.6544 |
| IndoLEM controlled | ? | 170 / 793 | 0.5706 / 0.7478 | 0.4597 / 0.2874 | 0.4380 / 0.5934 | 0.6288 / 0.7069 | 0.6587 / 0.6513 |
| IndoLEM controlled | question word | 53 / 910 | 0.7547 / 0.7143 | 0.2821 / 0.3199 | 0.5024 / 0.5699 | 0.5962 / 0.6967 | 0.7166 / 0.6499 |
| IndoLEM controlled | contrast | 177 / 786 | 0.7627 / 0.7061 | 0.0850 / 0.3702 | 0.6578 / 0.5419 | 0.6748 / 0.6974 | 0.5918 / 0.6564 |
| PRDECT-ID official | ? | 828 / 4572 | 0.3080 / 0.5612 | 0.0309 / 0.0609 | 0.8524 / 0.9020 | 0.8571 / 0.9212 | 0.5642 / 0.7493 |
| PRDECT-ID official | question word | 210 / 5190 | 0.9143 / 0.5066 | 0.0288 / 0.0574 | 0.8303 / 0.8946 | 0.8324 / 0.9124 | 0.7717 / 0.7329 |
| PRDECT-ID official | contrast | 984 / 4416 | 0.7470 / 0.4724 | 0.0338 / 0.0613 | 0.8449 / 0.8991 | 0.8537 / 0.9181 | 0.7421 / 0.7327 |
| PRDECT-ID official | short / long | 708 / 2753 | 0.4562 / 0.5877 | 0.0606 / 0.0406 | 0.8588 / 0.9070 | 0.8754 / 0.9185 | 0.6870 / 0.7397 |
| PRDECT-ID official | short / long, common | 708 / 2734 | 0.4562 / 0.5860 | 0.0606 / 0.0408 | 0.8588 / 0.9065 | 0.8754 / 0.9181 | 0.6870 / 0.7394 |
| PRDECT-ID controlled | ? | 797 / 4536 | 0.3199 / 0.5642 | 0.0315 / 0.0612 | 0.8535 / 0.9014 | 0.8583 / 0.9207 | 0.5636 / 0.7491 |
| PRDECT-ID controlled | question word | 210 / 5123 | 0.9143 / 0.5118 | 0.0288 / 0.0579 | 0.8303 / 0.8943 | 0.8324 / 0.9122 | 0.7717 / 0.7329 |
| PRDECT-ID controlled | contrast | 982 / 4351 | 0.7464 / 0.4783 | 0.0338 / 0.0619 | 0.8448 / 0.8989 | 0.8537 / 0.9182 | 0.7421 / 0.7327 |
| PRDECT-ID controlled | short / long | 694 / 2725 | 0.4582 / 0.5930 | 0.0613 / 0.0409 | 0.8586 / 0.9065 | 0.8754 / 0.9181 | 0.6853 / 0.7405 |
| PRDECT-ID controlled | short / long, common | 694 / 2706 | 0.4582 / 0.5913 | 0.0613 / 0.0412 | 0.8586 / 0.9061 | 0.8754 / 0.9177 | 0.6853 / 0.7403 |

Cells show present / absent or short (≤4 words or numbers) / long (≥12).
Neutral rates and F1 average seven encoder families equally. The last column pools choices
across all 21 fits with the same suppression as above. Three-class tasks have no forced scores.
The common length comparison appears only when truncation changes membership.
Question and contrast markers can overlap. They cannot establish communicative intent.
Both sides require at least 20 rows and five groups per class in this export.

## Macro-F1 by context coverage

| Population | Rows | B02 | B03 | B04 | B05 | B06 | B07 | B08 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| SmSA official common | 500 | 0.8783 | 0.9120 | 0.9050 | 0.8943 | 0.7023 | 0.8898 | 0.8260 |
| SmSA controlled common | 492 | 0.8782 | 0.9116 | 0.9041 | 0.9036 | 0.7099 | 0.8903 | 0.8317 |
| NusaX official common | 4800 | 0.6548 | 0.7158 | 0.7182 | 0.7372 | 0.6226 | 0.6949 | 0.6611 |
| NusaX controlled common | 396 | 0.5324 | 0.6283 | 0.5710 | 0.6584 | 0.4915 | 0.5959 | 0.6088 |
| IndoLEM official common | 1011 | 0.5648 | 0.5859 | 0.6089 | 0.5847 | 0.4656 | 0.5558 | 0.5196 |
| IndoLEM controlled common | 963 | 0.5767 | 0.6001 | 0.6206 | 0.5966 | 0.4780 | 0.5679 | 0.5306 |
| PRDECT-ID official common | 5381 | 0.9353 | 0.9442 | 0.9481 | 0.9402 | 0.7292 | 0.9242 | 0.8464 |
| PRDECT-ID controlled common | 5314 | 0.9347 | 0.9437 | 0.9477 | 0.9399 | 0.7298 | 0.9234 | 0.8459 |

Common means untruncated for every tokenizer. Other rows have at least one truncation.
This export omits subsets with fewer than 20 rows or five examples of each class.

## Provenance

269,353 predictions, 434,585 scored entries before sensitivity analyses.
GPU 0: 0.1153 h. GPU 1: 0.1139 h.
Total: 0.2292 GPU-hours. GPU phase: 6.92 minutes.

Specification SHA-256: `5f01b5bbc729758de24dd230ccf78a1c60fbdd9f02b5f5c8b2b5bda92c7b2dca`.

Execution SHA-256: `c2aa75073a8984020cf8cd2ee999ee22ee61db875cf226068c0916f348f2fb65`.

Scores SHA-256: `612d613daa8b011b2bf32a0beb336de6d0e72981d1b8075665d8a78933cb51de`.
