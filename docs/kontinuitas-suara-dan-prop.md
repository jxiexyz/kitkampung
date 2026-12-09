# Suara lewat cut, tangan tetap memegang

Pilih detail yang mengubah pengetahuan penonton. Gambar dapat bertahan pada tokoh **yang mendengar**, pindah ke sumber yang ia duga, lalu baru memberi bukti. Setelah cut, benda tetap berada di tangan yang sama sampai secara fisik diserahkan atau ditaruh. Ini adalah fitur produksi yang dapat dipakai pada cerita apa saja, bukan salinan cerita Mak Sumay.

## 1. Satu take audio eksternal

Simpan rekaman yang berhak dipakai di direktori `audio/` milik episode. `treatment.audio` tetap menggunakan jam episode: `file, role, start, trim, duration, gain, fade_in, fade_out`. Gunakan **satu** baris yang mengapit cut, bukan dua salinan rekaman. Nilai `start` untuk sound event baru memasukkan sampel pada 48 kHz. Mixer tidak merestart, menggandakan, melakukan TTS, atau menyintesis arah fisik suara pada cut. Lampiran asli tanpa take suara dapat diuji dengan bunyi non-voice yang benar-benar diberi label uji.

Dalam `treatment.continuity.sounds`, buat kontrak sumber/pendengar/penyingkapan. Contoh roda seret yang disangka kode rekan:

```json
{
  "id": "kode_rel",
  "audio_cue": 0,
  "across": "balik",
  "source": {"kind":"prop","id":"pipa_rel","world":"pos_air"},
  "hearing": [{
    "actor":"lila",
    "as_source":{"kind":"actor","id":"bima"},
    "reaction":{"shot":"tahan","t":1.47}
  }],
  "reveal":{"fact":"plat_bergetar","beat":"sumber_asli"},
  "intent":"Mulai pada reaksi penjaga; beri ruang sebelum sumber sebenarnya muncul."
}
```

- `audio_cue` menunjuk indeks mulai dari 0, `across` ID shot yang **dimulai** ketika take tetap aktif. Awal, akhir, dan porsi fade harus menyisakan audio program di kedua sisi cut. Untuk event gunakan `duration` eksplisit. Preflight memeriksa file audio lokal dan apakah rentang setelah trim benar-benar cukup. Klip boleh berupa dialog/VO rekaman eksternal atau bunyi yang memajukan cerita. Tidak ada engine suara, jaringan, atau upload.
- `source` boleh aktor, prop, atau world. Prop perlu world ID supaya dua properti senama tidak tertukar. Dugaan `as_source` bisa berbeda. Jika tokoh belum punya dugaan, hilangkan saja field tersebut. Frame reaksi harus memperlihatkan pendengar ketika audio sedang aktif dan sebelum penyingkapan; status pengetahuan tokoh tidak boleh bertentangan dengan klaim draf.
- `reveal.fact` berasal dari screenplay dan hanya dilepas pada beat yang disebut. Target evidence harus benar-benar menunjuk sumber itu. Kesesuaian ekspresi, arah bunyi, dan apakah penonton mengenali objek tetap tugas editor. Hindari menulis nama sumber yang belum diketahui sebagai label takarir; tahap ini mengecek label internal ID yang sama, bukan semua penjelasan implisit dalam bahasa alami.

### Dialog/VO yang mulai pada satu shot dan selesai pada shot berikutnya

Di `screenplay.cues[].timing`, tambahkan `"end_shot":"balik"`. `start` lokal ke `shot`, `end` lokal ke `end_shot`; hasilnya satu rentang absolut. Pilih `playback.kind:external_vo` dan indeks take lokal yang sama. Untuk satu line bertakarir, tulis cuplikan takarir **teks bersih yang sama** di setiap shot yang diapitnya dengan interval persis sesuai bagian cue. Untuk lintas shot saat ini pakai teks biasa, bukan sorot kata yang mengulang dari awal setiap cut. `review` menghitung waktu membaca seluruh rentang; SRT tetap bisa tersusun dari bagian kecil yang bersebelahan.

Gunakan `narrative.lines[].placement: "bridged"` untuk mulai tidak memperlihatkan pembicara tetapi kemudian memperlihatkannya pada cut berikut. Seluruhnya dari luar layar tetap `offscreen`; seluruhnya sudah terlihat `onscreen`; narator tetap `narrator`. Peralihan visual boleh hanya reaksi, tanpa mengubah sumber yang sebenarnya. Satu cue cross-cut tidak mengimpor sekali lagi baris viseme **lokal pada shot**; kalau butuh lip-sync terperinci pada kamera pembicara, blokir dan beri timing dengan workflow viseme yang sudah ada. Takarir dan arahan bukan analisis otomatis isi rekaman.

