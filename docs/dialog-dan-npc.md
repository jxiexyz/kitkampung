# Mulut tokoh saat dialog dan cara membuat NPC

Fitur ini opsional. Film lama yang tidak memakai `dialogue.json` tetap memakai ekspresi asli. Semua rekaman dialog berasal dari luar kit. Tidak ada TTS, upload, transkripsi otomatis, atau analisis fonem.

## Dialog: rekaman nyata menentukan waktu, viseme menentukan gambar

1. Tulis dialog yang benar-benar diucapkan. Rekam atau siapkan audio di luar kit, lalu taruh berkas lokal di `audio/` milik episode.
2. Masukkan cue yang sama ke `treatment.json → audio` dengan `role: "vo"` dan `start` absolut sejak awal film. Gunakan `trim` bila bagian bunyinya tidak dimulai dari detik nol berkas. Bisa mengatur gain dan fade di sana untuk mix.
3. Pakai `dialogue.json` untuk menugaskan bagian rekaman itu ke **1 pembicara dalam 1 shot**. Isi ID tokoh yang tepat dan waktu mulai/selesai dalam shot. `audio_cue` adalah indeks 0-based dari daftar audio episode (termasuk cue non-VO di atasnya). Kalau audio melintasi cut, pecah baris berdasarkan shot dan referensikan cue audio yang sama; tidak perlu membelah file.
4. Dengarkan rekaman dan tandai bentuk mulut utama. `visemes[].t` dihitung mulai awal **baris**, bukan awal shot atau file. Tidak perlu satu bentuk per huruf. Biarkan bentuk bertahan sejenak, tutup mulut untuk jeda, lalu periksa di video native.

```json
{
  "schema_version": 1,
  "lines": [{
    "id": "sari_menyapa",
    "shot": "teras_dekat",
    "speaker": "sari",
    "text": "Bu, aku pulang.",
    "start": 0.42,
    "end": 1.86,
    "source": "external_vo",
    "audio_cue": 0,
    "visemes": [
      {"t": 0, "shape": "closed"},
      {"t": 0.08, "shape": "round"},
      {"t": 0.35, "shape": "rest"},
      {"t": 0.56, "shape": "open"},
      {"t": 0.83, "shape": "closed"},
      {"t": 0.93, "shape": "round"},
      {"t": 1.13, "shape": "wide"},
      {"t": 1.32, "shape": "rest"}
    ]
  }]
}
```

Bentuk yang benar-benar dirender: `rest` (diam), `closed` (kontak bibir), `small` (bukaan kecil), `open` (bukaan besar), `wide` (lebar), `round` (membulat), `teeth` (gigi atas ringan di shot dekat). Perubahan bentuk dilunakkan sekitar 26–61 ms tanpa menggeser kepala atau memutar badan. `strength` opsional mengatur besar bukaan. Key harus meningkat ≥32 ms, dimulai pada 0, dan semua posisi masuk durasi baris. Mouth diambil dari wajah ilustrasi pada sudut aktual, bukan label awal. Wajah belakang, terlalu kecil di frame, atau tidur tidak mendapat mulut bicara. Pendengar tidak ikut komat-kamit.

Audio lokal hanya dipakai sebagai **gate senyap** dari rekaman yang sama (FFmpeg + envelope RMS; ambang default -46 dBFS terhadap berkas sumber sebelum mix, bisa diubah via `silence_db` dari -65 sampai -24). Gate menutup bentuk saat input pelan/senyap, tetapi tidak mengetahui kata atau fonem. Untuk bisikan, pilih ambang dengan mendengarkan, jangan memperpanjang viseme dengan menebak huruf. Suara bocor atau noise konstan di rekaman dapat melewati gate; gunakan file VO terpisah dari musik/ambience. `review` menandai bagian yang kebanyakan senyap, pembicara kecil/rear/keluar frame, dan memberi hitungan sampel. Berhasil render bukan sertifikat lip-sync atau occlusion; lihat dan dengarkan hasil.

- `source: "timing_only"` menyajikan latihan senyap tanpa VO. Hilangkan `audio_cue` dan labeli hasil sebagai latihan. Caption yang ada tidak pernah memicu bentuk mulut.
- `visibility: "offscreen"` boleh merujuk tokoh yang tidak ada di angle, dengan `visemes: []`. Audio tetap diputar dari mix episode biasa; jangan menggerakkan bibir tokoh yang kelihatan.
- Obrolan tumpang tindih bukan default. Bila memang sengaja, kedua baris harus `allow_crosstalk: true`, punya pembicara berbeda dan untuk VO gunakan cue terpisah. Dua baris bersamaan untuk satu tokoh ditolak.
- Cek dialog natural ketika diputar, termasuk jeda menjelang/meninggalkan cut. Benda yang menutupi wajah dan penilaian konteks tetap diverifikasi editor.

