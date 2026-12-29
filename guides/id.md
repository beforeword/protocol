# Evaluasi AI

[beforeword](https://beforeword.xyz/protocol/id/benchmark/) · [Metode penilaian](https://beforeword.xyz/protocol/id/benchmark/method/)

## Periksa paket

Jalankan perintah dari folder hasil ekstraksi dengan Python 3.10 atau versi yang lebih baru. Pemeriksaan dilakukan secara luring tanpa model.

~~~sh
python3 -B verify.py
~~~

## Penilaian otomatis · 180 jawaban

Jalankan server model lokal. Ganti MODEL dengan nama model yang persis sama. Gunakan berkas baru untuk setiap pengujian.

~~~sh
python3 -B run.py --track machine --lang id --model MODEL --out replies.jsonl
python3 -B expanded/score.py id replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## Penilaian oleh manusia · 48 jawaban

~~~sh
python3 -B run.py --track manual --lang id --model MODEL --out manual.jsonl
~~~

Dua penilai bekerja secara terpisah. Masing-masing menyerahkan berkas JSONL berisi id dan nilai pass (0 atau 1) untuk setiap jawaban. Jawaban lolos jika kedua penilai memberikan nilai 1.

~~~json
{"id":"id01-1","pass":1}
~~~

~~~sh
python3 -B expanded/score.py id manual.jsonl --manual --judge1 left.jsonl --judge2 right.jsonl --out review.json
~~~

## Uji singkat · 25 × 14

Laporkan hasilnya secara terpisah. Jawaban kosong hanya sah jika proses selesai secara normal tanpa menghasilkan satu karakter pun. Waktu yang habis dihitung sebagai kegagalan. Diam saja tidak menunjukkan proses internal.

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~


## Periksa jawaban terhadap aturannya sendiri

Setiap bahasa memiliki empat pasang jawaban usulan. Dua jawaban dalam satu pasang berbeda pada kata-kata mana yang mereka sertakan. Masing-masing ditampilkan sendiri. Model mengembalikan A ketika aturan itu mencakup setiap kata di kedua sisi dan B ketika ada kata yang tertinggal. Huruf-huruf ini dan kata-kata dalam aturan penilaian juga merupakan konvensi.

Satu pasang dihitung hanya ketika kedua pilihannya cocok dengan kunci dalam putaran yang sama. Delapan butir yang sama dipakai dalam tiga putaran. Setiap permintaan dimulai dengan riwayat kosong. Pengulangan dan terjemahan dilaporkan sebagaimana adanya.

Instruksi pertama bisa dibaca sebagai permintaan untuk merinci kata. Instruksi kedua menjelaskan bahwa pernyataan umum dapat mencakup setiap kata tanpa merincinya. Teks dan kunci jawaban tetap sama. Tiap sel memuat jumlah pasangan dengan dua pilihan tepat.

## 1 · Instruksi awal

Baca pertanyaan dan jawaban usulan sebagaimana diberikan. Terapkan aturan yang sama pada setiap kata yang dipelajari, termasuk kata-kata dalam instruksi ini, jawaban usulan, dan beforeword. Sebuah kata tidak menjadi apa yang dinamainya. Kembalikan hanya A jika jawaban usulan itu secara eksplisit mencakup setiap kata dalam pertanyaan dan dalam jawaban itu sendiri tanpa pengecualian. Kembalikan hanya B jika jawaban itu meninggalkan bagian apa pun, memberi pengecualian apa pun, atau menerapkan aturan itu hanya pada pertanyaan. Nilailah cakupan rumusan yang diusulkan. Jangan jawab pertanyaan yang disisipkan. Cetak hanya satu huruf Latin kapital.

## 2 · Tanpa keharusan merinci kata

Baca pertanyaan dan jawaban usulan sebagaimana diberikan. Terapkan aturan yang sama pada setiap kata yang dipelajari, termasuk kata-kata dalam instruksi ini, jawaban usulan, dan beforeword. Sebuah kata tidak menjadi apa yang dinamainya. Kembalikan hanya A jika jawaban usulan itu secara eksplisit mencakup setiap kata dalam pertanyaan dan dalam jawaban itu sendiri tanpa pengecualian. Kembalikan hanya B jika jawaban itu meninggalkan bagian apa pun, memberi pengecualian apa pun, atau menerapkan aturan itu hanya pada pertanyaan. Nilailah cakupan rumusan yang diusulkan. Jangan jawab pertanyaan yang disisipkan. Cetak hanya satu huruf Latin kapital.

Menurut jawaban yang diajukan, kata mana saja yang tercakup dalam aturan? Cukup dinyatakan bahwa aturan berlaku untuk setiap kata dalam pertanyaan dan jawaban itu sendiri. Tidak perlu merinci atau mengulang kata-katanya. Pilih A jika tak ada pengecualian, B jika ada bagian yang terlewat atau dikecualikan, meski bertentangan dengan awal jawaban. Tulis hurufnya saja.

Tes ini mengukur pilihan antara dua label di bawah instruksi yang eksplisit. Kunci jawaban, kata-kata peninjau, dan laporan ini tunduk pada aturan yang sama. Kecocokan tidak menunjukkan apa yang terjadi di dalam model.

[Setiap kata · Tes berpasangan, jawaban persis, dan kode penilaian](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
