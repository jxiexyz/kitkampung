# Pembuka: tempat dulu, lalu tokoh yang sudah bergerak

Untuk pembuka keseharian, **jangan buang gaya pembuka yang sudah enak**. Pertahankan reveal kampung, kebun, ruang, atau lokasi sesuai babaknya. Narator boleh memperkenalkan suasana/kehidupan setempat saat kamera masih melihat tempat; judul boleh tetap muncul di atas gambar. Tema yang berbeda bisa memakai gerak kamera lateral pelan atau bidikan tenang yang komposisinya sudah menjelaskan tempat. Tidak perlu memperpanjang pembuka demi memberi ruang logo, judul, atau narasi tambahan.

Saat konteks berganti dari tempat ke orang — misalnya **“Sore itu, Deni dan Laras baru pulang dari kota.”** — potong ke keduanya **sudah berjalan** di gambar berikutnya. Jangan menunggu narator selesai untuk menggerakkan kaki. Tas, arah jalan, posisi masuk, dan suara lingkungan boleh terus melintas pada jam yang sama. Kalimat tadi menambahkan asal perjalanan, yang tidak bisa diketahui dari gambar; tidak perlu VO terpisah yang hanya berkata mereka berjalan.

## Cara pakai

`python main.py init --episode cerita_baru --living` mengaktifkan pembuka ini untuk produksi baru; `--causal`, `--cinematic` dan project lama yang tidak memilih kontrak tetap kompatibel. Untuk memakai fitur di proyek lama, tambahkan blok `narrative.opening` (dan bila ingin mencegah bloknya hilang, tambahkan `project.json: "opening_gate": true`).

```json
{
  "mode": "place_first",
  "shot": "suasana",
  "reason": "Mulai dari pelita dan teras untuk mengenali kampung sebelum tokoh pulang.",
  "place_vo": ["kenalkan_kampung"],
  "entry": {
    "shot": "pematang",
    "cue": "intro_kota",
    "actors": ["deni", "laras"],
    "activity": "walking"
  }
}
```

- `shot` adalah establishing pertama yang sungguh menampilkan tempat; pilih `establish` atau `wide`, bukan label lebar pada orang yang menutup gambar. Tokoh jauh boleh tampak sebagai ukuran lingkungan, bukan subjek kamera. Gerak kamera tidak wajib; pilih arah stabil bila bergerak.
- `place_vo` opsional: ID cue narator khusus lokasi yang benar-benar tampil di shot pembuka. Posisinya tidak menggagalkan audit gerak hanya karena orangnya sengaja belum tampak. Ini bukan izin untuk menulis hilangnya tindakan atau mengumumkan petunjuk sebelum terjadi. [Penonton mengalami dulu](voice-first-experience.md) tetap berlaku.
- `entry.cue` adalah **cue perkenalan tokoh**, bukan semua narasi film dan bukan cue lokasi. Kaitkan ke potongan nyata yang menampilkan mereka. Gate memeriksa mulainya di bawah sekitar 0,65 detik dari cut; contoh menyamakan kedua awal persis. Untuk pengenalan visual tanpa VO, hapus `cue` tetapi pertahankan aktor dan aksinya. Pembuka tanpa tokoh boleh tanpa `entry`; jika ada handoff karakter, deklarasikan, jangan berharap mesin menebak isi kalimat.
- `activity:"walking"` mengecek pose jalan, perpindahan di awal shot **dan** saat cue serta proyeksi orang ke frame. `activity:"ongoing"` memakai bukti jalur performa [adegan hidup](adegan-hidup.md) yang sudah berubah di sekitar cut/cue (misalnya tangan sedang menata benda). Kamera bergeser atau tokoh yang tetap diam sampai kalimat habis tidak dianggap memenuhi.
- Untuk judul opsional langsung di gambar, `treatment.shots[].title_overlay:{text,start,end[,color,style]}` memakai tulisan ringkas satu–dua baris di area atas, dengan subtitle tetap di bidang bawah. Untuk judul horor, pilih `style:"horror"`: font [Creepster](../kampung/assets/fonts/README.md) asli dibundel; `plain` (default) tetap serif biasa. Formatnya hanya menyentuh judul, bukan subtitle. Jika sudah menambah judul di editor lain, biarkan saja. Tidak ada judul atau kartu gelap otomatis, tidak memakai sumber font eksternal, dan judul bukan kata-kata dalam SRT atau arahan ElevenLabs.
- Jika film sengaja **cold open** atau **POV tokoh** sebelum orientasi tempat, gunakan `mode:"cold_open"` atau `mode:"motivated_pov"` dengan `reason` dan `evidence` (ID beat yang terbaca pada gambar pertama yang terlihat). POV harus memakai kamera POV sungguhan. Uji apakah penonton tetap tahu konteks yang perlu diketahui pada waktunya.

## Uji nyata

```sh
python main.py init --episode pembuka_baru --living
python -m examples.opening_home --episode pembuka_baru
python main.py narrative --episode pembuka_baru --draft
# Read-through: bedakan VO tempat vs intro tokoh dan isi script-review.json.
python main.py narrative --episode pembuka_baru --draft --action approve --by "Nama editor" --note "Apa yang dicek"
python main.py plan --episode pembuka_baru
python main.py narrative --episode pembuka_baru
python main.py storyboard --episode pembuka_baru
python main.py render --episode pembuka_baru --proxy
```

Laporan audit menunjukkan letak title overlay, cue tempat, awal cut, awal cue intro, dan jarak awal setiap tokoh. Uji pada gambar yang benar-benar dirender, bukan hanya laporan: bisakah penonton membaca kampung dan judulnya? Apakah orang sudah melangkah saat cut? Apakah tas tetap menempel dan jalurnya menuju tujuan yang sama? Pemeriksaan proyeksi tidak memahami seluruh occlusion/piksel atau menilai kualitas isi VO. Contoh memakai audio ambience lokal dan teks sebagai rehearsal; masukkan VO asli secara eksternal bila tersedia. Tidak ada pembuatan suara atau panggilan ke ElevenLabs.