## NPC yang bisa dibuat agen lain

Gunakan `npc.json` per episode. Tetapkan fungsi naratif, ukuran tubuh (meter), bentuk wajah, rambut, warna kulit, outfit/pola, dan sedikit pembeda yang masuk akal untuk konteks. Tidak ada daftar tokoh bawaan wajib dan tidak ada pengaitan warna kulit/rambut/usia dengan pekerjaan, gender, moral, atau status. Nama serta peran tidak mengubah gerak atau menentukan tampilan secara tersirat.

```json
{
  "schema_version": 1,
  "people": [{
    "id": "sani",
    "name": "Sani",
    "role": "Menunggu pelanggan terakhir di warung.",
    "stage": "dewasa",
    "height": 1.66,
    "build": "sedang",
    "complexion": "sawo_hangat",
    "outfit": "jaga_warung",
    "hair": "scarf",
    "hair_tint": "arang",
    "face_shape": "oval",
    "garment": "trousers",
    "pattern": "plain",
    "colors": {"shirt": "#7c8c81", "scarf_color": "#676879"}
  }]
}
```

Pilihan aktual di `schemas/npc.schema.json` dan `configs/npc-presets.json`. Tahap `remaja`, `dewasa`, `sepuh` punya ukuran dasar dan detail wajah ringan; bukan rig bayi/anak kecil atau model anatomi khusus. `build_value` mengganti ukuran build bila perlu. Warna pakaian, kulit, sepatu dan rambut bisa ditulis eksplisit. Riasan/aksesori bentuk baru yang sudah didukung tetap bisa ditambah lewat kontrak `cast.json → parts`; lihat [Panduan karakter](character-design.md). Rambut `short_part` dan `short_wave`, rahang `square`, dan alis `straight` adalah opsi ilustrasi yang dapat dipilih terpisah untuk siapa pun. Jangan menebak tampilan dari nama atau peran. Pakaian/anggota tubuh dengan siluet baru di luar opsi yang ada bisa butuh art rig tambahan, tidak otomatis dari label outfit.

```sh
python main.py npc --episode cerita --blueprint npc.json
# Tinjau build/npc/roster.jpg dan build/npc/turnarounds/ sebelum menambah pemain.
python main.py npc --episode cerita --blueprint npc.json --apply
python main.py design --episode cerita --character sani
```

Default hanya membuat `build/npc/cast-fragment.json`, roster skala sama, turnaround, dan catatan peran. `--apply` menambah baris baru, menolak ID yang sudah ada, dan tidak mengganti tokoh mana pun. Pemain yang sudah ditambah adalah baris cast standar, dapat dipakai di episode yang sama atau disalin atas keputusan pembuat. Pilih ID mereka di `treatment.json`; taruh marka kaki, heading dan blocking seperti tokoh lain. Revisi siluet, pose, interaksi, aksesori dan tone pada lembar dan shot sebelum produksi. Membuat draf roster tidak mengubah proyek; mengubah cast lewat `--apply` atau menyunting `dialogue.json` membuat plan/review sebelumnya kedaluwarsa.

## Contoh yang dapat dijalankan

```sh
python main.py init --episode pelita_dialog
python -m examples.dialogue_story --episode pelita_dialog
python main.py npc --episode pelita_dialog --apply
python main.py plan --episode pelita_dialog
python main.py review --episode pelita_dialog
python main.py stills --episode pelita_dialog
python main.py render --episode pelita_dialog --proxy
python main.py approve --episode pelita_dialog --by "Nama reviewer" --note "Latihan timing senyap; cek mulut dan reaksi kedua tokoh."
python main.py render --episode pelita_dialog
python main.py validate --episode pelita_dialog --decode
```

Contoh membuat Raka (pemuda pemeran utama yang membuka dialog), Bu Ranti (lawan bicara), serta Iwan (contoh NPC pria yang disimpan di roster). Hasilnya video 9:16 tanpa rekaman suara, tetapi timing viseme, jeda dan pergantian pembicara dapat ditinjau.
