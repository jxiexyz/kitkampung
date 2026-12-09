# Authoring: dari cerita ke shot yang benar-benar bergerak

1. **Premis dan blocking.** Di `story.md` tulis tempat konkret, apa yang diinginkan tokoh, hambatan, dan bukti yang bisa dilihat/didengar. Buat ID lokasi/cast yang unik. Di `treatment.json` tulis fungsi tiap `beat`, waktu dan benda/aktor `focus`. Tidak ada pengisi cerita otomatis. Pilih cut pada aksi/perubahan informasi.
2. **Tempat.** `worlds.json` adalah daftar lokasi. Koordinat tanah `[x,z]` dalam meter; posisi camera `[x,y,z]`, `y` tinggi. `fields[].bounds` adalah dua sudut berurutan; `spacing`, `plant_height`, `seed` mengatur rumpun berbaris. `paths[].points` adalah polyline yang terlihat dari kedua arah; `width` dan `rise` mengatur lebar dan elevasi pijakan. `ground[]` adalah poligon horizontal datar. Objek `bamboo`/`tree` memakai `height/spread/stems/seed`; `house` memakai `dimensions:[lebar,dalam,tinggi dinding]`, `rise/wall/roof`; `marker` memakai `height/span/color`; `bell` memakai `height/swing/ring_on/rate/color/ribbon/wood`. `ring_on` adalah detik **sejak episode mulai**: phase lonceng lanjut melewati cut, independen dari angin. `wind` dari -1 ke +1 berpengaruh ke tanaman/pita, bukan menggoyang kamera. Hanya bagian atas batang yang melentur; akarnya tetap.
3. **Ukuran dan lokasi.** Gunakan orang dewasa sekitar 1,55–1,82 m dan pintu sekitar 1,82 m (ukuran default rumah). Dekat kamera boleh terlihat besar, tapi jangan memperbesar model untuk mengisi frame. Cek tinggi badan di depan rumah pada jarak sama. Kamera tidak boleh berada di dalam volume rumah kecuali sengaja dirakit sebagai shot lain; kit saat ini renderer eksterior, bukan interior lengkap.
4. **Cast.** `cast.json` menyimpan tinggi, build, warna kulit/baju/bawahan/rambut, `hair: crop|tie|long`, `garment: skirt|trousers|shorts`, dan `pattern: plain|dots`. Warna badan dan wajah bergaya ilustrasi, bukan siluet. Aksi `idle, walk, look, call, point, hold` digerakkan oleh `acting` mulai pada detik lokal, dengan `face: front|rear|left|right`; `left/right` adalah arah di layar, bukan rotasi model 3D. Angkat tangan/pose berangsur; perubahan arah hadap dipilih dengan key diskret, paling natural saat cut atau ditata sengaja. `target` adalah metadata blocking dan QC untuk menunjukkan objek valid, bukan IK yang mengunci tangan ke benda. Buat titik kunci `path` untuk perpindahan dan berhenti, bukan geser label kamera; phase langkah berdasarkan jarak, fade ke pose diam ketika kecepatan mendekati nol.
5. **Kamera dan edit.** Key pertama wajib `t:0`. `eye/look/lens/anchor` memengaruhi proyeksi berlapis, bukan zoom bitmap; naik/turun horizon untuk low/high beat. Contoh OTS: mata kamera sedikit di belakang aktor dekat, kepala/bahu tampak di tepi, aktor jauh menyisakan ruang tatap. Lakukan reverse dari titik lain **di lokasi yang sama** dan cek garis pandang. Transisi `hard`, `match` (keduanya hard cut; match dibuktikan penataan), `fade_to_black`, `fade_from_black`. Tidak ada kamera getar, roll, blur lensa fisik, atau auto-title. `type:black` hanya jika sengaja ditulis.
6. **Caption.** `captions:[{start,end,text,speaker,words}]` memakai detik lokal shot, cue tidak tumpang tindih. Jika memakai `words`, titik masuknya monoton dan gabungan katanya harus identik dengan teks. Pilih `burn` (tampil aman di bawah tengah + SRT), `sidecar` (SRT saja), atau `off` di `project.json`. SRT bersih: tanpa label speaker, kontrol efek, tag ElevenLabs atau penekanan per kata. Hindari mengeja setiap kata jika tidak punya timing yang cocok.
7. **Suara.** Taruh rekaman/fx yang boleh dipakai di `audio/`. Field `file` wajib relatif; tidak ada URL, path absolut atau symlink. Isi `role: vo|ambience|fx|music`, `start` (detik episode), `trim`, `duration`, gain dB, `fade_in/out` sesuai kebutuhan. Sinkronkan cue dengan gambar setelah memasukkan rekaman, jangan menebak timing. Untuk tokoh yang terlihat bicara, ikuti [dialog dengan viseme manual](dialog-dan-npc.md); caption bukan pemicu mulut. Hasilnya AAC dengan limiter, tanpa stems/auto ducking/tts. Demo memuat efek & ambience orisinal yang dibuat sebagai fixture oleh skrip demo, tanpa suara manusia; runtime umum hanya mencampur berkas masukan.
8. **Revisi.** Pada cut lokasi sama, loncatan aktor yang jauh ditandai. `continuity_reason` menjelaskan elipsis yang memang disengaja. QC belum mampu memahami maksud caption atau semua kasus tumpang tindih prop; cek hasil decode. Lihat data paling lengkap di `examples/demo.py` setelah menelusuri output `main.py demo`.

### Keyframe minimal

```json
{
  "id": "sari",
  "path": [
    {"t": 0, "at": [0.0, 6.0]},
    {"t": 2.0, "at": [0.1, 7.2], "ease": "smooth"}
  ],
  "acting": [{"t": 0, "act": "walk", "face": "rear"}]
}
```

`smooth` adalah percepatan/pelambatan ease-in/out untuk segment yang berakhir pada key itu; `linear` default, `hold` untuk perpindahan diskret hanya jika sengaja. Cara menambah jenis dunia atau rig baru: perluas skema, builder, tes dan docs bersama; jangan menambah nama yang tidak dipakai renderer.

Zoom jauh ke dekat yang tidak memindahkan tripod memakai [zoom optik](zoom-optik.md). Untuk pindah posisi kamera gunakan keyframe biasa.
