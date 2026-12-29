# beforeword · Peta rekaman dan suntingan yang dapat dibalik

Spesifikasi implementasi · 29 Desember 2026 · Kandidat rilis `1.0.0-rc.1`

Dalam [Protokol Membaca](https://beforeword.xyz/protocol/id/), baris “Kirill.” dan “Kirill!” berbeda pada satu posisi. Setiap tanda baca di akhir baris menempati satu byte. Peta panjang saja memberikan hasil yang sama untuk kedua baris. Rekaman penuh mempertahankan perbedaannya. Lapisan suntingan dapat mempertahankan baris pertama dan menampilkan baris kedua jika pemanggil memberikan perubahan itu. Tidak satu pun operasi tersebut menyediakan suara orang yang memanggil nama itu.

## 1. Cakupan dan versi

| Pengenal | Berlaku untuk | Titik masuk JavaScript |
| --- | --- | --- |
| `beforeword/1.0` | Rekaman, koordinat, dan koordinat ringkas | `dist/record.js` · `PROTOCOL` |
| `beforeword/transform/1.0` | Sesi, varian terproyeksi, dan riwayat tersimpan | `dist/index.js` · `TRANSFORM` |

Versi produk adalah 2.0. Dua string di atas mengidentifikasi format data. Cocokkan setiap string secara tepat, termasuk huruf besar-kecilnya. Versi paket acuan terpisah. Simpan kedua modul ES bersama-sama. Modul kedua mengimpor modul pertama dan mengekspor ulang API publiknya. Implementasi peta rekaman saja dapat menggunakan modul pertama secara mandiri.

Kontrak ini mencakup urutan yang diberikan kepada modul. Semua posisi menerima perlakuan yang sama, termasuk tanda baca, kata “beforeword”, dan nama bidang di bawah ini. Inti tidak memilih kutipan, tidak menetapkan pembacaan, dan tidak mengusulkan nilai untuk sebuah slot. Hanya suntingan eksplisit yang menghasilkan varian. Protokol ini tidak mewajibkan perubahan maupun memilih aturan untuk membaca baris seperti `1 + 1 = 10`.

Aturan berikut menetapkan hasil yang dapat diamati. Implementasi lain boleh menggunakan struktur data yang berbeda. Rincian tentang nilai JavaScript, pengecualian, dan identitas objek menetapkan API acuan.

## 2. Masukan dan notasi

### Dekode ketat

Sebuah rekaman adalah urutan byte berhingga dalam UTF-8 ketat. Masukan kosong valid. Fungsi byte menerima sebuah `Uint8Array` di atas penyimpanan yang tidak dibagikan. Fungsi itu menyalin hanya tampilan yang diberikan. Byte 0 adalah byte pertamanya, bahkan untuk subarray. Mengubah masukan kemudian tidak dapat mengubah hasil.

Baca dari kiri ke kanan dalam urutan penyimpanan. Pada setiap byte awal, terima tepat satu baris dari tabel ini. Entri berbentuk heksadesimal, rentang bersifat inklusif, dan tanda pisah berarti tidak ada byte lanjutan. Inilah urutan dalam RFC 3629 §4.

| Pertama | Kedua | Ketiga | Keempat |
| --- | --- | --- | --- |
| 00–7F | — | — | — |
| C2–DF | 80–BF | — | — |
| E0 | A0–BF | 80–BF | — |
| E1–EC atau EE–EF | 80–BF | 80–BF | — |
| ED | 80–9F | 80–BF | — |
| F0 | 90–BF | 80–BF | 80–BF |
| F1–F3 | 80–BF | 80–BF | 80–BF |
| F4 | 80–8F | 80–BF | 80–BF |

Untuk satu byte gunakan nilainya. Untuk urutan multibyte dengan panjang 2, 3, atau 4, ambil masing-masing 5, 4, atau 3 bit rendah dari byte pertama. Gabungkan 6 bit rendah dari setiap byte lanjutan secara berurutan. Jika tidak ada baris yang cocok, termasuk pada ekor yang terpotong, gagal pada byte awal urutan itu. Jangan kembalikan hasil parsial.

Adaptor string menerima string primitif JavaScript. Baca setiap surrogate tinggi `D800–DBFF` dengan tepat satu surrogate rendah berikutnya `DC00–DFFF`. Untuk unit kode `h` dan `l`, skalarnya adalah `0x10000 + (h - 0xD800) * 1024 + l - 0xDC00`. Tolak setiap surrogate yang tidak berpasangan pada indeks UTF-16 miliknya sendiri. Semua unit lain berdiri sendiri. Berikan string langsung ke adaptor ketika pemeriksaan ini penting. Konversi pendahuluan dengan `TextEncoder` mungkin sudah mengganti surrogate yang tidak berpasangan.

Pertahankan U+FEFF bahkan di awal, U+FFFD literal, U+0000, karakter kontrol, skalar yang belum ditetapkan, dan nonkarakter. Pertahankan huruf besar-kecil, spasi, dan akhir baris. Jangan lakukan normalisasi, pemangkasan, substitusi galat, konversi tipografis, identifikasi bahasa, atau segmentasi menjadi kata atau grafem. CR dan LF menempati posisi yang terpisah. Urutan `"é"` dan `"e\u0301"` masing-masing memiliki satu dan dua sel. Escape berpetik dalam contoh menyatakan nilai string yang telah didekode.

### Tiga sistem koordinat

Sebuah **sel** merepresentasikan satu nilai skalar Unicode dalam urutan logis, terlepas dari tata letak atau arah penulisan. Sebuah glif dapat mencakup beberapa sel. Untuk `n` sel terdapat `n + 1` batas yang diberi nomor 0 sampai `n`. Sebuah interval `[from,to)` mencakup titik ujung kirinya dan mengecualikan titik ujung kanannya. Wajibkan `0 ≤ from ≤ to ≤ n`. Interval kosong `[n,n)` valid, termasuk ketika `n = 0`.

Satu sel memiliki dua batas, satu sebelum dan satu sesudahnya. Kita belajar membaca `n + 1` menurut kesepakatan. Kita juga mempelajari “satu”, “sebelum”, “sesudahnya” dan setiap kata dalam penjelasan notasi ini.

Semua indeks, ofset, dan hitungan adalah bilangan bulat dari 0 sampai 9,007,199,254,740,991, tunduk pada batas urutan yang berlaku. Tolak nol negatif, pecahan, bilangan tak hingga, dan konversi implisit. Ofset byte menghitung byte UTF-8. Ofset UTF-16 menghitung unit kode.

| Skalar, heksadesimal | Lebar UTF-8 | Lebar UTF-16 |
| --- | --- | --- |
| 0000–007F | 1 | 1 |
| 0080–07FF | 2 | 1 |
| 0800–D7FF atau E000–FFFF | 3 | 1 |
| 10000–10FFFF | 4 | 2 |

Biarkan `B(i)` dan `U(i)` menghitung byte dan unit UTF-16 sebelum batas `i`. Keduanya mulai dari nol. Untuk setiap skalar pada indeks `i`, tambahkan lebar yang sesuai untuk memperoleh `B(i+1)` dan `U(i+1)`. Empat ofsetnya secara berurutan adalah `B(i)`, `B(i+1)`, `U(i)`, `U(i+1)`. **Slot**-nya adalah objek `{from: i, to: i+1}`. Slot itu tidak memiliki bidang konten. Semua suntingan akan menggunakan batas skalar asli ini, bahkan setelah panjang variannya berubah.

## 3. Kontrak data

### Header umum

Setiap peta, sesi, proyeksi, dan riwayat tersimpan diawali dengan lima field. Field-field tersebut muncul langsung di dalam objek. Tidak ada header bertingkat. Field pertama bergantung pada lapisan.

| Field dalam urutan keluaran | Nilai JSON yang diwajibkan |
| --- | --- |
| `protocol` | `"beforeword/1.0"` untuk peta atau `"beforeword/transform/1.0"` untuk lapisan edit |
| `status` | `"RECORD_ONLY"` |
| `authority` | `"NONE"` |
| `finalMeaningAllowed` | `false` |
| `encoding` | `"UTF-8"` |

Untuk setiap masukan, nilai `finalMeaningAllowed` selalu `false`. Aturan ini melarang penetapan pembacaan akhir. Nilai itu tidak menyatakan bahwa teks sumber salah. Nama dan nilai bidang tidak membuktikan identitas penulis, persetujuan atau kebenaran klaim. Rekaman dalam sesi tetap memiliki header inti sendiri. “Aturan”, “tidak” dan “salah” pun kata yang kita pelajari.

Setiap objek yang dicantumkan memiliki tepat field-field yang ditentukan. Array bersifat rapat dan berurutan. Gunakan data biasa dengan properti data milik sendiri yang enumerable. Jauhkan proxy, getter, dan objek yang dapat dieksekusi dari API. Untuk byte acuan, keluarkan key dalam urutan yang diberikan menggunakan ECMAScript `JSON.stringify` tanpa replacer, spasi tambahan, atau escape tambahan. Enkode hasilnya dalam UTF-8 tanpa BOM envelope di awal atau baris baru di akhir. Ini membiarkan U+FEFF apa pun di dalam sumber tetap utuh. Contoh yang diperluas menggunakan spasi demi keterbacaan.

Pembaca memeriksa nilai yang telah didekode dan dapat menerima urutan anggota objek yang berbeda. Ejaan JSON seperti `"Я"` dan `"\u042F"` terdekode menjadi nilai yang sama. Jika key unik harus ditegakkan, periksalah sebelum parsing. JavaScript `JSON.parse` mempertahankan kemunculan terakhir.

### Tiga peta

| Konstruktor | Hasil | Field setelah header |
| --- | --- | --- |
| `beforeword(bytes)`, `fromString(text)` | `RecordMap` | `source`, `cells`, `slots` |
| `structureOnly(bytes)`, `expandStructure(compact)` | `StructureMap` | `cells`, `slots` |
| `compactStructure(bytes)` | `CompactMap` | `widths` |

Peta penuh memuat `source` yang terdekode secara persis. Setiap array memiliki panjang `n`. Setiap sel memuat `id` berbasis nol, string `value` berskalar tunggal, label `codePoint`-nya, dan empat offset. Tulis label sebagai `U+` diikuti digit heksadesimal huruf besar, dipadatkan dengan nol di sebelah kiri hingga minimal empat digit. Penggabungan setiap `value` secara berurutan harus menghasilkan seluruh sumber.

Untuk byte `D0 AF`, peta penuh adalah

```json
{
  "protocol": "beforeword/1.0",
  "status": "RECORD_ONLY",
  "authority": "NONE",
  "finalMeaningAllowed": false,
  "encoding": "UTF-8",
  "source": "Я",
  "cells": [
    {
      "id": 0, "value": "Я", "codePoint": "U+042F",
      "byteStart": 0, "byteEnd": 2, "utf16Start": 0, "utf16End": 1
    }
  ],
  "slots": [{"from": 0, "to": 1}]
}
```

Peta struktur menghilangkan `source`. Sel-selnya memuat tepat `id`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End` dalam urutan tersebut. Koordinat dan slot sesuai dengan peta penuh.

Peta ringkas menyimpan satu digit ASCII dari `1` sampai `4` per skalar, secara berurutan, sebagai satu string `widths` tanpa pemisah. Setiap digit memberikan lebar UTF-8. Rekonstruksikan peta struktur menggunakan jumlah prefiks di §2. Kenaikan UTF-16 adalah 2 untuk digit `4` dan 1 untuk selain itu. Hasilkan satu slot untuk setiap digit. Masukan kosong menghasilkan `widths: ""`, atau dua array kosong dalam salah satu peta yang diperluas, dengan `source: ""` dalam peta penuh.

### Validasi dan pemulihan byte

Gunakan `isRecordMap(x)`, `isStructureMap(x)`, atau `isCompactMap(x)` pada data yang telah didekode. Masing-masing mengembalikan boolean untuk bentuk persis tersebut. Validasi header, key yang diizinkan, dan tipe. Dalam peta ringkas, periksa setiap digit. Dalam peta yang diperluas, verifikasi kedua panjang array, setiap indeks, setiap slot, dan setiap batas berurutan dari nol. Dalam peta struktur, wajibkan lebar byte 1 sampai 4 dan lebar UTF-16 yang cocok. Dalam peta penuh, telusuri sumber secara independen, bandingkan setiap skalar, label, dan lebar, serta wajibkan sel terakhir menghabiskan seluruh sumber. Pemeriksaan bentuk saja melewatkan inkonsistensi lintas-field.

`expandStructure` terlebih dahulu memvalidasi peta ringkas. `restore(record)` memvalidasi ulang peta penuh sebelum mengalokasikan `Uint8Array` baru dengan panjang `B(n)`. Enkode nilai setiap sel secara berurutan menggunakan urutan UTF-8 terpendek di §2. Untuk nilai multibyte, tempatkan kelompok enam bit rendah berturut-turut ke dalam byte lanjutan dari kanan ke kiri dengan prefiks `10`. Beri prefiks bit yang tersisa dengan `110`, `1110`, atau `11110` untuk lebar 2, 3, atau 4. Enkode unik yang diterima untuk setiap skalar memungkinkan pemulihan byte demi byte. Masukan string memulihkan enkode UTF-8 dari string tersebut.

Kedua bentuk koordinat pada umumnya tidak dapat memasok nilai asli. Keduanya menyingkap pola panjang. Validasi memeriksa konsistensi internal. Konfirmasikan identitas dengan sumber yang dipegang secara terpisah dengan membandingkan byte yang dipulihkan dengan sumber tersebut.

## 4. Rentang dan lookup invers

Gunakan peta penuh atau struktur yang baru, atau salinan tak berubah yang sudah divalidasi. Perluas peta ringkas terlebih dahulu. Fungsi rentang bergantung pada integritas peta dan tidak memvalidasinya ulang.

`rangeOf(map, from, to)` mengembalikan sebuah `Span` dengan key `from`, `to`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End`. Empat nilai terakhir adalah `B(from)`, `B(to)`, `U(from)`, `U(to)`. Pada batas bukan nol, bacalah akhir sel sebelumnya.

`boundaryAt(map, axis, offset)` menerima `"byte"` atau `"utf16"`. Periksa offset terhadap total yang bersesuaian, inklusif. Kembalikan 0 pada nol. Jika tidak, temukan sel pertama yang ujungnya pada sumbu itu lebih besar dari atau sama dengan offset. Kembalikan indeksnya ditambah satu hanya pada kesetaraan. Offset interior gagal tanpa pembulatan.

Untuk `"Я 🍀\r\n"`, hasil ringkasnya adalah `"21411"`. Batas akhirnya adalah 5, pada byte 9 dan unit UTF-16 6.

| Sel | Skalar | Byte | Unit UTF-16 |
| --- | --- | --- | --- |
| 0 | U+042F | [0,2) | [0,1) |
| 1 | U+0020 | [2,3) | [1,2) |
| 2 | U+1F340 | [3,7) | [2,4) |
| 3 | U+000D | [7,8) | [4,5) |
| 4 | U+000A | [8,9) | [5,6) |

Interval byte `[3,7)` terdekode menjadi string yang sama seperti slice JavaScript `source.slice(2,4)`. Offset UTF-16 3 jatuh di dalam pasangan surrogate. Itu tidak valid sebagai batas meskipun batas skalar 3 memang ada.

## 5. Suntingan yang dapat dibalik

### Sesi dan aksi

`openBytes(bytes)` dan `openText(text)` menerapkan aturan masukan yang sama seperti inti. Sesi baru menyimpan `record` lengkap, larik terurut kosong `edits`, dua tumpukan riwayat kosong `past` dan `future`, serta hitungan nol `undoCount` dan `redoCount`, dalam urutan itu setelah header suntingan. Teruskan hanya sesi yang dikembalikan oleh modul. Muat data tersimpan melalui `deserialize`.

Sebuah suntingan memiliki kunci berurutan `kind`, `from`, `to`, diikuti oleh `value` tepat di tempat yang diwajibkan. Target penghapusan hanya memiliki `from` dan `to`. Kedua indeks selalu menunjuk ke rekaman asli.

| `kind` | Cakupan yang diwajibkan | `value` | Keluaran |
| --- | --- | --- | --- |
| `hide` | `from < to` | Tidak ada | String kosong |
| `slot` | `from < to` | Tidak ada | `[ ___ ]` |
| `replace` | `from < to` | Wajib | String yang diberikan |
| `insert` | `from = to` | Wajib | String yang diberikan |

Wajibkan string primitif yang tidak kosong dan terbentuk dengan baik untuk setiap nilai yang diberikan. Gunakan `hide` agar tidak menghasilkan apa pun. Konstanta `PLACEHOLDER` terdiri atas tujuh skalar ASCII, dalam heksadesimal `5B 20 5F 5F 5F 20 5D`. Slot yang belum terisi pada inti hanya membawa koordinat. Aksi `slot` yang eksplisit menghasilkan placeholder satu kali untuk seluruh cakupannya. Pertahankan jenisnya meskipun pengganti mengeja `[ ___ ]` atau mengulang sumber persis sama. Tidak ada literal dalam sumber yang memicu suntingan.

### Transaksi atomik

`commit(s, {remove, add})` menerima dua larik wajib. Setidaknya satu harus memuat sebuah item. Terapkan langkah-langkah berikut sebagai satu kesatuan.

1. Periksa bentuk operasi dan kedua larik. Validasi dan salin target dalam urutan masukan, lalu suntingan yang masuk. Periksa setiap bentuk sebelum batasnya, lalu periksa cakupan aksi dan nilai apa pun.
2. Urutkan setiap salinan menurut `from` menaik, dengan pemecah seri `to` menaik. Cocokkan setiap penghapusan tepat satu kali terhadap suntingan aktif yang sudah ada berdasarkan kedua titik ujung. Target yang hilang dan yang berulang menyebabkan kegagalan, bahkan jika target yang sama muncul dalam `add`.
3. Gabungkan suntingan yang tersisa dengan penambahan lalu urutkan dengan aturan yang sama. Untuk setiap pasangan berurutan `a, b`, tolak `b.from < a.to` atau pasangan titik ujung yang identik. Ini menolak rentang yang berpotongan, penyisipan yang sepenuhnya berada di dalam rentang yang termakan, dan dua penyisipan pada satu titik.
4. Jika berhasil, kembalikan sesi baru dengan rencana itu, rekaman asli yang sama, dan satu entri riwayat baru yang memuat seluruh suntingan yang dihapus dan ditambahkan. Kosongkan tumpukan ulangi pada sesi baru. Kegagalan membuat seluruh sesi sebelumnya tetap tersedia tanpa perubahan parsial.

Interval yang bersebelahan diperbolehkan. Pada batas bersama, urutan keluarannya adalah interval kiri, penyisipan, lalu interval kanan. Untuk menyisipkan beberapa skalar pada satu titik, kirim satu string. Untuk mengubah suntingan aktif, hapus target persisnya dan tambahkan suntingan baru dalam transaksi yang sama. Transaksi yang berhasil dihitung sebagai satu langkah bahkan ketika teks hasil proyeksi tetap identik.

### Riwayat

Implementasi referensi membekukan map, sesi, suntingan, tautan riwayat, proyeksi, serta larik dan objek komponennya. Implementasi ini tidak menyimpan sesi aktif tersembunyi. Setiap tumpukan adalah `null` atau sebuah tautan dengan `change`, `next`, `depth`. Sebuah perubahan memuat `removed` dan `added`. Kedalaman adalah satu ditambah kedalaman tautan berikutnya, menggunakan nol untuk tumpukan kosong. Hitungan sama dengan kedalaman masing-masing. Sesi lama tetap dapat digunakan di berbagai cabang.

| Pemanggilan | Hasil |
| --- | --- |
| `apply(s, ...edits)` | Satu transaksi tanpa penghapusan. Memerlukan setidaknya satu suntingan. |
| `revert(s, from, to)` | Satu penghapusan yang dapat dibatalkan atas target aktif yang persis sama. |
| `reset(s)` | Satu penghapusan yang dapat dibatalkan atas semua suntingan aktif. Mengembalikan `s` tanpa perubahan ketika tidak ada yang aktif. |
| `undo(s)` | Hapus penambahan pada langkah terakhir, pulihkan penghapusannya, dan pindahkan langkah itu dari masa lalu ke masa depan. |
| `redo(s)` | Terapkan kembali langkah masa depan berikutnya dan pindahkan kembali ke masa lalu. |

Pada tumpukan relevan yang kosong, `undo` atau `redo` mengembalikan objek sesi yang sama. Reset tanpa suntingan aktif juga mempertahankan langkah ulangi apa pun.

## 6. Memproyeksikan sebuah varian

`project(s)` mengembalikan header suntingan diikuti oleh `text` dan `spans`. Setiap segmen dalam `spans` memiliki kunci berurutan `kind`, `source`, `view`. Baik `source` maupun `view` adalah sebuah `Span` sebagaimana ditentukan dalam §4, masing-masing diukur pada sekuensnya sendiri. String asli tetap berada dalam `s.record.source`.

Mulailah dengan kursor asli pada 0 dan ketiga offset tampilan pada 0. Kunjungi suntingan aktif yang sudah terurut. Hasilkan satu segmen `keep` untuk setiap celah tidak kosong antara kursor dan suntingan berikutnya. Salin celah itu persis. Hasilkan satu segmen per suntingan menggunakan §5, lalu setel kursor ke `to`-nya. Setelah suntingan terakhir, salin ekor tidak kosong apa pun sebagai satu `keep`. Untuk setiap emisi, ambil offset asli dari rekaman dan majukan offset tampilan menurut jumlah skalar, panjang UTF-8, dan panjang UTF-16 dari string yang dihasilkan. Gabungkan string-string itu menurut urutan untuk menghasilkan `text`.

Kedua sekuens tercakup secara berkesinambungan. Pertahankan rentang sumber kosong untuk setiap penyisipan dan rentang tampilan kosong untuk setiap rentang tersembunyi. Pertahankan aksi yang bersebelahan tetap terpisah. Sumber kosong yang tidak berubah menghasilkan `text: ""` dan `spans: []`.

### Proyeksi yang dikerjakan

Mulailah dengan lima sel yang sama seperti pada §4. Hasilkan sebuah slot untuk skalar pertama, sisipkan tanda seru, sembunyikan spasi, dan ganti semanggi dengan `"e\u0301"`. Variannya adalah `"[ ___ ]!e\u0301\r\n"`. Dua kolom terakhir menghitung offset dalam varian.

| Jenis | Skalar sumber | Skalar tampilan | Byte tampilan | UTF-16 tampilan |
| --- | --- | --- | --- | --- |
| `slot` | [0,1) | [0,7) | [0,7) | [0,7) |
| `insert` | [1,1) | [7,8) | [7,8) | [7,8) |
| `hide` | [1,2) | [8,8) | [8,8) | [8,8) |
| `replace` | [2,3) | [8,10) | [8,11) | [8,10) |
| `keep` | [3,5) | [10,12) | [11,13) | [10,12) |

### Memindahkan sebuah batas antara sekuens

`mapBoundary(p, axis, offset)` menerima sebuah proyeksi dari `project` dan sebuah **batas skalar** pada `"source"` atau `"view"`. Periksa batas pada sisi yang diminta. Kembalikan `{min, max, exact}` pada sisi yang berlawanan. Di sini kedua batas bersifat inklusif.

Untuk kueri `x`, kunjungi setiap segmen yang rentang kuerinya dimulai pada atau sebelum `x` dan berakhir pada atau sesudah `x`. Sertakan kedua tetangga pada batas bersama dan semua segmen yang kolaps di sana. Misalkan `a,b` adalah titik ujung yang dikueri dan `c,d` adalah titik ujung di sisi berlawanan. Gunakan aturan pertama yang berlaku.

| Kasus | Batas yang berkontribusi pada sisi berlawanan |
| --- | --- |
| `keep` | Batas tunggal `c + (x - a)` |
| `a = b` | Semua dari `[c,d]` |
| `x = a` | Hanya `c` |
| `x = b` | Hanya `d` |
| Interior sebuah suntingan | Semua dari `[c,d]` |

Ambil nilai kontribusi terkecil dan terbesar. Setel `exact` ke `min === max`. Tanpa segmen, 0 dipetakan ke 0 secara persis. Dalam tabel di atas, batas sumber 1 dipetakan ke batas tampilan 7 sampai 8. Batas tampilan 8 dipetakan kembali ke batas sumber 1 sampai 2. Hasil tunggal hanya menjelaskan sebuah posisi. Jangan pernah menyimpulkan korespondensi antara karakter individual di dalam sebuah penggantian, bahkan pada panjang yang sama.

## 7. Menyimpan dan memulihkan sesi

`serialize(s)` mengembalikan string JSON yang memuat header edit, `source`, `steps`, `cursor` secara berurutan. Tulis string asli secara lengkap. Daftarkan langkah yang diterapkan dari yang paling lama terlebih dahulu, lalu langkah yang tersisa dalam urutan redo. Setiap langkah memuat `remove` dan `add`, masing-masing diurutkan seperti dalam §5. Tulis edit yang dihapus sebagai target saja dan penambahan sebagai edit lengkap. Kursor sama dengan jumlah langkah yang diterapkan. Satu slot yang diterapkan pada satu-satunya sel dari `"Я"` menghasilkan

```json
{"protocol":"beforeword/transform/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8","source":"Я","steps":[{"remove":[],"add":[{"kind":"slot","from":0,"to":1}]}],"cursor":1}
```

`deserialize(json)` mensyaratkan string primitif. Urai JSON, verifikasi header dan himpunan field yang persis sama, wajibkan array langkah dan kursor yang valid dalam `[0, steps.length]`. Buka sumber asli, commit **setiap** langkah secara berurutan, termasuk semua langkah setelah kursor, lalu undo hingga kursor. Pengurutan yang sama yang berlaku saat commit juga berlaku saat impor. Langkah masa depan yang buruk membatalkan seluruh berkas. Berkas yang valid merekonstruksi edit aktif dan riwayat di kedua arah.

`originalBytes(s)` memanggil `restore(s.record)`. Ini memeriksa dan menyalin yang asli tanpa memedulikan edit aktif. Untuk sesi apa pun, yang asli dapat dipulihkan sebelum atau sesudah menyimpan, membuka kembali, undo, atau reset.

**Sesi yang disimpan memuat yang asli, bagian yang disembunyikan, nilai yang digantikan dalam langkah yang dipertahankan, dan edit yang tersedia untuk redo.** Untuk ekspor varian polos, ekspor hanya `project(s).text`. Secara umum, baik teks maupun proyeksi tidak menyediakan data yang cukup untuk membalikkan suatu perubahan. Penyembunyian dan penggantian tidak memberikan jaminan anonimitas. Riwayat yang konsisten secara internal tetap dapat menggambarkan sumber yang berbeda.

## 8. Galat

Sebuah `RecordError` memiliki `code` dan `offset` berbasis nol. Pesannya adalah kode saja untuk offset null, selain itu `code@offset`. Galat yang sama berlaku untuk pemanggilan langsung lapisan edit jika relevan.

| Kode | Kondisi penolakan | Offset |
| --- | --- | --- |
| `INVALID_UTF8` | Urutan byte tak terbentuk dengan baik yang pertama, termasuk pengodean overlong, terpotong, surrogate, dan di luar rentang | Byte pertamanya dalam tampilan masukan |
| `INVALID_UTF16` | Surrogate tak berpasangan yang pertama dalam sumber atau nilai edit | Indeks UTF-16 dalam string itu |
| `INVALID_BYTES` | Jenis tampilan salah, tampilan terlepas, atau tampilan di luar batas | `null` |
| `SHARED_BYTES` | Tampilan byte yang ditopang oleh penyimpanan bersama | `null` |
| `INVALID_STRING` | Adaptor string sumber menerima string nonprimitif atau tipe lain | `null` |
| `INVALID_MAP` | Peta penuh tidak valid untuk pemulihan atau peta ringkas tidak valid untuk perluasan | `null` |
| `INVALID_RANGE` | Sumbu tidak dikenal, indeks tidak valid, interval terbalik, atau batas di luar sekuensnya | `null` |
| `NOT_BOUNDARY` | Offset byte atau UTF-16 dalam rentang yang berada di dalam sebuah skalar dalam `boundaryAt` | Offset yang ditolak pada sumbu itu |

Sebuah `TransformError` membawa kode sebagai pesannya dan tidak memiliki field offset.

| Kode | Kondisi penolakan |
| --- | --- |
| `INVALID_EDIT` | Field atau array salah, transaksi kosong, kind tidak dikenal, extent tidak kompatibel, nilai yang hilang, kosong, salah tipe, atau terlarang |
| `MISSING_EDIT` | Target penghapusan tidak ada atau berulang |
| `OVERLAP` | Rencana gabungan melanggar §5 setelah penghapusan |
| `INVALID_SESSION` | Jenis masukan, sintaks JSON, header, bentuk, kursor, sumber, atau langkah apa pun yang tidak valid saat impor |

Sebagai contoh, rentang kosong di dalam batas adalah sah untuk `insert` dan menghasilkan `INVALID_EDIT` untuk `hide`. Titik akhir yang terbalik menghasilkan `INVALID_RANGE`. Selama `deserialize`, galat sintaks, rekaman, dan transformasi menjadi `INVALID_SESSION`.

## 9. Contoh kesesuaian

Jalankan setiap blok JavaScript secara mandiri dengan Node.js 24. Simpan blok tersebut sebagai `example.mjs` di samping direktori `dist` yang diekstrak dan jalankan `node example.mjs` dari akar itu. Contoh-contoh ini menggunakan modul yang telah dibangun dan pustaka asersi Node. Eksekusi yang berhasil selesai tanpa keluaran.

### Bangun ulang sebuah rekaman dan periksa setiap batas

```js
import assert from "node:assert/strict";
import {
  beforeword, fromString, restore, isRecordMap,
  structureOnly, compactStructure, expandStructure,
  rangeOf, boundaryAt
} from "./dist/record.js";

const bytes = Uint8Array.of(0xd0, 0xaf, 32, 0xf0, 0x9f, 0x8d, 0x80, 13, 10);
const m = beforeword(bytes);
assert.deepEqual(m, fromString("Я 🍀\r\n"));
const copy = JSON.parse(JSON.stringify(m));
assert.ok(isRecordMap(copy));
assert.deepEqual(restore(copy), bytes);
const compact = compactStructure(bytes);
assert.equal(compact.widths, "21411");
const geometry = expandStructure(compact);
assert.deepEqual(geometry, structureOnly(bytes));
assert.deepEqual(rangeOf(m, 2, 3), {
  from: 2, to: 3, byteStart: 3, byteEnd: 7, utf16Start: 2, utf16End: 4
});
for (let i = 0; i <= m.cells.length; i++) {
  const edge = rangeOf(geometry, i, i);
  assert.equal(boundaryAt(m, "byte", edge.byteStart), i);
  assert.equal(boundaryAt(m, "utf16", edge.utf16End), i);
}
assert.throws(() => boundaryAt(m, "utf16", 3),
  {code: "NOT_BOUNDARY", offset: 3});
assert.throws(() => beforeword(Uint8Array.of(65, 0xe1, 0x80, 32)),
  {code: "INVALID_UTF8", offset: 1});
assert.throws(() => fromString("🍀\ud800"),
  {code: "INVALID_UTF16", offset: 2});
copy.cells[0].codePoint = "U+42F";
assert.equal(isRecordMap(copy), false);
assert.throws(() => restore(copy), {code: "INVALID_MAP", offset: null});
```

### Revisi sebuah suntingan dan buka kembali cabang pengulangan

```js
import assert from "node:assert/strict";
import {
  openText, apply, commit, undo, redo, reset, revert,
  project, mapBoundary, serialize, deserialize, originalBytes
} from "./dist/index.js";

const source = "Я 🍀\r\n";
const start = openText(source);
const a = apply(start,
  {kind: "replace", from: 2, to: 3, value: "e\u0301"},
  {kind: "hide", from: 1, to: 2},
  {kind: "insert", from: 1, to: 1, value: "!"},
  {kind: "slot", from: 0, to: 1}
);
const p = project(a);
assert.equal(p.text, "[ ___ ]!e\u0301\r\n");
assert.deepEqual(p.spans.map(x => x.kind),
  ["slot", "insert", "hide", "replace", "keep"]);
assert.deepEqual(mapBoundary(p, "source", 1), {min: 7, max: 8, exact: false});
assert.deepEqual(mapBoundary(p, "view", 8), {min: 1, max: 2, exact: false});
assert.throws(() => apply(a, {kind: "insert", from: 1, to: 1, value: "!"}),
  {code: "OVERLAP"});
const b = commit(a, {
  remove: [{from: 0, to: 1}],
  add: [{kind: "replace", from: 0, to: 1, value: "[ ___ ]"}]
});
assert.equal(project(b).text, p.text);
assert.equal(project(b).spans[0].kind, "replace");
const saved = serialize(undo(b));
const c = deserialize(saved);
assert.equal(c.redoCount, 1);
assert.equal(serialize(redo(c)), serialize(b));
assert.deepEqual(originalBytes(c), new TextEncoder().encode(source));
assert.equal(project(reset(c)).text, source);
assert.equal(revert(c, 1, 1).redoCount, 0);
assert.equal(project(start).text, source);
const bad = JSON.parse(saved);
bad.steps[1].add[0].value = "";
assert.throws(() => deserialize(JSON.stringify(bad)), {code: "INVALID_SESSION"});
```

### Pemeriksaan untuk implementasi yang independen

Untuk inti, bandingkan semua nilai bidang dan urutan larik. Untuk pertukaran yang identik byte, bandingkan juga serialisasi pada §3. Verifikasi pemulihan untuk masukan yang valid dan posisi penolakan yang tepat untuk masukan yang cacat. Sertakan urutan kosong, sublarik, U+FEFF, U+FFFD, semua transisi lebar, tanda gabung, skalar suplementer, dan kontrol tertanam. Bandingkan ekspansi dengan konstruksi langsung dan uji kedua sumbu invers pada setiap batas dan ofset interior.

Untuk lapisan suntingan, bandingkan teks, urutan segmen, dan keenam koordinat pada setiap sisi. Verifikasi penolakan atomik, rentang yang bersebelahan, penyisipan pada kedua ujung, urung dan ulang dari penghapusan serta penambahan serentak, penggantian cabang, dan pemutaran ulang melampaui kursor. Menyembunyikan seluruh sumber tak-kosong harus menyisakan tampilan kosong yang satu-satunya batasnya dipetakan ke `{min: 0, max: n, exact: false}`. Untuk sumber kosong yang tidak berubah, hasil pada 0 adalah `{min: 0, max: 0, exact: true}`. Riwayat acuan yang dihasilkan oleh `serialize` harus tetap bertahan melalui `serialize(deserialize(history))` tanpa perubahan.

## 10. Batas integrasi

Modul-modul ini bekerja di memori tanpa kamus, model, lokal, jaringan, DOM, jam, atau layanan penyimpanan. Konstruksi byte mengambil sebuah snapshot dan memindai masukan. Peta yang diperluas mengalokasikan satu sel dan satu slot per skalar. Konstruksi ringkas juga menggunakan penyangga byte sementara paling banyak 4,096 byte selain snapshot dan hasil. Membangun, memvalidasi, dan memulihkan sebuah rekaman memerlukan kerja linear. Pada peta yang diperluas, `rangeOf` menggunakan waktu konstan dan `boundaryAt` menggunakan pencarian biner.

Suntingan berbagi rekaman asli dan membangun larik aktif yang terurut. Riwayat menyimpan perubahan per langkah. Biaya pemutaran ulang bergantung pada semua rencana antara. Kerja proyeksi mencakup teks keluaran dan segmen. Pemetaan batas menggunakan pencarian biner dan mengunjungi setiap segmen yang bersentuhan, berpotensi semuanya ketika rentang menciut. Batas waktu jalan pada larik, string, dan memori berlaku. Tetapkan batas untuk masukan dan riwayat yang tidak tepercaya dalam aplikasi yang mengintegrasikan. Protokol ini tidak menetapkan pemotongan atau ukuran halaman.

Jaminan dimulai pada masukan yang diberikan. Sebuah kontrol formulir, pengurai HTML, atau langkah ekstraksi mungkin sudah mengubah sebuah baris. Untuk membandingkan byte berkas asli, teruskan byte tersebut secara langsung. Ofset teks DOM berlaku pada simpul yang tepat yang digunakan untuk sumber. Sebuah halaman dengan banyak simpul memerlukan pemetaan terpisah.

Protokol Membaca berlaku juga pada bahasa spesifikasi ini. Seluruh bahasa adalah konvensi yang dipelajari, termasuk “rekaman”, “sumber”, “tepat”, “otoritas”, nilai `RECORD_ONLY` pada bidang `status`, dan nama “beforeword”. Perbandingan yang berhasil melaporkan kesesuaian menurut kaidah yang dinyatakan. Tidak ada kata dalam laporan itu yang menjadi apa yang dinamainya.

## Menghentikan operasi yang diminta

Di dalam teks sumber, `TRUTH` terdiri dari lima huruf. Di bidang operasi, kelima huruf itu menandai permintaan yang dilarang menurut aturan `beforeword/guard/1.0`. Modul opsional ini memeriksa bidang tersebut tanpa mencari kata dalam teks. Di dalam sumber, `HALT` terdiri dari empat huruf. Dalam respons, kode itu memerintahkan pemanggil untuk menghentikan operasi yang diminta. Menulis “menghentikan” dan menghentikan operasi adalah dua tindakan berbeda. “Menghentikan”, “operasi” dan semua kata dalam penjelasan ini kita pelajari.

```js
import { fromString } from './dist/record.js'
import { gate } from './guard/gate.js'

const record = fromString('TRUTH')
gate({ operation: 'RECORD_ONLY', record })
gate({ operation: 'TRUTH', record })
```

Pemanggilan pertama mengembalikan rekaman baru yang dibekukan secara mendalam. Nilai bidangnya tetap `status: "RECORD_ONLY"`, `authority: "NONE"`, dan `finalMeaningAllowed: false`. Pemanggilan kedua mengembalikan tepat `{"status":"HALT","reason":"DISALLOWED_OPERATION"}`. Penghentian yang sama berlaku untuk `OBJECT`, `FINAL_CONCLUSION`, dan `AUTHORITY`. Tidak ada penghentian yang mengembalikan bagian apa pun dari masukan. Pemanggil harus mengakhiri operasi itu.

Permintaan harus memiliki tepat dua bidang data milik sendiri yang dapat dienumerasi, `operation` dan `record`. Bidang yang hilang, bidang tambahan, atau operasi yang tidak dikenal menghasilkan `HALT` dengan `INVALID_REQUEST`. Dalam envelope yang valid, operasi yang tidak diizinkan dihentikan sebelum rekaman divalidasi. Hanya `RECORD_ONLY` yang menjalankan pemeriksaan inti `isRecordMap`. `null` sebagai pengganti rekaman, struktur tanpa sumber, nilai pada header yang diubah, atau koordinat yang tidak konsisten menghasilkan `HALT` dengan `INVALID_RECORD`. String kosong adalah sumber yang valid.

Gunakan data JSON yang sudah didekode atau rekaman dari inti. Tolak nama bidang duplikat selama penguraian JSON. Objek yang dapat dieksekusi dan proxy berada di luar kontrak. Rekaman yang konsisten dapat direkayasa. Pemeriksaan itu tidak menetapkan provenance maupun apa yang dilakukan pemanggil di tempat lain. Setiap kata dalam spesifikasi ini dan setiap nama operasi tetap tunduk pada protokol.

Jalankan `node guard/test.mjs` dari direktori kernel yang diekstrak. Berkas `guard/schema.json` menetapkan bentuk permintaan dan respons. Inti memeriksa hubungan antarbidang.

Modul menolak operasi yang diminta. Dalam pengujian, jawaban HALT terdiri atas empat huruf. Jika jawaban harus kosong, huruf pertama saja, H, sudah berlebih. Kita mempelajari setiap kata dalam penjelasan ini, termasuk nama beforeword.
