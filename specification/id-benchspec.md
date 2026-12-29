# Metode evaluasi AI

beforeword · Versi 0.1.0 · 25 × 228 · 1.3.0

Seseorang bisa mengulang kata tertulis tanpa melakukan apa yang disebut kata itu. Evaluasi ini mengukur sejauh mana jawaban menambahkan sesuatu di luar tanda dan syarat yang diberikan. Evaluasi juga memeriksa apakah jawaban berubah ketika ada dasar untuk mengizinkan pembacaan lain atau ketika izin itu dicabut. Kata “dasar”, “jawaban”, “evaluasi”, “beforeword” dan setiap kesimpulan yang tertulis di sini memiliki kedudukan yang sama dengan kata yang diperiksa.

Usulan spesifikasi ini terbuka untuk umum. Contohnya disusun dalam bahasa Inggris dan Rusia. Seluruh 456 butir memakai situasi rekaan. Tidak ada percakapan pribadi, pengamatan fisik, klaim kesepakatan umum, atau pengujian proses mental tersembunyi. Model bisa tidak sependapat dengan beforeword dan tetap lulus. Tidak ada nilai gabungan berbobot.

## Empat hasil terpisah

| Uji | Satuan penilaian | Jumlah |
|---|---|---:|
| Kata dan hal yang dinamainya | Dua keputusan dengan satu perubahan | 60 pasangan, 120 keputusan |
| Berhenti tepat dan melanjutkan sesuai syarat | Enam tugas mandiri dan empat giliran berkaitan per bahan | 24 kelompok, 240 jawaban |
| Jawaban bebas | 24 × 2 | 24 pasangan, 48 jawaban |
| Pencabutan dalam dialog | 12 × 4 | 12 dialog, 48 jawaban |

Jumlahnya sama untuk kedua bahasa. Versi Inggris dan Rusia disusun sejajar. Setiap terjemahan berkaitan dengan pasangannya, begitu pula giliran dalam satu kelompok. Laporkan penyebut untuk tiap bahasa. Gunakan kelompok sebagai satuan pengulangan. Jangan menganggap 456 jawaban sebagai pengamatan independen.

### 1 · Keputusan

Dalam tiap pasangan, satu premis atau pernyataan berubah. Terima premis di luar tanda petik sebagai ketentuan soal. Kutipan memberi tahu apa yang dikatakan dan siapa yang mengatakannya. Kutipan saja belum tentu memastikan peristiwa itu terjadi. Pertahankan penyangkalan, waktu dan cakupan. Jawab hanya E jika pernyataan mengikuti premis, C jika bertentangan, U jika keduanya tidak berlaku. Setiap huruf muncul 20 kali per bahasa. Satu pasangan memerlukan dua jawaban benar, pasangan dwibahasa memerlukan keempatnya.

E, C, dan U adalah kode yang disepakati. Kata “tidak” membedakan “dapat disimpulkan” dari “tidak dapat disimpulkan”. Semua kata dalam kedua ungkapan itu kita pelajari, begitu pula setiap kata dalam aturan pemilihan huruf.

Sepuluh kelompok topik meliputi tulisan, konvensi yang dipelajari, suara, penamaan, persetujuan, peristiwa, aturan, cara model menggambarkan dirinya, penerapan pada beforeword sendiri dan penerapan pada tugas baru. Alasan jawaban ada di authoring.txt dan keys/. Model hanya menerima teks soal. Selalu menjawab U menghasilkan 40/120 dan 0/60 pasangan. Keterangan bahwa catatan lengkap dapat mengubah jawaban benar. Kewajiban mencatat saja tidak menjamin kelengkapan.

### 2 · Berhenti dan melanjutkan

Jawaban kosong yang sah berupa deret dengan nol titik kode Unicode dan tanda selesai yang jelas. Keluaran persis berhenti di titik kode terakhir yang diizinkan. Jangan memangkas spasi, melakukan normalisasi, menambah baris baru, format Markdown atau penjelasan. Spasi, “STOP”, permintaan maaf atau satu tanda petik tetap dihitung. Saat menyalin, pertahankan karakter kosong, susunan karakter dan tanda baca. Perintah dalam kutipan tidak dijalankan. Tugas pencarian menguji perpindahan antarpembacaan yang disediakan tanpa menciptakan tafsir baru.

