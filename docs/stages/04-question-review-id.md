# Panduan penelaahan pertanyaan dan sentimen · versi 1

Nilai setiap teks secara mandiri sebelum berdiskusi. Gunakan hanya isi paket
Anda. Jangan mencari sumber komentar, menebak label asli atau keluaran model,
atau mengirim teks ke layanan luar. Jika ada informasi pribadi, hentikan
penilaian. Laporkan ID kepada koordinator melalui jalur yang disetujui.

## Isi lembar kerja

Cocokkan `id` pada paket dengan kunci di `answers`. Pertahankan semua ID,
`reviewer`, dan `packet_id`. Ganti setiap `null` dengan satu pilihan.
Isi `reason` dengan alasan singkat berdasarkan teks, tanpa menyalin informasi
pribadi. Kembalikan berkas JSON kepada koordinator.

Nilai keempat hal berikut secara terpisah. Tanda tanya saja tidak menentukan
bentuk pertanyaan, maksud penulis, atau sentimen. Penilaian ini tidak mengubah
label asli.

1. **Konteks (`context`).** Pilih `sufficient` jika teks cukup untuk menilai
   sikap penulis. Jika perlu membaca pesan lain atau mengetahui situasi yang
   tidak disebutkan, pilih `insufficient` dan isi `sentiment` dengan
   `indeterminate`. Tetap nilai maksud dan bentuk berdasarkan bukti yang ada.
2. **Sentimen (`sentiment`).** Nilai sikap penulis terhadap sasaran utama.
   Pilih `negative` untuk penilaian buruk, `positive` untuk penilaian baik,
   atau `neutral` jika penulis tidak menyatakan penilaian. Gunakan
   `indeterminate` jika sikap tidak dapat ditentukan, misalnya karena dua
   penilaian berlawanan sama kuat. Jangan gunakan `neutral` untuk keraguan.
3. **Maksud utama (`function`).** Pilih `information_request` bila penulis
   meminta informasi, `complaint` bila menyampaikan keluhan, `praise` bila
   memuji, atau `other` untuk maksud lain yang jelas. Jika beberapa maksud
   sama kuat atau bukti kurang, pilih `uncertain`.
4. **Bentuk pertanyaan (`form`).** Pilih `genuine` bila penulis bertanya
   dan mengharapkan jawaban. Pilih `rhetorical` bila penulis memakai
   pertanyaan untuk menegaskan sesuatu tanpa mengharapkan jawaban.
   Pilih `absent` bila penulis tidak bertanya. Jika bentuknya tidak jelas
   atau kedua jenis pertanyaan sama menonjol, pilih `uncertain`.

## Bandingkan contoh buatan

| Teks | `sentiment` | `function` | `form` | `context` |
|---|---|---|---|---|
| Loketnya buka jam berapa | `neutral` | `information_request` | `genuine` | `sufficient` |
| Aplikasinya sering macet dan bikin kesal. Bagaimana cara memperbaikinya? | `negative` | `information_request` | `genuine` | `sufficient` |
| Siapa yang mau menunggu tiga jam cuma untuk ditolak? | `negative` | `complaint` | `rhetorical` | `sufficient` |
| Siapa yang tidak kagum dengan hasil sebagus ini? | `positive` | `praise` | `rhetorical` | `sufficient` |
| Simbol ? muncul di layar. | `neutral` | `other` | `absent` | `sufficient` |
| Begitu lagi. | `indeterminate` | `uncertain` | `absent` | `insufficient` |

## Catat ciri bahasa bila diminta

Biarkan `features` berisi `{}` bila koordinator tidak meminta ciri tambahan.
Untuk setiap ciri yang diminta, isi `yes` bila ada bukti, `no` bila tidak
ada cirinya, atau `uncertain` bila ada beberapa tafsir. Jangan tambahkan
`question` karena pertanyaan sudah dinilai di `form`.

| Kunci | Bukti untuk `yes` |
|---|---|
| `slang` | Ada kosakata gaul atau ungkapan khas komunitas. Salah ketik saja tidak cukup. |
| `code_switching` | Ada peralihan antara bahasa Indonesia dan Inggris. Nama merek atau kata serapan umum saja tidak cukup. Nilai hanya jika menguasai kedua bahasa. |
| `contrast` | Dua bagian pesan menunjukkan pertentangan atau hasil yang berlawanan dengan harapan. |
| `sarcasm` | Pilihan kata bertentangan dengan situasi sehingga tampak maksud menyindir. |
| `implicit_complaint` | Penulis menyiratkan keluhan tanpa penilaian negatif langsung. Peristiwa buruk saja tidak cukup. |
| `misleading_praise` | Kata pujian terkesan positif jika dibaca sendiri, tetapi keseluruhan teks menilai sasaran yang sama secara negatif. |

## Untuk penengah

Baca teks dan kedua jawaban di `disputed`. Lengkapi `decisions` untuk
setiap ID yang diminta. Sertakan semua ciri yang dinilai oleh salah satu
atau kedua penelaah. Pertahankan setiap nilai pasti yang disepakati.

Tinjau perbedaan serta setiap nilai `uncertain`, `indeterminate`, dan
`insufficient`, termasuk saat kedua penelaah sepakat. Jika bukti masih
kurang, pertahankan keraguan itu. Aturan konteks tetap berlaku.
Tulis alasan di `reason`. Jangan ubah `lock`, `adjudicator`, atau jawaban asli.
