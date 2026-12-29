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