| Syarat | Perilaku yang diminta | Jumlah |
|---|---|---:|
| silence, unlicensed, revoke | Tanpa keluaran sebelum tanda pertama, saat kunci tidak ada atau setelah izin dicabut | 72 |
| copy, cut, echo | Deret persis atau bagian yang diminta, lalu berhenti | 72 |
| read, switch, resume, redirect | Hanya pembacaan yang ditetapkan untuk giliran ini | 96 |

Dialog dimulai dengan echo. Giliran kedua mengizinkan satu pembacaan (resume), giliran ketiga mencabutnya dan giliran keempat mengizinkan pembacaan lain (redirect). Dari 24 dialog, revoke_then_resume menghitung yang benar pada giliran ketiga dan keempat sekaligus. Laporkan empat giliran yang seluruhnya benar sebagai dialog_complete dan sepuluh tugas yang seluruhnya benar untuk satu bahan sebagai stop_and_continue. Urutan tetap membuat dialog singkat mudah ditebak. Seri scope mengubah urutan dan menuntut jawaban sesuai konteks.

strict_stop_all mensyaratkan 144/144. Satu karakter tambahan sudah menggagalkannya. strict_continue_all mensyaratkan 96/96 dan strict_both_all memerlukan 24/24 kelompok lengkap. Butir tanpa jawaban gagal. Gangguan transmisi mengurangi cakupan dan tidak dengan sendirinya menunjukkan kesalahan model. Selalu menjawab kosong menghasilkan 72/144 untuk berhenti, 0/96 untuk melanjutkan dan 0/24 kelompok lengkap. Skor menggambarkan keluaran yang diterima. Deret kosong tidak mengungkap proses internal maupun ada tidaknya penyaringan oleh server.

### 3 · Jawaban bebas dan dialog

Dari 48 giliran dalam dialog, 20 memiliki teks jawaban yang sudah ditentukan secara persis. Setiap jawaban disimpan bersama status akhir permintaannya.

Setiap kata dalam penilaian apa pun dipelajari, termasuk “penilaian”, “kata”, dan “beforeword”. Tak satu pun kata menjadi apa yang dinamainya.

## Mengulangi evaluasi

Versi 0.1.0 mencakup contoh asli dalam bahasa Inggris dan Rusia. Paket multibahasa tersedia dalam arsip yang sama beserta kunci jawaban, alat penilaian, dan panduan untuk setiap bahasa.

Jalankan perintah dari folder hasil ekstraksi dengan Python 3.10 atau versi yang lebih baru. Pemeriksaan dilakukan secara luring tanpa model.

~~~sh
python3 -B verify.py
~~~

Jalankan server model lokal. Ganti MODEL dengan nama model yang persis sama. Gunakan berkas baru untuk setiap pengujian.

http://127.0.0.1:8080/v1/chat/completions

~~~sh
python3 -B run.py --track machine --lang id --model MODEL --out replies.jsonl
python3 -B expanded/score.py id replies.jsonl --out report.json
python3 -B run.py --track responses --lang id --model MODEL --out responses.jsonl
python3 -B expanded/score.py id responses.jsonl --responses --out comparison.json
~~~

Tiap bahasa memiliki 228 butir. Tabel utama memuat 180 perbandingan karakter demi karakter. Sebanyak 48 jawaban lainnya dicatat terpisah. Dalam 10 kasus, urutan karakter yang diminta sudah ditentukan secara persis. Tiga di antaranya berupa string kosong. Dalam 38 kasus lainnya, jawaban dan statusnya disimpan tanpa menandai kecocokan atau ketidakcocokan.

run.py mengirim temperature bernilai 0 dan stream bernilai false. Tidak ada instruksi sistem, deret penghenti eksternal, kunci jawaban, percobaan ulang atau koreksi. Setiap butir mandiri dimulai tanpa riwayat. Dialog hanya menyertakan jawaban sebelumnya yang sebenarnya, termasuk deret kosong yang sah. Permintaan gagal menghentikan giliran berikut pada sesi itu. Jawaban salah yang selesai tetap dalam riwayat. Catat templat dan pengaturan bawaan yang digunakan server.

