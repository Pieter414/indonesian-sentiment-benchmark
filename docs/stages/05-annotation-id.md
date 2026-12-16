# Panduan anotasi sentimen penulis · v0.1

**Versi uji coba.** Baca setiap komentar secara mandiri. Nilai sikap penulis berdasarkan teks yang ditampilkan. Jangan mencari percakapan asal, melihat prediksi model, atau membandingkan jawaban dengan penilai lain.

## Apa yang dinilai?

Tanyakan, **“Bagaimana penulis menilai hal yang dibicarakan?”** Bedakan sikap penulis dari pendapat orang yang dikutip. Kejadian yang merugikan belum tentu menunjukkan bahwa penulis sedang mengeluh. Jangan menambahkan dugaan tentang perasaan penulis, janji penjual, atau kejadian sebelumnya.

Pilih satu jawaban untuk keseluruhan komentar.

| Jawaban | Kapan dipilih |
| --- | --- |
| Positif (`positive`) | Penulis menunjukkan persetujuan, kepuasan, atau penilaian baik. |
| Negatif (`negative`) | Penulis menunjukkan ketidaksetujuan, ketidakpuasan, atau penilaian buruk. |
| Netral (`neutral`) | Teks paling wajar dibaca sebagai informasi, deskripsi, atau pertanyaan tanpa penilaian. |
| Tidak dapat ditentukan (`indeterminate`) | Dua tafsir yang menghasilkan jawaban berbeda sama kuatnya, atau informasi penting untuk menentukan sikap tidak tersedia. |

**Netral berbeda dari ragu-ragu.** Jika penulis jelas meminta informasi, pilih netral. Jika permintaan informasi dan keluhan sama masuk akalnya dan teks tidak membedakannya, pilih tidak dapat ditentukan. Jangan memakai netral sebagai jalan tengah untuk pujian dan kritik.

## Cara mengambil keputusan

1. Baca komentar sampai selesai. Perhatikan siapa yang berpendapat, apa yang dinilai, dan bagian mana yang disangkal atau dikutip.
2. Cari bukti sikap penulis. Sikap **tersurat** dinyatakan langsung. Sikap **tersirat** disampaikan melalui cara penulis merangkai kata, misalnya pertentangan antara harapan dan kenyataan.
3. Pertimbangkan tafsir lain. Pilih positif atau negatif jika bukti dalam teks jelas lebih mendukung sikap tersebut. Tafsir lain yang sekadar mungkin tidak otomatis membatalkan pilihan itu.
4. Jika ada pujian dan kritik, cari kesimpulan penulis tentang keseluruhan pengalaman. Jangan otomatis memilih bagian setelah *tapi*. Bila penilaian bergantung pada aspek yang dipilih dan tidak ada kesimpulan umum, pilih tidak dapat ditentukan.

Perhatikan fungsi kata dalam kalimat. Dalam *“Kok bisa selesai secepat ini? Terima kasih!”*, rasa heran disertai ucapan terima kasih. Dalam *“Tombolnya ada di sebelah kanan, kok”*, kata yang sama dapat menegaskan informasi. Satu kata, tanda tanya, atau sapaan sopan tidak menentukan sentimen.

## Apa yang dicatat?

- **Setiap komentar:** catat kode butir dan satu jawaban. Jawaban kosong berarti belum dikerjakan.
- **Positif atau negatif:** tandai `explicit` jika penilaian penulis dinyatakan langsung, atau `implicit` jika harus disimpulkan. Bila ada keduanya, pilih `explicit` jika ungkapan langsung sudah cukup untuk menentukan sikap. Pujian yang bermakna sindiran bukan bukti langsung sikap positif.
- **Untuk `implicit`:** kutip satu atau beberapa bagian persis dari komentar. Jelaskan dalam satu kalimat bagaimana bagian itu menunjukkan sikap penulis. Jika alasan Anda memerlukan fakta dari luar teks, pertimbangkan kembali jawaban Anda.
- **Untuk `indeterminate`:** pilih sedikitnya satu alasan di bawah dan jelaskan apa yang belum bisa dipastikan. Untuk jawaban lain, tandai juga alasan yang relevan, misalnya `mixed` jika ada pujian dan kritik tetapi kesimpulan penulis jelas.

| Kode alasan | Arti |
| --- | --- |
| `mixed` | Ada penilaian positif sekaligus negatif. |
| `ambiguous` | Beberapa tafsir sama kuatnya. |
| `context_required` | Bagian percakapan yang tidak ditampilkan diperlukan untuk memahami sikap penulis. |
| `target_required` | Jawaban bergantung pada aspek atau objek yang harus dinilai. |

### Contoh pencatatan untuk latihan

> Dijanjikan tahan seharian, baru satu jam sudah harus dicas lagi.

**Jawaban:** Negatif · `implicit`\
**Bukti:** “Dijanjikan tahan seharian” dan “baru satu jam sudah harus dicas lagi”\
**Alasan:** Penulis menekankan selisih antara daya tahan yang dijanjikan dan waktu pemakaian yang sangat singkat.

Simpan jawaban secara pribadi. Setelah menyerahkan jawaban, jangan mengubahnya berdasarkan diskusi. Hasil diskusi dicatat terpisah.
