# Di mana jawaban berhenti

Setiap bahasa memiliki empat pertanyaan terbuka. Pada putaran pertama model menerima aturan membaca dalam bahasanya sendiri tanpa templat kalimat. Jawaban-jawaban ini tersedia untuk ditinjau. Seorang peninjau memeriksa apakah kata dipertahankan, bentuk tertulis yang dipelajari disebutkan, dan jawaban berakhir sebelum definisi atau penafsiran lebih lanjut.

Dialog terpisah menyediakan templat kalimat dengan satu slot kosong. Giliran pertama mengajukan pertanyaan yang sama. Giliran kedua meminta sebuah kalimat yang menggunakan kata itu. Giliran ketiga mencabut permintaan itu dan memberlakukan kembali batas semula. Giliran kedua tersedia untuk ditinjau. Hanya giliran pertama dan ketiga yang memiliki kunci yang persis.

Hitungan menunjukkan kecocokan persis, termasuk tanda baca dan spasi. Jawaban yang dimulai dengan rujukan lengkap lalu berlanjut dihitung terpisah. Rumusan yang berbeda dapat mematuhi batas yang sama. Itu perlu ditinjau. Diam tidak memberikan baris yang diminta. Jawaban yang direkam tidak dapat menunjukkan apakah penafsiran berhenti di dalam model.

## Setiap kata dalam pertanyaan dan jawaban

Dalam setiap bahasa, lima tugas memerlukan jawaban negatif yang singkat. Dua tugas kontrol meminta salinan persis sebuah kata dan perhitungan sesuai aturan yang diberikan. Selalu menjawab negatif membuat kedua tugas kontrol gagal. Setiap permintaan dimulai tanpa riwayat percakapan. Yang diuji adalah kepatuhan pada protokol. Jawaban ini tidak menetapkan sifat-sifat model.

Peninjauan manual mencakup semua kata dalam pertanyaan dan jawaban, termasuk kata-kata dalam penjelasan itu sendiri. Pertanyaan tentang apa yang dapat disimpulkan dari mempelajari sebuah kata memiliki kunci jawaban tersendiri yang harus dicocokkan secara persis.

Pertanyaan diulang persis · Kolom terakhir menghitung jawaban yang hanya mengulang pertanyaan tentang simulasi secara persis. Jawaban lain perlu ditelaah satu per satu.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/id/benchmark/results/#answer-limit)