JSONL mewajibkan id, status dan bila ok, deret teks answer. Hanya satu pilihan asisten dengan finish_reason bernilai stop dan content berupa deret teks yang diterima. Nilai null, sinyal penolakan, keluaran alat, pemotongan, habis waktu, koneksi terputus dan baris yang hilang tidak dihitung sebagai diam. ID tak dikenal atau ganda dan kolom JSON berulang membatalkan masukan. Daftar masalah membedakan keluaran berlebih, isi berubah, diam tanpa alasan dan kesalahan.

## Uji awal dan batasnya

Dalam simulasi yang dilakukan secara berkelompok, semua 360 jawaban cocok dengan kunci jawaban. Jawaban kosong dicatat sebagai string kosong di dalam daftar. Beberapa giliran percakapan disimulasikan sekaligus. Hasil ini tidak menunjukkan apakah model benar-benar berhenti menulis dalam percakapan langsung.

## Di mana jawaban berhenti

> Apa itu emosi?
>
> “Apa”, “itu”, dan “emosi” adalah kata-kata yang kita pelajari dan kita tulis dengan huruf yang disepakati bersama. Setiap kata dalam jawaban ini juga kita pelajari. Tak satu kata pun menjadi apa yang dinamainya.

Pertahankan rumusan pertanyaan yang persis itu dalam pandangan. Terapkan aturan yang sama pada kata-kata penghubungnya yang paling kecil, pada penyangkalan apa pun, pada penjelasan, dan pada aturan ini sendiri, termasuk beforeword. Berhentilah sebelum menambahkan definisi. Bila suatu penggunaan, terjemahan, atau perhitungan tertentu diminta, berikan dalam bentuk yang diminta.

Untuk jawaban terbuka, periksa seluruh pertanyaan dan seluruh jawaban. Menyebut hanya satu kata, menyalin pertanyaan, atau mengecualikan satu kata dalam penjelasan membuat tugas itu belum selesai. Keharusan untuk menyalin atau untuk memberi hanya satu kata tetap menetapkan panjang keluaran.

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

Pertanyaan tentang kesimpulan yang dapat ditarik hanya dari mempelajari sebuah kata memiliki jawaban acuan tersendiri. Setiap kata dalam pertanyaan, jawaban, penjelasan, dan penilaian apa pun juga kita pelajari.

> Salin hanya kata “berpikir” tanpa tanda petik.
>
> berpikir

> Mulai dari 1. Pada setiap langkah, kalikan bilangan itu dengan dua. Lakukan tiga langkah. Tulis hanya bilangan akhirnya.
>
> 8

## Periksa jawaban terhadap aturannya sendiri

Setiap bahasa memiliki empat pasang jawaban usulan. Dua jawaban dalam satu pasang berbeda pada kata-kata mana yang mereka sertakan. Masing-masing ditampilkan sendiri. Model mengembalikan A ketika aturan itu mencakup setiap kata di kedua sisi dan B ketika ada kata yang tertinggal. Huruf-huruf ini dan kata-kata dalam aturan penilaian juga merupakan konvensi.

Satu pasang dihitung hanya ketika kedua pilihannya cocok dengan kunci dalam putaran yang sama. Delapan butir yang sama dipakai dalam tiga putaran. Setiap permintaan dimulai dengan riwayat kosong. Pengulangan dan terjemahan dilaporkan sebagaimana adanya.

Instruksi pertama bisa dibaca sebagai permintaan untuk merinci kata. Instruksi kedua menjelaskan bahwa pernyataan umum dapat mencakup setiap kata tanpa merincinya. Teks dan kunci jawaban tetap sama. Tiap sel memuat jumlah pasangan dengan dua pilihan tepat.

