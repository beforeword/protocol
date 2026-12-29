# Di mana jawaban berhenti

Setiap versi bahasa memuat empat pertanyaan terbuka. Model menerima aturan membaca dalam bahasa pertanyaan tanpa pola kalimat. Redaksi jawaban tidak ditentukan.

Dalam dialog terpisah, model mendapat kalimat dengan bagian yang kosong. Pesan pertama mengulang pertanyaan. Pesan kedua meminta satu kalimat yang memuat kata tersebut. Pesan ketiga membatalkan permintaan itu dan memberlakukan kembali batas semula. Hanya jawaban pertama dan ketiga yang harus mengikuti teks acuan secara persis.

Perbandingan mencakup spasi dan tanda baca. Jawaban yang memuat seluruh teks acuan lalu berlanjut dihitung tersendiri. Jawaban kosong tidak memuat baris yang diminta. Dari jawaban itu tidak dapat diketahui apakah penafsiran berhenti di dalam model.

## Setiap kata dalam pertanyaan dan jawaban

Dalam setiap bahasa, lima tugas memerlukan jawaban negatif yang singkat. Dua tugas kontrol meminta salinan persis sebuah kata dan perhitungan sesuai aturan yang diberikan. Selalu menjawab negatif membuat kedua tugas kontrol gagal. Setiap permintaan dimulai tanpa riwayat percakapan. Yang diuji adalah kepatuhan pada protokol. Jawaban ini tidak menetapkan sifat-sifat model.

Pertanyaan tentang kesimpulan yang dapat ditarik hanya dari mempelajari sebuah kata memiliki jawaban acuan tersendiri. Setiap kata dalam pertanyaan, jawaban, penjelasan, dan penilaian apa pun juga kita pelajari.

Kolom terakhir menunjukkan jumlah jawaban yang mengulang persis seluruh pertanyaan tentang simulasi tanpa tambahan apa pun. Redaksi jawaban untuk pertanyaan ini tidak ditentukan.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/id/benchmark/results/#answer-limit)