## 2. Satu properti dunia, satu track pegangan

Gunakan satu objek `kind:"authored"` di dalam `worlds.json`; geometri dasar serta sudut yaw dari objek tetap. Dalam `treatment.continuity.props`, tentukan titik pegangan lokal `grips`, lalu jadwalkan posisi akar properti `at:[x,y,z]` dalam meter di keyframe per-shot berikut (bukan piksel layar):

```json
{
  "world":"pos_air",
  "prop":"lampu_genggam",
  "grips":[{"id":"pegangan_kiri","at":[-0.093,0.222,0]}],
  "keys":[
    {"shot":"tahan","t":0,"at":[0,0.82,6.29],"rest":{"kind":"box","id":"meja_dok","part":"atas"}},
    {"shot":"tahan","t":1.9,"at":[0,0.82,6.29],"holder":{"actor":"lila","hand":"right","grip":"pegangan_kiri"}},
    {"shot":"balik","t":0.6,"at":[-0.09,0.94,6.26],"holder":{"actor":"lila","hand":"right","grip":"pegangan_kiri"}}
  ]
}
```

1. Mulai di frame pertama lokasi itu dan pakai key di frame nyata, dalam FPS episode. Untuk memindahkan status persis di cut, tulis `t=0` pada shot baru; jangan menaruh key pada waktu akhir di shot lama. Key holder tidak perlu diulang semata-mata karena kamera berganti.
2. `rest` berarti tidak boleh meluncur. Pakai `{"kind":"ground"}` di lantai yang benar, atau bagian box tetap dari benda lain. Kit menguji kaki benda/footprint dan tinggi permukaan. Untuk mengambil atau melepaskan, posisi kunci terakhir sebelum perubahan holder wajib sama dengan posisi saat perubahan. Setelah tangan menempel, pindahkan posisi ke key selanjutnya.
3. `holder` berarti satu aktor dan satu sisi tangan anatomis, **bukan** tangan kiri layar. Rig `illustrated` harus punya heading dunia dan badan benar-benar berada dalam jangkauan. Pergelangan pose dan grip geometri menggunakan koordinat yang sama; panjang lengan dijaga. Jendela pendek persiapan/mengendur memberi peralihan gerak tanpa memindahkan benda sebelum kontak.
4. Serah-terima: siapkan dua grip yang berbeda pada **objek yang sama**, tahan posisi selama pergantian, dan letakkan kedua peran tangan pada frame serah. Holder lama dan holder baru bisa menyentuh selama transisi, tetapi track hanya punya satu pemilik setiap saat. Memegang dua benda dengan tangan yang sama dan membawa benda dari cut dengan aktor hilang ditolak. Di shot insert, aktor yang memegang boleh di luar bingkai tetapi harus ada di daftar cast shot dan di lokasi world yang benar.
5. Gunakan kamera keyed atau targetkan aktor untuk benda yang ditrack; solver kamera `direction` dan zoom yang mengunci objek bergerak belum disatukan dengan sistem ini. Fokus/bukti storyboard biasa mengambil posisi benda **setelah gerak**. Putar wide, reverse, dan insert untuk memastikan tangan tidak tertutup dari sudut yang seharusnya menampilkan kontak. Ini bukan simulasi benturan, rotasi bebas, ragdoll, gripper jari individual, atau transfer antar-world. Sketsa properti berwarna dan shape tetap menjadi tanggung jawab pembuat.

## Uji dengan pintu masuk produksi

```sh
python main.py init --episode uji_kontak --cinematic
python -m examples.continuity_rehearsal --episode uji_kontak
python main.py narrative --episode uji_kontak --draft
# Baca, revisi dan isi review rasional; author contoh tidak memberi persetujuan.
python main.py plan --episode uji_kontak
python main.py narrative --episode uji_kontak
python main.py review --episode uji_kontak
# Selesaikan sign-off naskah, storyboard dan proxy, lalu approve/render/validate --decode.
```

Contoh **Dua Ketukan di Pos Air** memakai bunyi metal lokal untuk uji, bukan rekaman bicara atau kloning suara. Narator tidak dipakai. Periksa satu reverse pada detik 2,20 dengan sampel audio sebelum/sesudah, lihat sumber pada ~5,4, perpindahan grip pada 7,80, dan sampai lampu kembali menapak. Dalam fixture negatif, klip yang berakhir sebelum cut, dugaan bertentangan dengan pengetahuan tokoh, atau benda melayang dari permukaan memang ditolak sebelum render.

Tanpa field opt-in ini perilaku lama dipertahankan. Staging hantu dan aturan samar dulu sampai klimaks tidak berubah.
