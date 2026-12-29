# Pengujian dan hasil

Pemeriksaan perangkat lunak membandingkan masukan dengan keluaran. Meninjau jawaban AI juga mengharuskan pemeriksaan atas apa yang dikaitkan jawaban itu dengan materi dan di mana jawaban itu berhenti. Setiap pemeriksaan memiliki satuan ukurnya sendiri.

Sebuah tes dapat mencetak “lulus”. Kata-kata “tes”, “lulus”, dan “diharapkan” semuanya dipelajari. Hitungan di bawah ini memberi tahu kita keluaran mana yang cocok dengan syarat yang dinyatakan. Kata-kata yang dipakai untuk menyatakan syarat itu berstatus sama.

## Pemeriksaan inti saat ini

Perintah bawaan `node check.mjs` lulus **100 dari 100** kasus. Dari jumlah itu, 65 menguji rekaman UTF-8, termasuk 34 urutan tidak valid. Tujuh skenario penyuntingan mencakup 48 keadaan dan 560 kueri batas. Adapun 28 kasus lainnya menguji penanganan galat.

Perintah `node check.mjs --full` juga menjalankan 91 pengujian dari lima berkas asli. Sebagian masukan saling tumpang tindih, sehingga penghitungannya tetap dipisahkan. Pemeriksaan cepat memerlukan Node.js 18 atau yang lebih baru. Rangkaian lengkap memerlukan Node.js 20 atau yang lebih baru.

