# C1 acquisition plan for buyer and customer-service messages

[Source matrix](05-source-eligibility.md) · [Eligibility rules](05-natural-acquisition.md#screen-a-corpus-revision) · [D19 scope](../../research/decisions.md#2026-12-20--d19--additional-source-review)

**On hold since 2026-12-26.** [D23](../../research/decisions.md#2026-12-26--d23--phase-a-with-no-annotation-capacity) defers outreach and acquisition for these domains.

**2026-12-20. All ranked sources are pending.** No source reviewed here establishes
both the right to use the messages for this study and a suitable sampling
frame. This review covered catalog records, published methods, and terms.
No dataset was downloaded, sample requested, or organization contacted.

## Prioritize documentation requests

Rank reflects the evidence for original messages, who can authorize access,
and the effort needed to resolve the first uncertainty. Start with one
request for both Zenodo records. If their documentation cannot establish
buyer exchanges, pursue KASKUS. For actual support chats, start with
the Berrybenka study team in parallel. Record the reply, evidence owner,
and next review date privately for each revision. If a request goes
unanswered, move to the next lead and keep the original one pending.

### Buyer interactions

| Rank | Source and evidence | What would justify further review? |
| --- | --- | --- |
| 1 | [Marketplace Comment, Zenodo 17173859](https://zenodo.org/records/17173859). CC BY 4.0. The depositor reports individual text and seller responses on Tokopedia, Shopee, and Bukalapak. The [paper](https://doi.org/10.1109/ITIS67966.2025.11309075) describes marketplace reviews. | Ask for counts by channel and a dictionary separating product discussions, buyer turns, and replies. Check whether unanswered messages survive. If only reviews remain, close the buyer route. Screen the full frame separately for other domains. |
| 2 | [KASKUS Forum Jual Beli](https://doi.org/10.20473/etno.v3i2.16431). The study documents exchanges between buyers and sellers. The platform has an explicit route to sublicense content to partners. No research export or agreement is confirmed. | Ask the operator about a licensed export of public discussion replies for a fixed period. Require a way to distinguish buyers from sellers, ads, quoted reposts, and replies that only promote a listing. Exclude private messages. Stop if the operator cannot authorize the use or supply a defensible frame. |
| 3 | [Indonesian Live Commerce, Zenodo 17221511](https://zenodo.org/records/17221511). CC BY 4.0. The record describes Shopee Live and TikTok Shop sessions. The [study](https://doi.org/10.1109/ICDSG67714.2025.11381393) analyzes behavioral measures. | Include this in the [same request as rank 1](05-source-eligibility.md#documentation-request-for-the-depositor). Require original Indonesian turns, role evidence, session keys, and session selection rules. Audience membership alone cannot establish buyer status. Reject counts or features alone. |
| 4 | [Online retail intent study](https://doi.org/10.1109/ICDXA61007.2024.10470915). The BINUS team reports platform chat and separate visitor and agent intents. No reusable original release was identified. | Ask the authors to forward the request to the platform. Establish language, genuine buyer roles, message boundaries, and whether the full history survives before intent selection. A visitor could also be a merchant. |

For KASKUS, use the [official request form](https://bantuan.kaskus.co.id/hc/id/requests/new)
to reach PT Darta Media Indonesia. The [terms](https://bantuan.kaskus.co.id/hc/id/articles/226392548-Syarat-dan-Ketentuan)
reserve ownership to members (*Konten*), grant sublicensing rights to KASKUS
(*Hak Kekayaan Intelektual*), and require written approval for compilation
and modification by nonowners. The server abuse clause lists crawling.
Do not scrape. The [privacy policy](https://bantuan.kaskus.co.id/hc/id/articles/226293627-Kebijakan-Privasi)
describes research for KASKUS's own services. Obtain a separate decision on
external university research, applicable terms for the posting period,
deletions, and removal of contact details before transfer.

### Customer-service conversations

| Rank | Source and evidence | What would justify further review? |
| --- | --- | --- |
| 1 | [Berrybenka, Universitas Islam Indonesia, §§4.1–4.2](https://doi.org/10.1145/3342827.3342831). The authors report formal and informal Indonesian buyer and support chats from March through December 2017. They normalized abbreviations and removed punctuation during preprocessing. | Ask the team whether the company still lawfully holds the original turns and can authorize a new, masked research export. Confirm that roles and conversation keys survive. Close this route if only normalized or merged text remains. |
| 2 | [Universitas Indonesia, *Topic Modeling for Customer Service Chats*](https://ieeexplore.ieee.org/document/9631322/). The authors distinguish an Indonesian e-commerce company's material from four public datasets. | Ask about the company source alone. Verify written Indonesian customer turns, the original time window, and handling of bot prompts, intent labels, and unmatched requests. Require company authorization and a frame before intent filtering. |
| 3 | [Universitas Pamulang, WhatsApp shop study](https://doi.org/10.47065/josh.v7i1.8443). The authors report reviewing shop chat history before deriving frequent question patterns about stock, orders, and returns. | Ask the authors whether the shop can document the original history, including statements and infrequent questions. Exclude FAQ patterns and test prompts. Check the [WhatsApp Business policy, §3](https://business.whatsapp.com/policy) and applicable historical terms. The shop must establish the required notices and permission to share. |

These papers identify possible custodians. None establishes a license for
the underlying chats. Ask the authors for a referral if they cannot grant
access. Never request transcripts or screenshots by email.

**Fallback for delivery and service coverage.** If direct chats are unavailable,
the [Compass deposit](https://zenodo.org/records/24687426) describes text-bearing
reviews with delivery and seller-service topics. Check Tokopedia authority,
listing selection, and possible Nuansa overlap first. Consider the full
review frame, never a subset chosen by prior criticism codes. A second
[Shopee study, v1](https://api.datacite.org/dois/10.17632/9cfhz2hgwk.1)
reports delivery and response complaints but only binary outcomes. Ask
whether neutral and factual messages survived collection. Binary labels
alone cannot establish the selection rule. Both deposits list CC BY 4.0.
Neither establishes a conversation corpus.

## Decide whether to proceed

1. **Establish the unit.** Request an empty schema, collection dates and
   method, filters, language and role definitions, and aggregate counts
   of customer messages and distinct threads by channel. Ask about unanswered
   messages, edits, duplicate exports, and prior training or evaluation use.
   Require stable opaque links or another defensible grouping method.
   Use one customer message as input. Keep thread keys for grouping only.
   Retain questions and factual statements regardless of punctuation.
2. **Clear rights before access.** Record evidence by revision and platform
   in the private register. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.en)
   permits adaptation within the grant. Preserve credit, license, and changes.
   Check the [upstream terms](05-source-eligibility.md#what-the-licenses-cover),
   the collector's authority, and the university's decision on privacy and ethics.
   Require coverage for restricted storage, masking, duplicate checks, two
   independent reviewers, a separate adjudicator, offline model evaluation,
   and aggregate publication. Set retention, withdrawal, and deletion rules
   for every copy. Keep correspondence and source links private.
3. **Review the authorized frame.** Follow the [fieldwork procedure](05-fieldwork.md#natural-comments).
   Keep original spelling, punctuation, and emoji. Exclude unsafe messages.
   Assign fulfilment, returns, refunds, and support first. Only other
   buyer–seller exchanges about ordering, availability, or transactions
   count as buyer interactions. Group related turns across domains.
   Trace Tokopedia reviews to possible PRDECT-ID copies and shared exports
   across both Zenodo deposits. Check quoted forum posts and repeated
   support templates. Exact checkpoint exposure remains unknown. Check
   [all four public sources, frozen supervision, and other exclusions](05-source-eligibility.md#independence-against-the-four-source-freeze).
   Document losses before the draw. Keep all five domains equally weighted.
   Withhold C1 if eligibility or support fails.

For personal data, ask the university to document the applicable processing
basis under [Indonesia's Law 27/2022](https://peraturan.go.id/id/uu-no-27-tahun-2022),
Article 20. Article 15 limits the research exception to specified rights
and conditions. Check Article 56 if a transfer abroad is proposed. A
repository license or permission for an earlier study cannot settle these
questions. Missing documentation leaves a route pending. An explicit denial
or a confirmed incompatible frame rules out that revision.

## Avoid misleading alternatives

- The [Kaggle Indonesian customer-service corpus](https://www.kaggle.com/datasets/rafikusuma/cs-dataset)
  and [SEA e-commerce sample](https://huggingface.co/datasets/nwchang/sea-ecommerce-customer-support-sample/blob/main/README.md)
  are synthetic. The [Indonesian Bitext derivative](https://huggingface.co/datasets/audichandra/bitext_customer_support_llm_dataset_indonesian/blob/main/README.md)
  is translated. All fail natural Indonesian authorship.
- [Kled](https://kled.ai/datasets/customer-support-conversations) advertises
  licensed contributor-submitted complete conversations. Defer this commercial
  lead. Indonesian coverage, third-party rights, and research terms remain
  unverified. Its complete-thread requirement excludes partial exchanges.
- [Tokopedia language variation study](https://doi.org/10.46799/arl.v7i2.146)
  reports screenshots from highly rated men's fashion listings. Its selected
  examples cannot supply the underlying discussion frame.

## Request documentation from a platform or study team

Use the [separate Zenodo draft](05-source-eligibility.md#documentation-request-for-the-depositor)
for both deposits. For other channels, name the study or forum in the subject.
For KASKUS, add: "Kami hanya mempertimbangkan balasan publik di Forum Jual
Beli yang dapat disiapkan oleh pihak KASKUS. Pesan pribadi di luar cakupan
penelitian." Send only through an approved institutional channel.

> **Subjek: Permohonan informasi prosedur izin penelitian untuk [nama studi atau forum]**
>
> Yth. Tim Pengelola,
>
> Kami sedang menilai kelayakan sumber untuk penelitian akademik nonkomersial tentang sentimen penulis dalam bahasa Indonesia. Pada tahap ini kami hanya meminta dokumentasi. Mohon tidak mengirimkan isi pesan, tangkapan layar, identitas pengguna, tautan ke percakapan, atau berkas data.
>
> Apakah tersedia keterangan tentang periode, kanal, cara pemilihan pesan, dan penyaringan yang dilakukan? Kami ingin mengetahui apakah pesan asli pembeli atau pelanggan, termasuk pertanyaan, pernyataan, dan pesan tanpa balasan, dapat dibedakan dari pesan penjual, petugas, dan bot. Apakah ejaan, tanda baca, serta kode pesan dan utas tanpa identitas pengguna masih tersedia?
>
> Apakah ada prosedur untuk memperoleh izin tertulis bagi penyimpanan terbatas, penyamaran identitas, pemeriksaan duplikasi, anotasi oleh dua penilai dan satu penengah, serta evaluasi model secara luring? Kami hanya akan menerbitkan hasil agregat yang diizinkan. Mohon informasi tentang dasar penggunaan ulang, masa simpan, penarikan izin, dan penghapusan.
>
> Kamus kolom kosong dan jumlah agregat pesan serta utas per kanal sudah cukup. Jika izin berada pada pihak lain, mohon teruskan permohonan ini kepada unit yang berwenang. Terima kasih.
