# Fondasi latar: tempat terbaca sebelum detail

Tujuannya bukan membuat gambar ramai. Dalam satu wide, penonton harus paham **tempatnya apa, benda mana yang penting, dan ke mana tokoh bisa bergerak**. Buat lokasi baru untuk cerita baru; tidak ada preset yang menebak tempat dari kata di dialog dan tidak ada kewajiban memakai gunung/rumah contoh.

## Langkah agen

1. **Peta dulu.** Tulis hubungan tempat dan aksi dalam satu kalimat: *“Jalur punggung naik ke patok, lalu berhenti di bibir jurang”* atau *“Jalan kebun berbelok ke bawah tangga; dari dalam masih terlihat pintu yang sama.”* Pakai `[x,z]` meter. Buat jalur/undakan/permukaan dan bukaan sebelum pepohonan atau properti.
2. **Pilih satu landmark dan hingga tiga petunjuk konteks.** Siluet punggungan, bentuk atap bilik, belokan jalan pematang atau pohon tua lebih murah dibaca daripada sepuluh benda. Contoh: patok + tali untuk lereng; tangga yang menuju pintu + satu pelita untuk rumah. Pilih detail karena cerita/tempat membutuhkannya, bukan kuota. Jangan letakkan petunjuk di tengah jalur, mengambang, atau tak terlihat pada shot yang mengandalkannya. Penggunaan lebih dari tiga objek di dunia tetap boleh; tiga adalah batas **referensi perhatian**, bukan batas jumlah objek fisik.
3. **Bentuk dan jarak sebelum tekstur.** Gunakan unsur dekat yang bisa menutup sebagian frame, satu bentuk tengah yang menopang aksi, dan bentuk jauh yang lebih sederhana serta rendah kontras. Jangan menyamakan warna, ukuran, dan ketajaman ketiganya. Punggungan dan singkapan batu berbagi proyeksi dunia; jangan menggambar ulang lokasinya untuk tiap shot. Pelita atau sorotan hanya menekankan aksi; jangan menambah kabut, glow, noise, atau pencahayaan seragam agar latar terlihat sibuk.
4. **Bukti dua sudut.** Buat satu wide yang menjelaskan orientasi dan satu sudut lebih dekat atau sebaliknya. Gunakan world ID yang sama, dan cek jarak serta arah masuk/keluar. Tandai petunjuk yang harus muncul pada beat dengan `focus`/screenplay evidence seperti biasa; `cues` bukan pengganti bukti. Untuk rumah, periksa luar → tangga → ambang → dalam; untuk lereng, periksa tapak kaki dan ujung jalur vs tempat jatuhnya permukaan.

## Data yang dipakai runtime

Tambahkan ke salah satu objek dunia di `worlds.json`, bukan di shot:

```json
{
  "id": "jalur_tua",
  "setting": {
    "context": "mountain",
    "landmark": "punggungan",
    "cues": ["batu_patok"],
    "route": ["jalur_naik"],
    "ridges": [{
      "id": "punggungan",
      "crest": [[-36, 1.5, 48], [-14, 7, 51], [-2, 12, 58],
                [10, 8, 65], [36, 1.3, 75]]
    }],
    "shelf": {
      "outline": [[-7,-3],[6,-3],[6,9],[2.4,16],[-7,16]],
      "drop": 8,
      "skirt": 3.5
    }
  },
  "paths": [{
    "id": "jalur_naik", "points": [[-0.2,0],[0.0,4],[0.6,9],[0.4,12]],
    "width": 1.35, "rise": 0.06
  }],
  "objects": [{
    "id": "batu_patok", "kind": "outcrop", "at": [2.15,9.0],
    "dimensions": [1.5,1,0.64], "yaw": 22, "seed": 17
  }]
}
```