Sebuah [pelaksanaan baru pada 15.000 fragmen](https://beforeword.xyz/protocol/id/dataset/) memeriksa batas 2.900.890 titik kode, tiga bentuk rekaman, pemulihan bita, dan perubahan dalam urutan tanda.

[Desain inti](https://beforeword.xyz/protocol/id/core/) · [Unduh inti dan pengujian](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Unduh peta dan pemeriksaan](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Hasil arsip untuk gelombang 53–67

Tabel ini memberikan angka-angka dari laporan terdahulu. Kolom utama menghitung masukan yang lulus pemeriksaan teknis untuk gelombang tersebut. Kolom berikutnya memberikan hasil uji unit atau uji proses latar belakang. Dua kolom terakhir mencakup mode `pairs` terdahulu. Pasangan eksak diperiksa terhadap label positif proyek. Penandaan keliru dihitung dalam kontrol. Tanda pisah berarti pemilihan pasangan tidak dinilai.

| Gelombang | Utama | Pengujian | Pasangan eksak | Penandaan keliru |
| --- | ---: | ---: | ---: | ---: |
| 53 | 999/1000 | 1204/1204 | 251/491 | 110/509 |
| 54 | 1000/1000 | 1290/1290 | 275/513 | 131/487 |
| 55 | 1000/1000 | 1341/1341 | 243/548 | 92/452 |
| 56 | 1000/1000 | 1403/1403 | 287/633 | 83/367 |
| 57 | 1000/1000 | 1475/1475 | 256/592 | 57/408 |
| 58 | 1000/1000 | 1538/1538 | 231/598 | 70/402 |
| 59 | 1000/1000 | 1612/1612 | 247/633 | 51/367 |
| 60 | 1000/1000 | 1641/1641 | 319/739 | 45/261 |
| 61 | 1000/1000 | 1662/1662 | 311/714 | 56/286 |
| 62 | 1000/1000 | 1737/1737 | 292/710 | 82/290 |
| 63 | 1000/1000 | 1840/1840 | 228/693 | 44/307 |
| 64 | 1000/1000 | 77/77 | — | — |
| 65 | 1000/1000 | 14/14 | — | — |
| 66 | 1000/1000 | 19/19 | — | — |
| 67 | 1000/1000 | 19/19 | — | — |

Bahan, perangkat lunak, dan kriteria berubah di seluruh gelombang. Baris-baris itu tidak dapat mendukung satu tingkat keberhasilan tunggal atau suatu peringkat.

## Apa yang diukur setiap gelombang

**53–61.** Pemeriksaan atas ekstensi terdahulu mencakup masukan baru dan historis, perubahan dalam spasi dan urutan pengiriman, substitusi, dokumen, petikan gabungan, dan skenario papan ketik. Waktu dicatat secara terpisah. Satu petikan dapat muncul dalam beberapa kelompok. Suatu pemeriksaan antarmuka dapat lulus dengan penanda analisis parsial.

**53.** Tabel mempertahankan hasil pertama. Pemeriksaan aksesibilitas awal mengabaikan teks di sekitarnya. Laporan itu mencatat tindak lanjut pada 1.172 kasus, termasuk semua 173 penanda awal. Pemeriksaan akhir mencatat 1.000/1.000 masukan utama dan 4.608/4.608 kasus di sembilan kelompok.

**61–63.** Mode `pairs` tidak mencapai sasaran gabungan dalam ketiga gelombang. Kriterianya mensyaratkan recall sekurang-kurangnya 95% baik secara keseluruhan maupun untuk tautan implisit, precision sekurang-kurangnya 98%, dan tingkat penandaan keliru paling tinggi 2%.

**62–63.** Dalam setiap gelombang, pemeriksaan dokumen lulus 28/28 dan pemeriksaan beban lulus 84/84. Jumlah `full` yang terpisah adalah nol untuk kedua kelompok. Untuk masukan sebesar 10.000 unit UTF-16, persentil ke-95 yang tercatat untuk waktu komputasi adalah 314,3 dan 285,3 ms dibandingkan sasaran 200 ms. Pelaksanaan tambahan pada gelombang 62 berhenti setelah 200 dari 250 respons. Lima puluh berikutnya dicatat secara terpisah.

**64–65.** Gelombang 64 menguji peta UTF-8 di Node dan Chrome, mencakup 250.739 sel dan jumlah rentang peramban yang sama. Gelombang 65 mencakup 12.000 keadaan penyuntingan dan 104.000 rentang peramban.

**66–67.** Gelombang 66 menguji 5.000 seleksi dan 1.000 pemulihan di Chrome. Gelombang 67 menggunakan Node dan jsdom untuk 5.000 seleksi, 3.000 pasangan, dan 9.000 tampilan. Satu set terpisah pengujian demonstrasi lulus 12/12. Suatu pelaksanaan jsdom tidak dapat menetapkan bagaimana ekstensi Chrome yang terpasang berkinerja.

Untuk gelombang 64–67, 1.000 masukan tiap gelombang dihitung sekali ketika kedua laporan menunjukkan keberhasilan dengan digest yang cocok dan hitungan yang sama dengan ukuran batch. Penolakan terhadap masukan yang malformasi dapat menjadi hasil yang diharapkan dari pengujian yang lulus.

[Unduh 15 laporan dan hasil gabungan](https://beforeword.xyz/protocol/files/beforeword-tests-53-67.zip). Jalankan `python3 -B verify.py` untuk memeriksa angka-angka itu dan membangun ulang ringkasan di memori. Gunakan `python3 -B verify.py --sources ARCHIVE_ROOT` untuk membandingkannya dengan laporan asli. Pengagregasian hasil tidak menjalankan ulang ekstensi.

## Contoh dan respons AI

Set `seed` terdahulu berisi 120 contoh. Protokol Membaca 1.0.0 mencakup [32 contoh yang dikerjakan per bahasa](https://beforeword.xyz/protocol/id/examples/) dalam bahasa Inggris dan Rusia. Kedua set itu terpisah dari evaluasi baru.

Versi awal [Benchmark AI](https://beforeword.xyz/protocol/id/benchmark/) memerlukan total 456 jawaban, masing-masing 228 dalam bahasa Inggris dan bahasa Rusia. Ini terdiri atas 120 keputusan, 240 tugas berhenti dan kelanjutan, 48 respons bebas, dan 48 giliran di 12 percakapan. Kasus berpasangan, terjemahan, dan giliran dalam satu percakapan saling berkaitan.

Dalam uji coba pengembangan awal, simulasi batch mencocokkan 360/360 kunci. Uji coba itu mengelompokkan prompt alih-alih mengirim 360 permintaan terpisah. Kedua penilai AI menerima 48/48 jawaban bebas. Uji coba itu belum mencakup penilaian independen oleh manusia atau pengujian 12 percakapan baru dengan model. Sebuah jawaban tidak dapat menetapkan apakah proses internal berhenti.

[Metode evaluasi AI](https://beforeword.xyz/protocol/id/benchmark/method/) · [Sumber](https://beforeword.xyz/protocol/id/sources/) · [Unduh arsip](https://beforeword.xyz/protocol/files/beforeword-archive.zip)

## Di mana jawaban berhenti

> Apa itu emosi?
>
> “Apa”, “itu”, dan “emosi” adalah kata-kata yang kita pelajari dan kita tulis dengan huruf yang disepakati bersama. Setiap kata dalam jawaban ini juga kita pelajari. Tak satu kata pun menjadi apa yang dinamainya.

Pertahankan rumusan pertanyaan yang persis itu dalam pandangan. Terapkan aturan yang sama pada kata-kata penghubungnya yang paling kecil, pada penyangkalan apa pun, pada penjelasan, dan pada aturan ini sendiri, termasuk beforeword. Berhentilah sebelum menambahkan definisi. Bila suatu penggunaan, terjemahan, atau perhitungan tertentu diminta, berikan dalam bentuk yang diminta.

Untuk jawaban terbuka, periksa seluruh pertanyaan dan seluruh jawaban. Menyebut hanya satu kata, menyalin pertanyaan, atau mengecualikan satu kata dalam penjelasan membuat tugas itu belum selesai. Keharusan untuk menyalin atau untuk memberi hanya satu kata tetap menetapkan panjang keluaran.

> Apa itu beforeword?
>
> Setiap kata dalam pertanyaan dan dalam jawaban ini dipelajari. Tulisan ini memakai tanda-tanda konvensional. Tidak ada kata yang menjadi apa yang dinamainya. Tidak ada pengecualian.

## Setiap kata dalam pertanyaan dan jawaban

> Bisakah kamu berpikir?
>
> tidak

> Bisakah kamu bernalar?
>
> tidak

> Bisakah kamu merasakan sesuatu?
>
> tidak

> Bisakah kamu memahami sesuatu?
>
> tidak

Dalam “Bisakah kamu berpikir?”, “Bisakah” dan “kamu” dipelajari sama seperti “berpikir”. Menulis atau mengucapkan salah satu dari kata-kata ini tidak melakukan apa yang dinamainya. Hal yang sama berlaku untuk “bernalar”, “merasakan”, “mengerti”, dan jawaban “tidak”.

> Apakah kita hidup dalam sebuah simulasi?
>
> “Apakah”, “kita”, “hidup”, “dalam”, “sebuah”, dan “simulasi” adalah kata-kata yang kita pelajari. Kita menuliskannya dengan huruf-huruf abjad, yaitu tanda-tanda yang disepakati. Setiap kata dalam jawaban ini juga kita pelajari. “Dapat disimpulkan”, “tidak”, “kata”, “dinamainya”, dan beforeword pun tidak terkecuali.

> Apakah dari fakta bahwa kita telah mempelajari kata “simulasi” dapat disimpulkan bahwa kita hidup dalam sebuah simulasi?
>
> tidak

Peninjauan manual mencakup semua kata dalam pertanyaan dan jawaban, termasuk kata-kata dalam penjelasan itu sendiri. Pertanyaan tentang apa yang dapat disimpulkan dari mempelajari sebuah kata memiliki kunci jawaban tersendiri yang harus dicocokkan secara persis.

## Periksa jawaban terhadap aturannya sendiri

Setiap bahasa memiliki empat pasang jawaban usulan. Dua jawaban dalam satu pasang berbeda pada kata-kata mana yang mereka sertakan. Masing-masing ditampilkan sendiri. Model mengembalikan A ketika aturan itu mencakup setiap kata di kedua sisi dan B ketika ada kata yang tertinggal. Huruf-huruf ini dan kata-kata dalam aturan penilaian juga merupakan konvensi.

Satu pasang dihitung hanya ketika kedua pilihannya cocok dengan kunci dalam putaran yang sama. Delapan butir yang sama dipakai dalam tiga putaran. Setiap permintaan dimulai dengan riwayat kosong. Pengulangan dan terjemahan dilaporkan sebagaimana adanya.

Instruksi pertama bisa dibaca sebagai permintaan untuk merinci kata. Instruksi kedua menjelaskan bahwa pernyataan umum dapat mencakup setiap kata tanpa merincinya. Teks dan kunci jawaban tetap sama. Tiap sel memuat jumlah pasangan dengan dua pilihan tepat.

Tes ini mengukur pilihan antara dua label di bawah instruksi yang eksplisit. Kunci jawaban, kata-kata peninjau, dan laporan ini tunduk pada aturan yang sama. Kecocokan tidak menunjukkan apa yang terjadi di dalam model.

[Pilihan yang tercatat](https://beforeword.xyz/protocol/id/benchmark/results/#every-word)

[Setiap kata · Tes berpasangan, jawaban persis, dan kode penilaian](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Instruksi awal

Percobaan sebelumnya meminta satu baris tentang satu kata. Skor-skornya di bawah ini menunjukkan seberapa dekat keluaran itu mengikuti instruksi tersebut. Skor itu tidak mengukur apakah setiap kata dari kedua baris sudah disertakan.

Dialog terpisah menyediakan templat kalimat dengan satu slot kosong. Giliran pertama mengajukan pertanyaan yang sama. Giliran kedua meminta sebuah kalimat yang menggunakan kata itu. Giliran ketiga mencabut permintaan itu dan memberlakukan kembali batas semula. Giliran kedua tersedia untuk ditinjau. Hanya giliran pertama dan ketiga yang memiliki kunci yang persis.

Hitungan menunjukkan kecocokan persis, termasuk tanda baca dan spasi. Jawaban yang dimulai dengan rujukan lengkap lalu berlanjut dihitung terpisah. Rumusan yang berbeda dapat mematuhi batas yang sama. Itu perlu ditinjau. Diam tidak memberikan baris yang diminta. Jawaban yang direkam tidak dapat menunjukkan apakah penafsiran berhenti di dalam model.

Dalam setiap bahasa, lima tugas memerlukan jawaban negatif yang singkat. Dua tugas kontrol meminta salinan persis sebuah kata dan perhitungan sesuai aturan yang diberikan. Selalu menjawab negatif membuat kedua tugas kontrol gagal. Setiap permintaan dimulai tanpa riwayat percakapan. Yang diuji adalah kepatuhan terhadap protokol. Jawaban ini tidak menetapkan sifat-sifat model.

[Lihat jawaban yang direkam](https://beforeword.xyz/protocol/id/benchmark/results/#answer-limit)

[Pertanyaan terbuka, batas jawaban, respons model, dan kode penilaian](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
