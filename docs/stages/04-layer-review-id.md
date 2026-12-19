# Panduan penelaah Layer B · versi 1

Tujuan Anda adalah menandai cara penulis menyampaikan pesan. Label sentimen
asli tetap. Nilai setiap teks secara mandiri sebelum berdiskusi. Gunakan hanya
teks dalam paket Anda. Jangan mencari penulis, menyalin komentar ke layanan
luar, atau menebak keluaran model. Jika ada informasi pribadi, hentikan
penilaian dan laporkan ID kepada koordinator melalui jalur yang disetujui.

## Mengisi lembar kerja

Cocokkan `id` di `packet` dengan kunci di `answers`. Pertahankan semua ID,
`reviewer`, dan `packet_id`. Ganti setiap `null` dengan satu pilihan di bawah.
Isi `reason` dengan alasan singkat berdasarkan petunjuk dalam teks. Hindari
kutipan panjang dan informasi pribadi. Serahkan berkas JSON kepada koordinator.

Untuk `register`, pilih `formal` bila ragam baku dominan, `informal` bila
ragam percakapan dominan, atau `uncertain` bila bukti kurang atau seimbang.
Ejaan yang rapi saja belum cukup untuk menentukan ragam.

Untuk setiap entri `features`, pilih `yes` jika ada bukti, `no` jika tidak
ada cirinya, atau `uncertain` jika ada lebih dari satu tafsir yang masuk akal.
Beberapa ciri boleh muncul bersama.

| Kunci | Kapan memilih `yes` |
|---|---|
| `slang` | Ada kosakata gaul atau bentuk khas komunitas. Kesalahan ketik saja tidak cukup. |
| `code_switching` | Ada peralihan antara bahasa Indonesia dan Inggris. Abaikan nama merek, istilah serapan yang lazim, dan tautan saja. |
| `question` | Penulis mengajukan pertanyaan, termasuk pertanyaan retoris. Tanda tanya saja belum cukup. |
| `contrast` | Dua bagian pesan menunjukkan pertentangan atau hasil yang berlawanan dengan harapan. |
| `sarcasm` | Maksud menyindir tampak dari benturan antara kata-kata dan situasi yang digambarkan. Emoji saja belum cukup. |
| `implicit_complaint` | Penulis menyiratkan ketidakpuasan pada sasaran tanpa penilaian negatif langsung. Peristiwa buruk saja belum cukup. |
| `misleading_praise` | Ada kata-kata pujian yang jika dibaca sendiri terkesan positif, tetapi keseluruhan teks menunjukkan penilaian negatif terhadap sasaran yang sama. Pujian tulus terhadap aspek lain tidak cukup. |

Contoh buatan: “Wah, cepat sekali, baru tiga minggu paketnya diam di gudang.”
Pujian tentang kecepatan bertentangan dengan lamanya penundaan. Ada dasar
untuk `sarcasm` dan `contrast`. Sebaliknya, “Paket tiba hari Senin” saja
tidak menunjukkan keluhan.

## Untuk penengah

Tinjau teks dan kedua alasan pada `disputed`. Isi `decisions` untuk setiap
ID yang diminta. Pertahankan nilai pasti yang disepakati kedua penelaah.
Putuskan setiap perbedaan dan setiap nilai `uncertain` berdasarkan teks.
Bila bukti tetap kurang, gunakan `uncertain`. Tulis alasannya di `reason`.
Jangan mengubah `lock`, `adjudicator`, atau jawaban asli.
