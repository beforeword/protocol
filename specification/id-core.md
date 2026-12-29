# Kernel rekaman

Satu rekaman, satu sel untuk setiap nilai skalar Unicode. Kernel mempertahankan tulisan, menandai batas-batasnya, dan menyisakan satu slot pada setiap posisi. Kernel tidak menetapkan pembacaan apa pun pada tanda mana pun.

> Я

Huruf Kiril ini menempati dua bita UTF-8, satu nilai skalar Unicode dan satu unit kode UTF-16. Dalam “Kernel mempertahankan tulisan”, setiap kata kita pelajari, termasuk “mempertahankan”. Menulis “mempertahankan” tidak menjalankan operasi itu. Semua kata dalam penjelasan ini, termasuk “pelajari” dan “beforeword”, juga kita pelajari.

Salin TRUTH sebagai bagian dari sebuah baris dan kelima huruf itu tetap berada di dalam salinan. Berikan TRUTH sebagai operasi yang diminta dan penjaga mengembalikan HALT. Ejaannya tetap sama. Yang berubah adalah kolom masukannya.

## Jalankan secara lokal

[Unduh kernel dan pengujian](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Spesifikasi teknis](https://beforeword.xyz/protocol/id/core/specification/)

Ekstrak kit tersebut. Dari akar direktorinya, jalankan contoh dan suite kesesuaian dengan Node.js 18 atau yang lebih baru. Tidak satu pun perintah memerlukan pemasangan paket atau koneksi jaringan.

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

Gunakan Node.js 24 untuk menjalankan suite pengujian asli juga.

~~~sh
node check.mjs --full
~~~

## Satu tanda, tiga peta

Simpan contoh ini sebagai run.mjs di samping folder dist lalu jalankan node run.mjs.

~~~js
import { beforeword, structureOnly, compactStructure, restore }
  from './dist/record.js'

const input = new TextEncoder().encode('Я')
const record = beforeword(input)
console.log(record.cells[0])
console.log(structureOnly(input).cells[0])
console.log(compactStructure(input).widths)
console.log(restore(record))
~~~

Sel pertama memiliki bentuk berikut.

~~~json
{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}
~~~

Peta koordinat menghilangkan huruf dan titik kode. Peta ringkas mengembalikan string “2”. Bita yang dipulihkan adalah 208 dan 175. Lebar tidak dapat memberi tahu Anda huruf mana yang ditulis. Satu huruf yang ditampilkan dapat memakai beberapa sel.

## Operasi yang dapat dibalik

Modul terpisah dapat menyembunyikan rentang yang dipilih, menyisakan satu slot, membatalkan suntingan, atau memulihkan masukan setelah sesi disimpan. Modul itu menerapkan operasi yang diberikan. Kernel tidak pernah memilihkan kata bagi pembaca. Sesi yang disimpan mempertahankan yang asli, termasuk teks apa pun yang disembunyikan.

## Cakupan

Kernel tidak menggunakan kamus atau mengecualikan kata tertentu. Kernel mempertahankan huruf besar dan kecil tanpa normalisasi Unicode atau permintaan jaringan. Rekaman lengkap memuat teks asli. Jika keluarannya dimasukkan kembali sebagai teks, huruf dalam RECORD_ONLY, NONE dan finalMeaningAllowed diproses seperti huruf dalam “aturan”.

[Skema JSON](https://beforeword.xyz/protocol/files/schema.json) · [100 kasus uji](https://beforeword.xyz/protocol/files/vectors.json) · [Pengujian](https://beforeword.xyz/protocol/id/tests/)
