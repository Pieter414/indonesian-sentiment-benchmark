# Phase 5B: Which public comments could support C1?

[Stage 5](05-independent-benchmark.md) · [Acquisition rules](05-natural-acquisition.md) · [Stage 4 closeout](../../research/experiment_log.md#p04e--stage-4-closeout--2026-12-16)

**2026-12-26 · C1 pending.** The researcher confirmed [IGAR v3 authorization](../../research/decisions.md#2026-12-26--d24--igar-authorization-and-archive-verification). No source yet qualifies for the draw. The other leads and the [buyer acquisition plan](05-buyer-acquisition.md) remain on hold.

## IGAR v3 review

**Authorization complete per researcher. Sampling eligibility pending.** No further permission request is planned. The authorization documents and their scope stay private. The initial documentation review below used published methods and terms. The subsequent integrity check covered the supplied archive.

**Integrity check, 2026-12-26.** The [publisher record](https://data.mendeley.com/public-api/datasets/7zryc6k76z?version=3) identifies DOI `10.17632/7zryc6k76z.3`. All five files matched the [version 3 manifest](https://data.mendeley.com/public-api/datasets/7zryc6k76z/files?folder_id=root&version=3). The check compared the complete set of file names and uncompressed sizes under one common parent. It streamed each ZIP member through `hashlib.file_digest(stream, "sha256")` and compared the result with `content_details.sha256_hash`. All ZIP CRC checks passed. No files were written to disk, no rows were parsed and no archive content was sent externally.

| Question | Evidence checked on 2026-12-26 | What remains open |
| --- | --- | --- |
| What does the deposit permit? | The [DataCite record for 10.17632/7zryc6k76z.3](https://api.datacite.org/dois/10.17632/7zryc6k76z.3) lists open access and CC BY 4.0. [Section 2](https://creativecommons.org/licenses/by/4.0/legalcode.en) limits the grant to rights the licensor controls. | Preserve author credit, version, license link and changes. Apply the terms recorded for this revision to each proposed use. |
| How were reviews obtained? | [Isnan and Pardamean, methods and Algorithm 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC13054429/) describe scraping six government apps on Google Play, newest first, Indonesian locale, without a rating filter. They report retrieval on 15 September 2025 and timestamps spanning 2012 to March 2023. | The prose specifies 100,000 reviews and the algorithm 200,000 with continuation. Clarify the effective limits, stopping rules, coverage by app, and gap between the last timestamp and retrieval. Locale alone cannot establish language. |
| Can existing labels replace review? | The [paper](https://doi.org/10.1016/j.dib.2026.112708) describes labels based on star ratings and VADER labels based on English translations. | Neither measures independent human judgments of the Indonesian text. Exclude ratings and existing labels from sampling, model inputs and reviewer packets. Verify that original wording and punctuation survive. |
| Can the study protect people and group related texts? | The authors report removing names, review IDs and replies. Free text can still disclose health or service details. Removal of IDs complicates grouping. | Ask how to link edits and repeated exports without identities. Document masking, restricted access, retention, withdrawal and deletion. Keep unresolved groups out of the draw. |
| Could this establish generalization? | The source covers government apps. [Domain assignment](05-natural-acquisition.md#define-the-sampling-frame) depends on the subject of each eligible comment. | The deposit cannot establish five-domain coverage. Overlap with earlier benchmarks and model exposure remain unknown. Apply the [independence checks](#independence-against-the-four-source-freeze) only after authorization. |

The [Google terms for Indonesia](https://policies.google.com/terms?hl=en&gl=ID) require permission or another lawful basis for use of others' content. The [Indonesian Play terms](https://play.google.com/intl/en_id/about/play-terms/index.html) restrict collection of personal data, including account names. These current terms alone cannot establish what governed collection in 2025. The authors' ethics statement covers their study.

### Synthetic feasibility check

On 2026-12-26 the [audit demonstration](05-igar-feasibility.md) passed
[synthetic tests](../../tests/test_igar.py) for coverage by app and month,
repeated wording, archive validation and replay. It did not parse IGAR rows.
Before planning a real audit, verify which v3 files contain original reviews,
the app and date fields, and any documented links between exports. Keep
sampling eligibility and independence pending.

### Request to the IGAR depositors

Archived draft from before D24. Retain the methods questions for reference. No outreach is due.

> **Subjek: Permohonan klarifikasi dokumentasi IGAR versi 3 untuk penelitian sentimen**
>
> Yth. Tim Peneliti IGAR,
>
> Kami sedang menilai kelayakan IGAR versi 3 (DOI 10.17632/7zryc6k76z.3) untuk penelitian sentimen dalam bahasa Indonesia. Mohon hanya mengirimkan tautan dokumentasi atau keterangan tertulis, tanpa berkas data, kutipan ulasan, atau identitas pengguna.
>
> 1. Apa dasar izin pengumpulan ulasan Google Play dan penggunaan ulang teks oleh peneliti lain? Apakah cakupannya mencakup penyimpanan terbatas, penyamaran identitas, pemeriksaan duplikasi, anotasi ulang oleh dua penilai dan satu penengah, evaluasi luring, serta pelaporan agregat? Apa ketentuan masa simpan dan penghapusan?
> 2. Pengambilan dilakukan pada September 2025, tetapi rentang ulasan berakhir pada Maret 2023. Bagaimana rentang ini ditentukan? Berapa batas efektif per aplikasi, mengingat uraian metode menyebut 100.000 dan Algoritme 1 menyebut 200.000? Kapan pengambilan lanjutan dihentikan?
> 3. Apakah ejaan, emoji, dan tanda baca asli dipertahankan? Bagaimana bahasa ulasan dipastikan? Apakah ada penyaringan atau perubahan teks sebelum rilis?
> 4. Setelah ID ulasan dihapus, bagaimana kami dapat mengelompokkan revisi dan salinan ulasan yang sama tanpa mengidentifikasi pengguna?
>
> Terima kasih atas bantuannya.

### Institutional review before access

Archived scope summary. Check the private determination if a future use extends beyond the approved scope.

> Kami mengusulkan penggunaan terbatas ulasan aplikasi pemerintah untuk menilai sentimen penulis. Teks dapat memuat informasi kesehatan atau layanan publik. Kami belum mengakses ulasan. Apakah diperlukan persetujuan etik atau peninjauan privasi sebelum akses? Mohon tetapkan dasar penggunaan, peran yang boleh mengakses teks, lokasi penyimpanan, prosedur penyamaran, masa simpan, penanganan penarikan dan penghapusan, serta batas pelaporan agregat. Kami tidak mengusulkan publikasi teks atau pengiriman teks ke layanan eksternal.

Keep written responses in the private [revision register](05-natural-acquisition.md#screen-a-corpus-revision). Record each authority, evidence date, permitted operations, restrictions, retention deadline and next review. Missing or conflicting rights keep access on hold. Even documented permission only permits the specified work. A separate review must establish frame eligibility and staffing before sampling.

## Five-domain coverage

[D25](../../research/decisions.md#2026-12-26--d25--early-findings-for-the-blog) defers all five leads, including the IGAR review. The questions below apply when source work resumes.

| C1 domain, in assignment order | Best lead for documentation follow-up | What would settle the first open question? |
| --- | --- | --- |
| Delivery and customer service | [Berrybenka for conversations](05-buyer-acquisition.md#customer-service-conversations), Compass for reviews | Verify that original customer turns survive and that the company can authorize reuse. Check Compass separately for platform rights and prior use. |
| Buyer interactions | [Marketplace Comment, then KASKUS](05-buyer-acquisition.md#buyer-interactions) | A field dictionary showing original individual messages, author roles, channel and session or thread keys. Counts, conversion features and seller replies alone do not qualify. |
| App and service reviews | IGAR v3 | An explanation of the review window and how to group edits or repeat exports after removal of review IDs. |
| Product reviews | Bittersweet by Najla v1 | Platform-specific permissions and the rules for removing irrelevant and incomplete comments. |
| General social media | Indonesia Lawyers Club v1 | Collection method, reply linkage and authority to retain a fixed private snapshot. |

These are possible sources, not domain assignments. A delivery complaint in a product review belongs to delivery. A product review with a seller reply does not by itself establish a buyer exchange. [Assign one domain](05-natural-acquisition.md#define-the-sampling-frame) before sampling. Keep questions and factual statements. Do not select by rating, previous labels, criticism targets or model scores.

## Eligibility matrix

The links point to repository metadata and published methods. Collection details are depositor reports unless a paper is cited. Risks and missing evidence are this review's assessment. An issue date is not a collection date. The source screen used no corpus files, previews or private submissions.

Under [F1](05-natural-acquisition.md#screen-a-corpus-revision), **pending** means evidence is missing. **Ineligible** means the specified material fails a requirement. **Supplementary only** requires a permitted descriptive use outside C1. **Eligible** requires written authorization, review of the authorized frame and all independence checks. None of the pending or rejected entries grants permission to obtain text.

The license column describes the deposit. **BY**, **BY-NC** and **BY-NC-ND** refer to Creative Commons 4.0. The [rights review](#what-the-licenses-cover) applies to every row. For every new candidate, training, development and test exposure of the project's exact checkpoints remains unknown unless noted. The last column distinguishes prior uses and overlap risks from confirmed source lineage.

### Delivery and customer service

| Source and disposition | Reported origin and frame | Reannotation and privacy | Independence and prior use |
| --- | --- | --- | --- |
| [MICCS Indonesian test sets](https://aclanthology.org/2026.emnlp-industry.121/), He et al. · **Ineligible** | [Section 3.2](https://aclanthology.org/2026.emnlp-industry.121.pdf) describes paired machine translations and professional localizations of Spanish logistics queries. The authors selected source queries on which two models agreed with the reference. | Both Indonesian versions fail the original-language requirement. No access requested. | The paired versions share source items. The original customer logs do not establish Indonesian authorship of either version. |
| [Compass footwear](https://api.datacite.org/dois/10.5281/zenodo.24687426), Prameswari & Puspita · **Pending** | Apify, Tokopedia, 29 Nov 2026, newest first. Four listings chosen in light of ratings and review counts. Text-bearing reviews dated 27 Nov 2023 to 29 Nov 2026. Original language and record IDs retained. Delivery and seller service are documented targets. | BY. Verify Tokopedia permission, language mix, listing-specific limits and fidelity. Protect order details and record IDs. Distinct IDs can share wording. | Also a product lead. AI-assisted criticism coding with one human checker. [Nuansa's product test](https://git.rasyidanaf.com/0xrsydn/nuansa/src/branch/main/docs/BENCHMARK_REPORT.md) names Compass. Brand overlap is real, item overlap unknown. The stated window postdates PRDECT-ID v1. Check copied reviews. |
| [Baylink v2.0](https://api.datacite.org/dois/10.5281/zenodo.24070998), Dharma et al. · **Pending** | Banking comments, 2020–2024. Google Play scraper and Apify for Facebook, Instagram and TikTok. Empty and out-of-window records removed. Play and a Facebook spike were downsampled. Official replies and promotions remain. | BY-NC. Platform terms retained. No reidentification. Consider only the masked, pre-normalization version. Verify cue preservation, residual financial identifiers, customer roles and thread grouping. The published field list lacks thread IDs. | Facebook and Instagram also occur in SmSA's source literature. The [original study](https://doi.org/10.1109/ICIC68054.2025.11309548) used this collection. The deposit describes model-derived labels on earlier text. Neither the labeled subset nor a second export is a fresh source. |
| [Data Tweet JNE JNT](https://api.datacite.org/dois/10.34820/fk2/9rntbl), Pratiwi · **Pending** | Telkom University record issued in 2022. Twitter comments about couriers. Version, dates, query, filters, Indonesian coverage and availability of original text are unclear. Company mentions need not concern delivery. | No license identified in the DOI record. Establish X permissions, deletion terms and conversation keys. Tracking numbers, addresses and handles pose risks. | Direct platform intersection with IndoLEM and the SmSA lineage. Possible B02 and B03 pretraining exposure. The issue year cannot date the tweets. |

### Buyer interactions

| Source and disposition | Reported origin and frame | Reannotation and privacy | Independence and prior use |
| --- | --- | --- | --- |
| [MINT-E Indonesian dialogues](https://arxiv.org/html/2411.14252v3), Liu et al. · **Ineligible** | Sections 3 and 5 describe how the authors estimated turn counts and intent transitions from actual chatbot sessions, then generated conversations. | The generated dialogues fail the natural-authorship requirement. No rights to the underlying sessions inferred. | Prior use for intent classification. Any original logs would need a separate review. |
| [Indonesian Live Commerce Interaction](https://api.datacite.org/dois/10.5281/zenodo.17221511), Rajagukguk · **Pending** | Systematically monitored Shopee Live and TikTok Shop sessions, Jan–Jun 2024. The record describes audience interactions and session outcomes. It does not establish verbatim Indonesian messages, buyer roles or how sessions were chosen. | BY. Verify both platforms, message and session keys, account masking and removal of transaction details. If only counts or features survive, reject this revision. | [Related conversion study](https://doi.org/10.1109/ICDSG67714.2025.11381393). Check shared sellers and exports with the next deposit. No direct Stage 4 parent declared. TikTok overlaps Nuansa's reported evaluation setting. |
| [E-Commerce Marketplace Comment](https://api.datacite.org/dois/10.5281/zenodo.17173859), Rajagukguk · **Pending** | Real-time collection on Tokopedia, Shopee and Bukalapak, Jan–Jun 2024. Mostly Indonesian with some English mixing. Text, times and seller responses reported. [Related paper](https://doi.org/10.1109/ITIS67966.2025.11309075) describes reviews. Require an identifiable discussion channel or documented exchanges for this domain. | BY. Verify platform-specific authority, inclusion rules, original wording, role and parent keys. Separate seller replies from customer text. Protect identities, times and purchase details. | Prior IndoBERT sentiment analysis. Check both deposits from this collector and Tokopedia review reuse against PRDECT-ID. A review-only frame would require assessment under its actual domain. |
| [Marketplace chatbot bias audit](https://api.datacite.org/dois/10.5281/zenodo.20809845), Keneth · **Ineligible** | Controlled scenario prompts and automated replies on Shopee, Lazada and Tokopedia. Elicited tests, not naturally occurring buyer messages. | BY does not cure elicitation. Account and transaction context would still require protection. | An audit of other systems. Shared scenarios or wording cannot establish natural provenance. No Stage 4 parent reported. |

The [Tokopedia product-discussion thesis](https://repository.unair.ac.id/111590/) and [retail chat intent study](https://doi.org/10.1109/ICDXA61007.2024.10470915) identify relevant channels. A [Berrybenka study, §§4.1–4.2](https://doi.org/10.1145/3342827.3342831) describes Indonesian buyer and customer-service chats. Its preprocessing removes punctuation and normalizes abbreviations. Only a separately authorized original version could preserve the cues the guide needs. None of these studies established a reusable public revision with written terms.

#### Documentation request for the depositor

On 2026-12-20, Zenodo's latest-version records still pointed to [17221511](https://zenodo.org/api/records/17221511/versions/latest) and [17173859](https://zenodo.org/api/records/17173859/versions/latest). Both declare open access and CC BY 4.0. Each lists one ZIP and no separate field dictionary. Requests for container metadata returned HTTP 403. We did not download either archive. The [conversion study](https://doi.org/10.1109/ICDSG67714.2025.11381393) describes comment velocity and host responsiveness. These measures can be calculated without distributing individual messages.

The [coordinator's register](05-fieldwork.md#natural-comments) requires a separate review for the specific revision before processing. Both records remain pending. The [optional extension review](04-extensions.md#units-and-use-restrictions) supplies no replacement buyer-interaction source.

Draft for the coordinator. No message has been sent.

> **Subjek: Permohonan dokumentasi dua koleksi interaksi pembeli di Zenodo**
>
> Yth. Bapak/Ibu pengelola koleksi,
>
> Kami sedang menilai kesesuaian dua koleksi untuk penelitian sentimen penulis dalam bahasa Indonesia. Pada tahap ini kami hanya memerlukan dokumentasi. Mohon tidak mengirimkan isi pesan, contoh percakapan, identitas pengguna, atau berkas data.
>
> 1. Untuk *E-Commerce Marketplace Comment Dataset* (10.5281/zenodo.17173859), apakah pertanyaan dan pernyataan pembeli di ruang diskusi produk dapat dibedakan dari ulasan setelah pembelian? Apakah pesan tanpa balasan penjual tetap tercakup?
> 2. Untuk *Indonesian Live Commerce Interaction Dataset* (10.5281/zenodo.17221511), apakah tersedia teks asli setiap pesan penonton, atau hanya jumlah komentar dan ringkasan per sesi? Bagaimana sesi dipilih dan bagaimana peran pembeli dikenali?
> 3. Jika pesan individual tersedia, adakah kamus kolom kosong yang menjelaskan bahasa, peran pengirim, kanal, kode pesan, kode sesi atau utas, dan hubungan antarbalasan? Bagaimana pesan disaring dan apakah ejaan serta tanda baca asli dipertahankan? Jika tersedia, mohon jumlah agregat pesan dan utas per kanal.
> 4. Untuk setiap platform, adakah dokumen izin pengumpulan dan penggunaan ulang untuk riset akademik nonkomersial yang mencakup penyimpanan terbatas, penyamaran identitas, pemeriksaan duplikasi, anotasi ulang oleh dua penilai dan satu penengah, evaluasi model secara luring, serta pelaporan agregat? Mohon informasi tentang masa simpan, penarikan izin, dan penghapusan.
>
> Tautan ke dokumentasi atau keterangan singkat untuk masing-masing koleksi sudah cukup. Terima kasih atas bantuan Bapak/Ibu.

### App and service reviews

| Source and disposition | Reported origin and frame | Reannotation and privacy | Independence and prior use |
| --- | --- | --- | --- |
| [IGAR v3](#igar-v3-review), Isnan & Pardamean · **Pending frame review** | [Methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC13054429/) report six government apps, Google Play, Indonesian locale, newest first, no rating filter. Retrieval on 15 Sep 2025, but reported reviews span 2012–Mar 2023. Confirm that window, retrieval limits, language and text preservation. | CC BY 4.0. Researcher confirmed authorization. Names, replies and review IDs removed. Establish grouping without identities. Free text may disclose health or public-service details. | Sentiment research corpus. The older window can intersect pretraining and public benchmark periods. No declared Stage 4 parent. Check other app compilations and review revisions. |
| [Telegram reviews v2](https://api.datacite.org/dois/10.5281/zenodo.17556805), Sutanto et al. · **Pending** | Indonesian Google Play reviews across app versions, ratings and developer replies. Acquisition method, dates, filters and original punctuation unconfirmed. These are app reviews, not private messages. | BY. Play authority unresolved. Request a de-identified frame. Exclude usernames and developer replies from inputs. Protect times and mentions. | Check [v1](https://api.datacite.org/dois/10.5281/zenodo.16794513) as a related export and identify edits. No direct Stage 4 parent or checkpoint use established. |
| [Multilabel mobile reviews](https://pmc.ncbi.nlm.nih.gov/articles/PMC10520292/) · **Ineligible for C1 as released** | The authors removed emoji and report translation during annotation. The documented final fields do not identify translated rows or restore those cues. | [BY-NC-ND, research only](04-extensions.md#units-and-use-restrictions). A separately authorized original frame would need fresh review. | Check common Play exports. The processed release remains a possible supplementary Stage 4 comparison. |
| [E-wallet complaints](https://api.datacite.org/dois/10.5281/zenodo.20323824), Havenanda & Bilfaqih · **Ineligible** | Five Indonesian wallet apps, Python scraping from Play. Even the raw review frame covers only 1–3 stars. Reannotation cannot recover the missing ratings. | BY. Play authority unresolved. Financial details and timestamps remain sensitive. | Prior topic modeling with IndoBERT embeddings. Check for common Play exports if a distinct unfiltered revision emerges. No declared Stage 4 parent. |
| [AI-related marketplace reviews](https://api.datacite.org/dois/10.5281/zenodo.23947060), Febriandika · **Ineligible** | Google Play, five shopping apps, Oct 2018–Oct 2026. Newest first, AI and automation keyword filter. The public coded portion lacks text. | BY metadata, but the author expressly limits raw text to editors and reviewers of that study. Benchmark reviewers do not qualify. Review IDs remain linkable despite profile removal. | Documented IndoBERT fine-tuning and prior splits. Possible common Play exports. A Tokopedia app rating is not a PRDECT-ID product review. |

### Product reviews

| Source and disposition | Reported origin and frame | Reannotation and privacy | Independence and prior use |
| --- | --- | --- | --- |
| [Bittersweet by Najla v1](https://api.datacite.org/dois/10.17632/gxvc3n42rk.1), Aulia et al. · **Pending** | One dessert brand, Jan 2022–Oct 2024. Octoparse on Tokopedia, PergiKuliner and GoFood. Original Indonesian text, platform and review ID reported. Duplicates, incomplete and irrelevant reviews removed. Verify that short questions and facts survived. | BY. Establish rights separately for each channel. Protect order, location and review identifiers. Some reviews may belong to delivery or service. | Check Tokopedia against PRDECT-ID and cross-posts across food platforms. The record describes an unlabeled frame despite the Naive Bayes study title. Prior use of exact items is unknown. |
| [Costumer Review Indonesia v1](https://api.datacite.org/dois/10.17632/74xrbd4vxy.1), Sari · **Pending** | Raw Indonesian product reviews with product IDs, ratings and purchase dates. Reports no synthesis. Marketplace, method, window, selection and comment keys unspecified. | BY. Cannot assess platform rights until named. Product and purchase metadata can identify a transaction. | Processed sibling has IndoBERT-generated labels. Resolve possible reuse from [Sari's summarization corpus](https://api.datacite.org/dois/10.17632/mmgpv27xs2.1) and PRDECT-ID before treating the raw frame as separate. |
| [Mixed-domain ASTE v1, e-commerce portion](https://api.datacite.org/dois/10.17632/95tyfj2k6v.1), Sutedjo & Nugraha · **Ineligible** | The authors name PRDECT-ID as the product source. Aspect triplets and new splits do not create independent comments. | BY for the deposit. Upstream terms and original location and purchase metadata still matter. No new annotation authority inferred. | **Known Stage 4 lineage** and prior aspect-task development and evaluation. The other domains would need their own upstream review. |
| [PRDECT-ID v1](https://api.datacite.org/dois/10.17632/574v66hf2v.1) · **Supplementary only** | [Original study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9459421/): Indonesian Tokopedia buyer reviews across product categories with binary sentiment and emotion annotations. | BY. [Existing Stage 4 permission](04-public-datasets.md#research-use-evidence) supports the separate public binary comparison. Keep location, ratings and prices private. | Already in `public02`. A01 reports training on this source and A03 inherits that exposure. No C1 reuse, including rows excluded from controlled splits. |

### General social media

| Source and disposition | Reported origin and frame | Reannotation and privacy | Independence and prior use |
| --- | --- | --- | --- |
| [Indonesia Lawyers Club v1](https://api.datacite.org/dois/10.17632/h9335fgsgr.1), Bagus BW · **Pending** | One public-affairs YouTube channel, 1 Jan–18 May 2024. Comments, replies and video metadata documented. Verify acquisition, video selection, coverage, language, spam filters and original wording. | BY. Research use invited. YouTube rights unresolved. Encoded names do not prevent lookup through text, timestamps or URLs. Verify parent keys and self-contained replies. | No declared Stage 4 parent. Check quoted news, reposts and repeated comments against SmSA and IndoLEM. Do not infer general platform coverage from one channel. |
| [National team naturalization](https://api.datacite.org/dois/10.5281/zenodo.25030180), Elbetellus et al. · **Pending** | Raw YouTube football comments collected via Data API v3 on 19 Nov 2026. Posting window, video selection, Indonesian mix, thread coverage and filters unclear. | BY. Resolve API retention before a freeze. Salted author hashes do not remove searchable text or sensitive nationality references. | Prior sentiment pipeline. Check for shared videos, comments and reposts with other social sources. Collection date does not rule out older posts or training exposure. |
| [Merdeka Belajar](https://api.datacite.org/dois/10.5281/zenodo.24401096), anonymous deposit · **Pending** | Five purposively selected YouTube education-policy videos. Consider the full comment pool, not the separate per-video annotation sample. Confirm collector, dates, acquisition, validity filter, language and original text. | BY. Verify authority, YouTube retention and usable reply keys. Hashed accounts and reply graphs can still expose participants. | Prior human benchmark and fine-tuning of [B02's base architecture and checkpoint family](07-controlled-adaptation.md#candidate-roster). Identify the study's splits. Training a derivative does not imply exposure of the original B02 weights. Check social reposts. |

## What the licenses cover

On 2026-12-20, the versioned records for [Compass](https://api.datacite.org/dois/10.5281/zenodo.24687426), [IGAR v3](https://api.datacite.org/dois/10.17632/7zryc6k76z.3), [Bittersweet v1](https://api.datacite.org/dois/10.17632/gxvc3n42rk.1) and [Indonesia Lawyers Club v1](https://api.datacite.org/dois/10.17632/h9335fgsgr.1) all listed CC BY 4.0, as did both [buyer leads](#buyer-interactions). Cite the versioned grant in each private review. Request clarification only for missing rights, retention conditions or collection details.

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode.en) permits copying and adaptation within the licensor's rights. [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/legalcode.en) limits those uses to noncommercial purposes. These grants can cover reannotation of licensed material. Preserve attribution, version, license and changes. Neither license clears other people's privacy rights or proves that a depositor can grant rights over user text.

These policy checks identify questions for the collector. The applicable terms depend on the date, territory, channel and any separate agreement. A restriction on collection does not by itself prove a particular deposit was unauthorized.

| Channel | Evidence relevant to private reuse |
| --- | --- |
| Marketplaces | [Tokopedia](https://www.tokopedia.com/terms) restricts automated copying and grants platform rights to Tokopedia. [Shopee §3.1](https://help.shopee.co.id/portal/4/article/71187-Syarat-Layanan-Shopee) restricts copying and monitoring. [Bukalapak](https://www.bukalapak.com/terms) restricts automated access. Verify the collector's permission and downstream grant per platform. |
| Other commerce and social channels | [GoFood](https://www.gojek.com/en-id/terms-and-condition/gofood) incorporates channel terms. [Gojek](https://www.gojek.com/en-id/terms-and-condition/gojek) restricts scraping. [TikTok's global terms §5](https://www.tiktok.com/legal/page/global/terms-of-service/en) restrict automated collection. Applicable TikTok Shop, PergiKuliner, Facebook and Instagram grants remain unverified. |
| Google Play | [Google Indonesia, Other content](https://policies.google.com/terms?hl=en&gl=ID) requires permission or another lawful basis. [Play terms](https://play.google.com/intl/en_id/about/play-terms/index.html) restrict collection of personal data including account names. Establish authority for original collection and subsequent review. |
| YouTube | The [user license](https://www.youtube.com/static?template=terms) does not grant independent off-service use. [API policy III.E.4](https://developers.google.com/youtube/terms/developer-policies) requires API clients to refresh or delete non-authorized data within 30 days. Determine applicability to the deposit and downstream retention. A fixed snapshot needs a compatible basis. |
| Twitter and X | [X Developer Policy, Content redistribution](https://github.com/xdevplatform/docs/blob/main/developer-terms/policy.mdx#content-redistribution) restricts redistribution, generally to IDs with specific exceptions. Verify collection route, permitted text access and deletion obligations. An ID list alone cannot support annotation. |

## Independence against the four-source freeze

The [verified audit](../../research/experiment_log.md#p04e--public02-verified--2026-12-16) used `public-v2` at `fe41a7c`, closed at `d080d83`. Its zero identified controlled crossings apply only to that audit. No candidate overlap has been measured.

- The [earlier SmSA source paper, §IV.A](https://arxiv.org/pdf/2009.05720) names Twitter, Facebook, Instagram and review sites. [IndoNLU's release differs](04-public-datasets.md#smsa-provenance). [NusaX](https://aclanthology.org/2023.eacl-main.57/) translated sampled SmSA material. IndoLEM fold 0 includes Twitter and hotel reviews. PRDECT-ID covers Tokopedia. Shared platforms suggest checks, not matches.
- [Indo4B, Table 3](https://arxiv.org/html/2009.05387v3) includes Twitter. [IndoBERTweet §2.1](https://arxiv.org/html/2109.04607) reports a Dec 2019–Dec 2020 Twitter crawl. The [Track A exposure matrix](04-public-datasets.md#released-system-exposure) records known supervision. A01 and A03 are exposed to the four families, A05 and A06 to SmSA. A02 and A04 lack split-level clearance. A related model name, a prior evaluation or a later deposit date cannot establish item-level exposure or independence.
- After authorization, apply the [existing checks](05-natural-acquisition.md#define-the-sampling-frame) against all official partitions, including omitted rows, and `frozen01` training and validation. Check other candidate frames, known derivatives, diagnostics, guide, discussion, feasibility and **all trial families**. Exclude prohibited connected groups and quarantine unresolved ones. Missing comparisons leave independence pending. Keep the public freeze fixed.

## Evidence needed next

These checks are on hold while the early findings are under review.

1. **Assess IGAR v3 coverage.** Resolve the collection window, effective retrieval limits and grouping of edits before proposing a sample. Record any unresolved limitations. Hold other outreach.
2. **Record rights privately by revision.** For the leading sources, document the reviewer, evidence, institutional basis, restrictions and next review date. Confirm storage, de-identification, access by both independent annotators and the separate adjudicator, evaluation, aggregate reporting, withdrawal, deletion and retention. Keep text, excerpts, source links to individuals and correspondence private.
3. **Keep F3 open.** Only authorized frames can proceed to private review. Withhold C1 if a domain, class, independence check or support requirement fails. Preserve equal domain weights. Set allocations only after [precision and capacity review](05-quality-statistics.md#choose-a-feasible-design).

Search scope: DataCite records for Mendeley Data, Zenodo and institutional deposits, Crossref, publisher methods, platform terms and model documentation. Search terms included `diskusi produk`, `pertanyaan pembeli`, `live commerce`, `JNE JNT`, `customer service`, `ulasan aplikasi`, `Tokopedia product reviews` and `komentar YouTube`. This is a targeted screen. Unverified rights or missing fields are open questions, not findings that the fields or permissions do not exist.
