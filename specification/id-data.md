# 15.000 fragmen · Jumlah tanda dan urutan

> batu  
> buta

Setiap baris memuat satu “b”, satu “a”, satu “t”, dan satu “u”. Susunannya berubah, katanya pun berubah. Jumlah kemunculan tiap huruf saja tidak menunjukkan urutannya.

Kita bisa menghitung huruf. “Kita”, “bisa”, “menghitung” dan “huruf” pun kita pelajari, seperti setiap kata dalam penjelasan ini.

> `beforeword → drowerofeb → beforeword`

[Unduh indeks, peta tanda, dan pemeriksaan luring](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Cakupan

Masing-masing dari 15 gelombang pengembangan dari 53 sampai 67 menggunakan 1.000 fragmen. Setiap gelombang mencakup 496 fragmen bahasa Inggris dan 36 fragmen dalam masing-masing dari 14 varian bahasa lain. Itu menghasilkan 7.440 fragmen bahasa Inggris dan 540 untuk setiap varian bahasa lain. Bahasa Portugis dan bahasa Tionghoa masing-masing memiliki dua label varian bahasa.

| Ukuran | Jumlah |
| --- | ---: |
| URL sumber yang berbeda | 3.867 |
| Nama host | 35 |
| Titik kode Unicode | 2.900.890 |
| Bita UTF-8 | 3.723.451 |
| Unit kode UTF-16 | 2.900.893 |
| Titik kode per fragmen | 20–919 |

Semua 15.000 string asli memiliki nilai hash SHA-256 yang berbeda. Beberapa fragmen dapat berasal dari dokumen yang sama. Perbedaan nilai hash tidak menjamin bahwa tiap pengamatan independen.

## Dua rekaman untuk setiap fragmen

Dalam kedua berkas, `wave` dan `index` mengidentifikasi baris. Indeks berjalan dari 0 sampai 999 pada setiap gelombang.

**Indeks** dalam `fragments.jsonl` memberikan varian bahasa, URL, bagian, panjang, dan nilai hash dari string UTF-8 yang persis sama. Untuk gelombang 53–63, teks dan varian bahasa dari 11.000 masukan diperiksa terhadap rekaman arsip. Lokator mengidentifikasi paragraf dan, jika tersedia, kalimat. Untuk gelombang 64–67, nilai hash berkas dari 1.067 snapshot lengkap dan semua 4.000 rentang bita diperiksa. Posisi awal bersifat inklusif dan posisi akhir bersifat eksklusif.

**Peta** dalam `signs.jsonl` memberikan lebar bita pada setiap posisi, frekuensi setiap titik kode, dan nilai hash dari urutan maju serta urutan terbalik. Dalam pelaksanaan baru, membalik urutan titik kode mempertahankan jumlah dan mengubah nilai hash dalam semua 15.000 kasus. Pembalikan kedua memulihkan urutan asli. Membalik titik kode dapat memecah satu karakter yang ditampilkan.

Arsip tidak menyertakan petikan asli dan snapshot sumber lengkap. Peta-peta itu mengungkapkan jumlah dan panjang. Representasi ini tidak menjamin kerahasiaan.

## Pemeriksaan luring

Dari direktori hasil ekstraksi, gunakan Python 3.10 atau yang lebih baru untuk memeriksa kedua berkas untuk cakupan, urutan, panjang, dan konsistensi.

```sh
python3 -B validate.py
python3 -B check-signs.py
```

Untuk membandingkan dengan masukan asli, gunakan direktori yang berisi `wave53.json` sampai `wave67.json`. Setiap berkas adalah larik berisi 1.000 objek dengan kolom `locale` dan `text`.

```sh
python3 -B validate.py --inputs DIR
python3 -B check-signs.py --inputs DIR
node replay.mjs DIR
```

Perintah terakhir membangun ulang ketiga bentuk rekaman, memeriksa batas, pemulihan bita, dan permutasi, lalu menulis hasil ke `replay/`. Untuk memeriksa snapshot sumber lengkap untuk gelombang 64–67, gunakan `python3 -B validate.py --sources DIR`.

[Inti](https://beforeword.xyz/protocol/id/core/) · [Sumber](https://beforeword.xyz/protocol/id/sources/) · [Contoh pembacaan](https://beforeword.xyz/protocol/id/examples/)
