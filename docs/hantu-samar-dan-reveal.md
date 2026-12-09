# Hantu samar dulu, bentuk jelas hanya pada klimaks

Untuk sebuah produksi cerita baru: `python main.py init --episode cerita_baru --cinematic`. Pilih bentuk hantu di `ghost`/cast seperti biasa. **Rancang rasa takut sebelum merancang wajah.** Awali dengan hal yang bisa disaksikan: suara yang punya arah, reaksi seseorang, atau jejak di tempat yang wajar. Kalau respons atau bunyi sudah cukup, jangan taruh hantu di gambar. Jangan mengulang bayangan seperti pola wajib; beberapa cerita boleh tidak membuka bentuk jelas sama sekali.

## Staging di shot, bukan di desain rig

`treatment.json → shots[].actors[].apparition` menjelaskan bagian yang sungguh dirender. Dipakai untuk semua rig `apparition`, bukan nama spesies tertentu. Atur posisi, arah, jalur/gerakan, dan kamera seperti biasa; ini lapisan tambahannya.

| Tahap | Contoh nilai `apparition` | Hasil |
|---|---|---|
| Tidak muncul | `{"stage":"hidden"}` atau aktor dikeluarkan dari daftar shot | Tidak ada tubuh, wajah, atau bayangan dari rig. Arah pandang/reaksi atau suara dapat membawa adegan. |
| Fragmen sekilas | `{"stage":"glimpse","start":0.67,"end":1.73,"fragment":"edge_left"}` | Potongan siluet dari rig yang benar, muncul lalu hilang halus **di dalam** jendela shot. Tidak membawa mata, wajah, tekstur, atau lipatan detail. |
| Bentuk utuh di cut | `{"stage":"reveal","start":0,"end":2.72,"entry":"cut"}` | Render biasa mulai pada shot klimaks yang sengaja dikomposisi. Wujud utuh bukan close-up mata; tahan secukupnya agar terbaca. |
| Bentuk utuh dalam shot | `{"stage":"reveal","start":0.32,"end":2.70,"entry":"emerge"}` | Kamera bisa tetap diam; setelah ruang kosong, badan terbentuk dengan fade lokal 0,18 detik. Ambil bukti pada frame pertama yang sudah terbentuk, 0,50 detik dalam contoh 30 fps. |

- `fragment` bisa `edge_left`, `edge_right`, `hem`, atau `distant`. Tiga pertama menahan bagian tubuh dan menghilangkan identitas melalui coverage alfa, bukan blur yang menutupi seluruh gambar. `distant` membiarkan kontur utuh tanpa detail tetapi hanya jika proyeksinya tetap ≤16% dari tinggi potret sepanjang jendela. Gunakan tubuh di belakang batang, tiang, tirai, atau ranting **sebagai bagian dunia yang benar-benar ada**, bila membantu. Depth renderer bekerja seperti biasa; editor tetap harus memastikan penutupan terlihat alami pada tiap sudut.
- Waktu start/end lokal; akhir tak termasuk dalam jendela. Glimpse adalah sekitar 0,24–1,25 dtk termasuk fade; anggaran seluruh film untuk semua glimpse maksimum 2,75 dtk, dengan jarak tanpa glimpse minimal 0,45 dtk di antara rentang. Pemeriksaan membulatkan konservatif ke frame dan menggabungkan cut yang berhimpit; potong-potong tidak membuat paparan panjang lolos. Gunakan bukan untuk muncul gelap terus-menerus, tetapi untuk satu dua petunjuk yang bisa salah ditafsirkan.
- `reveal` bukan preset kejutan atau auto-insert. Satu jendela clear per sosok yang benar-benar dipilih untuk terlihat utuh; tutup dengan reaksi/akibat. Jika ingin lebih dari satu sosok, setiap sosok punya peran dan beat jelas, bukan giliran otomatis seluruh cast.

## Tautkan ke screenplay dan gate

Di `narrative.json` tambah daftar `apparitions`:

```json
{
  "apparitions": [
    {
      "actor": "bayang_bambu",
      "climax": "di_batas",
      "reason": "Sebelum petunjuk simpul dipahami, penonton hanya melihat tepi kain; bentuk jelas saat keputusan menyeberang sudah punya biaya."
    }
  ]
}
```

Cuplikan di atas melengkapi data naratif, bukan file naratif utuh. Jika cerita tidak membuka bentuk jelas, hilangkan `climax`; jangan masukkan `reveal` di treatment. Hantu yang tidak benar-benar tampil tidak membutuhkan baris niat. Jika hantu tampil, arah naratif menyediakan alasan khusus, `climax` menunjuk beat **setelah** pembuka dan terhubung sebab-akibat dengan bukti yang lebih dulu tayang, dan `screenplay.scenes[…].beats[…].evidence` pada beat itu harus mengarah ke aktor dan frame tepat pada awal wujud utuh. Untuk yang terlihat melalui fade, pilih frame pertama setelah fade selesai. Bukti singkat sebelumnya lebih baik mengarah ke apa yang penonton perlu baca (reaksi, lawang kosong, tali, benda), bukan berpura-pura bisa melihat muka.

Untuk spoiler yang terdaftar di `narrative.guards`, tandai fragmen samar sebagai `beat.hints` dan beri alasannya dalam `guard.hints` jika fragmen memang bagian dari petunjuk sebelum fakta dilepas. Jangan menyebut petunjuk samar sebagai konfirmasi identitas. Informasi ke penonton dan informasi ke tokoh berbeda. Buka bentuk melalui sudut/tempat yang bermakna, bukan guncangan, strobe, jump scare, atau blur penuh.

```sh
python main.py plan --episode cerita_baru
python main.py narrative --episode cerita_baru
python main.py storyboard --episode cerita_baru
python main.py render --episode cerita_baru --proxy
# Setelah benar-benar menonton review, approve → render → validate --decode.
```

Narrative/report menampilkan jendela frame dan waktunya. **Proyek bergate:** aktor `apparition` yang muncul dalam daftar shot tanpa label gagal pada preflight; renderer yang dikonfigurasi cinematic tidak menampilkan bentuk tanpa label. Gambar produksi dan export tidak melompati gate. Episode lama tanpa gate/label dan perintah `design` tetap dapat memperlihatkan desain wajah secara jelas. Masukkan label hanya melalui alur gate, bukan untuk diam-diam mengubah episode yang sudah jadi.

Dua contoh: setelah `init --cinematic`, jalankan `python -m examples.ghost_staging_rehearsal --episode ID --form pocong` atau `--form rambut_panjang`. Contoh tidak membuat persetujuan palsu atau membuat VO. Tonton hasil pada ukuran layar yang dipakai penonton: dari frame pertama dengan sosok tersembunyi, tengah glimpse, setelah kembali kosong, hingga klimaks. QC memeriksa jadwal, perkiraan ukuran/proyeksi, dan target. Mesin tidak dapat menyimpulkan apakah penonton sudah mengenali jenis hantu atau apakah objek dunia menutupinya dengan artistik. Elemen yang digambar manual sebagai `prop` tidak otomatis dikenali sebagai hantu; gunakan rig atau review visual untuk kasus kreatif tersebut.