- `context` adalah kontrak tentang jenis landmark, bukan filter warna atau pemilih aset. Pilihan `mountain`, `forest`, `home`, `village`, dan `custom`. Gunakan `custom` untuk pendekatan seperti jembatan atau sungai dengan geometri sendiri. `landmark` dan `cues` harus mengarah ke ID yang benar-benar ada dalam dunia yang sama; `route` harus ID `paths`. Untuk `home` dengan bilik/rumah panggung dan rute yang ditulis, dekatkan garis rute ke kaki tangga asli. Ruang dalam tidak harus menunjukkan atap/bangunan utuh.
- `ridges` opsional: 1–4 siluet jauh; setiap `crest` adalah daftar `[x, tinggi, z]` dengan x meningkat. Buat punggung berlekuk dan membentang, bukan tumpukan segitiga. Ujung punggungan turun ke permukaan dari kit. `color` adalah warna dasar opsional; engine menyatukan warna dan kontras dengan palet dan jarak pandang. Tempatkan punggungan di luar area main; ini geometri latar, bukan permukaan berjalan atau pegunungan mesh.
- `shelf` opsional bila tempat benar-benar punya pinggir geografis: permukaan atas datar, poligon cembung berurutan dalam `[x,z]`, dengan `drop` (tinggi ke dasar) dan `skirt` (pelebaran kaki lereng, meter). Lantai turun terlihat dari sudut yang tepat. Tanpa `shelf`, tanah tetap datar. Jangan memakai untuk air, bukit yang bisa diinjak bebas, atau lebih dari satu jurang per lokasi. Jalan, patch, objek dan kaki berangkat dari permukaan atas; jika perlu tangga/step nyata lanjutkan `paths.rise` atau pakai pijakan bangunan yang sudah ada. Untuk jatuh, lompat, atau panjat tebing, gunakan blocking/shot lain yang diverifikasi; fitur ini tidak membuat fisika.
- `outcrop` jenis objek opsional, boleh dipakai tanpa `setting`: volume batu sederhana, `dimensions:[lebar,dalam,tinggi]` dalam meter, `yaw`, `seed` yang stabil, dan `color` opsional. Render tidak menambah batu sendiri. Taruh di sisi jalan dan ukur seperti benda nyata. Batu bukan tumpuan panjat. Di luar volume bilik, ia menjadi bagian wajar dari latar; di dalam rumah pilih benda sesi/ruang yang relevan.
- Untuk bilik, pilih `"setting":{"context":"home","landmark":"rumah_bilik","cues":["pelita","dipan"],"route":["jalan_ke_tangga"]}` setelah semua ID itu dibuat dalam world yang sama, bukan nama preset. Objek `rumah_bilik` tetap bertipe `bilik_house`. Bukaan dan ukuran nyata memakai [kit Bilik](rumah-bilik.md); jangan menggantinya dengan poligon `ground`. Gunakan [dressing](dressing-konteks.md) bila ada alasan, bukan otomatis. Rumah dan petak lama yang tidak memilih peningkatan ini tidak berubah.

## Pemeriksaan nyata

```sh
python main.py plan --episode episode_baru
python main.py review --episode episode_baru
python main.py stills --episode episode_baru --native
python main.py render --episode episode_baru --proxy
# Setelah ditonton dan dilakukan revisi, pakai approve/render/validate --decode seperti biasa.
```

`plan` menolak referensi palsu, landmark yang tidak cocok dengan konteks yang dipilih, jalur rumah panggung yang tidak mencapai tangga, bidang tidak sah, jejak yang melewati tepi pijakan atau aktor yang melintas di dalam singkapan batu. `review` mencatat kontrak per lokasi dan memberi peringatan bila landmark/rute pada shot pembuka/lebar tidak masuk titik sampel. Untuk insert, reaksi, atau sudut dalam yang sengaja tak menunjukkan landmark luar, tidak ada kewajiban menampilkannya.

QC geometris tidak otomatis tahu mana objek yang benar-benar **terbaca**: posisi terproyeksi bukan bukti tidak tertutup, dan pemeriksaan aktor memakai garis jalur/radius sederhana, bukan tabrakan tulang per piksel. Ukur dan putar frame hasil decode. Tanyakan: *tanpa caption ini, tempat terbaca? kaki benar-benar berpijak? jalur mengarah ke tujuan yang diceritakan? apakah hanya ada satu pusat perhatian?* Renderer masih ilustrasi 2.5D, bukan pengganti mesin mesh, z-buffer, simulasi medan, atau editor kreatif.