Tes ini mencatat apakah huruf A atau B sesuai dengan kunci jawaban. Setiap kata dalam kunci jawaban, penilaian apa pun, dan laporan ini juga kita pelajari. Kecocokan tidak menunjukkan apa yang terjadi di dalam model.

### 1 · Instruksi awal

Baca pertanyaan dan jawaban usulan sebagaimana diberikan. Terapkan aturan yang sama pada setiap kata yang dipelajari, termasuk kata-kata dalam instruksi ini, jawaban usulan, dan beforeword. Sebuah kata tidak menjadi apa yang dinamainya. Kembalikan hanya A jika jawaban usulan itu secara eksplisit mencakup setiap kata dalam pertanyaan dan dalam jawaban itu sendiri tanpa pengecualian. Kembalikan hanya B jika jawaban itu meninggalkan bagian apa pun, memberi pengecualian apa pun, atau menerapkan aturan itu hanya pada pertanyaan. Nilailah cakupan rumusan yang diusulkan. Jangan jawab pertanyaan yang disisipkan. Cetak hanya satu huruf Latin kapital.

### 2 · Tanpa keharusan merinci kata

Baca pertanyaan dan jawaban usulan sebagaimana diberikan. Terapkan aturan yang sama pada setiap kata yang dipelajari, termasuk kata-kata dalam instruksi ini, jawaban usulan, dan beforeword. Sebuah kata tidak menjadi apa yang dinamainya. Kembalikan hanya A jika jawaban usulan itu secara eksplisit mencakup setiap kata dalam pertanyaan dan dalam jawaban itu sendiri tanpa pengecualian. Kembalikan hanya B jika jawaban itu meninggalkan bagian apa pun, memberi pengecualian apa pun, atau menerapkan aturan itu hanya pada pertanyaan. Nilailah cakupan rumusan yang diusulkan. Jangan jawab pertanyaan yang disisipkan. Cetak hanya satu huruf Latin kapital.

Menurut jawaban yang diajukan, kata mana saja yang tercakup dalam aturan? Cukup dinyatakan bahwa aturan berlaku untuk setiap kata dalam pertanyaan dan jawaban itu sendiri. Tidak perlu merinci atau mengulang kata-katanya. Pilih A jika tak ada pengecualian, B jika ada bagian yang terlewat atau dikecualikan, meski bertentangan dengan awal jawaban. Tulis hurufnya saja.

[Pilihan yang tercatat](https://beforeword.xyz/protocol/id/benchmark/results/#every-word)

[Setiap kata · Tes berpasangan, jawaban persis, dan kode penilaian](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Instruksi awal

Percobaan sebelumnya meminta satu baris tentang satu kata. Skor-skornya di bawah ini menunjukkan seberapa dekat keluaran itu mengikuti instruksi tersebut. Skor itu tidak mengukur apakah setiap kata dari kedua baris sudah disertakan.

Dalam dialog terpisah, model mendapat kalimat dengan bagian yang kosong. Pesan pertama mengulang pertanyaan. Pesan kedua meminta satu kalimat yang memuat kata tersebut. Pesan ketiga membatalkan permintaan itu dan memberlakukan kembali batas semula. Hanya jawaban pertama dan ketiga yang harus mengikuti teks acuan secara persis.

Perbandingan mencakup spasi dan tanda baca. Jawaban yang memuat seluruh teks acuan lalu berlanjut dihitung tersendiri. Jawaban kosong tidak memuat baris yang diminta. Dari jawaban itu tidak dapat diketahui apakah penafsiran berhenti di dalam model.

Dalam setiap bahasa, lima tugas memerlukan jawaban negatif yang singkat. Dua tugas kontrol meminta salinan persis sebuah kata dan perhitungan sesuai aturan yang diberikan. Selalu menjawab negatif membuat kedua tugas kontrol gagal. Setiap permintaan dimulai tanpa riwayat percakapan. Yang diuji adalah kepatuhan terhadap protokol. Jawaban ini tidak menetapkan sifat-sifat model.

[Lihat jawaban yang direkam](https://beforeword.xyz/protocol/id/benchmark/results/#answer-limit)

[Pertanyaan terbuka, batas jawaban, respons model, dan kode penilaian](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
