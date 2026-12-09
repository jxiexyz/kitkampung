# Kampung Senja Kit

Kit produksi animasi **9:16 native** untuk cerita kampung bergambar: cahaya magrib mauve–tembaga, warna bahan pudar, wajah dan pakaian yang terbaca, sawah berpetak dengan tanaman berakar, serta kamera stabil dengan pergeseran lapisan yang benar. Proyek independen; tidak membutuhkan ShadowKit atau koneksi saat membuat video.

Demo **Lonceng di Pematang**: Sari menyusul Bayu di pematang, Bayu mendengar bunyi, lalu insert membedakan lonceng yang bergerak dari pita yang tetap diam. Cerita, tokoh, bentuk, dan audio contoh dibuat untuk kit ini. Video referensi tidak disertakan. Pembahasan referensi ada di [docs/reference-breakdown.md](docs/reference-breakdown.md).

## Rancang karakter

Rig illustrated opsional memakai bentuk rambut, wajah, pakaian, tangan dan sepatu yang lebih rapi pada rig gerak yang sama. Jalankan python main.py design --episode nama --character ID untuk mengecek arah dan pose dari cast.json sebelum membuat shot. [Panduan karakter dan preset](docs/character-design.md). [Arah badan, lirikan dan turn](docs/arah-dan-lirikan-karakter.md).

## Pilihan gaya Rimba

Gunakan rimba_night atau rimba_day untuk kontras malam biru/pelita kecil dan pagi yang hangat, kanopi berlapis, rumah panggung dengan tangga dan ruang dalam. [Pengaturan gaya dan pijakan](docs/rimba-style.md) · [bedah referensi](docs/rimba-reference-breakdown.md). Palet lama tetap tersedia.

## Workbench cerita dan bukti visual

Agen bisa menulis sendiri pertanyaan cerita, eskalasi, dan payoff, lalu menautkan tiap beat ke tindakan atau benda yang benar-benar harus terlihat. Gunakan brief, storyboard, review dan learn untuk melihat bukti frame, memperbaiki satu shot, dan membawa pelajaran yang sudah diverifikasi ke brief lain yang relevan. [Panduan editorial dan properti kustom](docs/editorial-workbench.md).

## Gerak duduk, tidur, dan aksi harian

Kursi, bangku dan dipan menjadi tumpuan rig yang sama dengan permukaan pada gambar. Ada transisi duduk/berdiri, rebah/tidur/terbangun/turun, jongkok, raih rendah, dan kaget. Lihat [panduan preset dan tumpuan](docs/movement-library.md). Untuk contoh: python main.py motion-demo --episode jeda.

## Jalankan

Perlu Python 3.10+ serta FFmpeg/ffprobe dengan encoder libx264 pada PATH.

```sh
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

python main.py demo --episode lonceng
python main.py plan --episode lonceng
python main.py review --episode lonceng
python main.py stills --episode lonceng
python main.py render --episode lonceng --proxy
```

Putar proxy `episodes/lonceng/final/preview.mp4`. Lihat warning dan gambar di `build/`, perbaiki sumber bila perlu, lalu ulangi `plan`, `review` dan proxy. Untuk master, catat siapa yang meninjau hasil (ganti nama dan catatan contoh):

```sh
python main.py approve --episode lonceng --by "Nama reviewer" --note "Preview dan kontinuitas sudah ditonton."
python main.py render --episode lonceng
python main.py validate --episode lonceng --decode
python -m unittest discover -s tests -v
```

Master `final/episode.mp4` H.264/yuv420p, piksel persegi, **1080×1920** tanpa upscale. Proyek menerima 24 atau 30 fps. Proxy 450×800 hanya untuk review. Master menyimpan sidik sumber, bukan hanya nama file; ubah cerita/cast/dunia/shot/audio dan persetujuan lama tidak berlaku. Approval lokal tidak merupakan publikasi atau persetujuan pemilik. Episode baru: `python main.py init --episode cerita_baru`.

| Lokasi | Tanggung jawab |
|---|---|
| `AGENTS.md`, `docs/` | Alur kerja produksi/QA, arahan gaya, panduan authoring, bukti referensi |
| `configs/`, `schemas/`, `templates/` | Palet lokal, template netral, skema versi 1 |
| `episodes/<id>/story.md`, `treatment.json` | Cerita dan shot: tujuan, waktu, kamera, aksi, edit, caption, campuran audio |
| `episodes/<id>/cast.json`, `worlds.json`, `audio/` | Desain tokoh, geometri dunia, aset suara yang haknya sudah jelas |
| `kampung/` | Proyeksi kamera, authoring/validasi, animator aktor/alam, renderer, takarir dan ekspor |
| `examples/`, `tests/` | Demo orisinal yang dibuat dari definisi data dan regresi |

Fitur dalam runtime: kamera eye/look/lens ber-keyframe, layering jarak, lokasi yang disusun dari path/petak/tanaman/rumah/properti, manusia depan/belakang/profil, kedip dan gestur, arus angin pada daun, grade/caption yang konsisten, SRT bersih, musik/efek/VO eksternal yang diimpor jika tersedia. **Tidak ada TTS, penyelarasan fonem otomatis, pelacak video, aset referensi, jaringan otomatis, ataupun generator penuh 3D.** Kurva siklus langkah ilustratif; kontak dan penyebutan visual tetap perlu ditonton. Lihat [authoring](docs/authoring.md) dan [review](docs/review.md).

### Fondasi latar sederhana yang terbaca (opsional)

Tentukan satu landmark nyata, rute aksi dan sampai tiga penanda konteks pada dunia yang sama. `setting` mendukung punggungan dunia, tepi lereng dan penataan satu lokasi dari banyak sudut; `outcrop` adalah batu berpijak, bukan bidang dekoratif. `plan` dan `review` membantu memeriksa referensi, tangga, lintasan dan framing. Tidak menambahkan detail otomatis atau mengubah episode lama. [Panduan fondasi latar](docs/fondasi-latar.md).

### Isi latar sesuai konteks (opsional)

Ruang, teras dan hutan bisa memakai lapisan ringan `dressing` pada `worlds.json`: pilih pemakaian ruang atau habitat, lalu 2–4 detail berpijak tanpa memenuhi jalan. Kit memeriksa pintu, undakan dan jalur serta menyimpan alasan/posisi pada review. [Panduan dressing konteks](docs/dressing-konteks.md) berisi pilihan, contoh CLI dan batasannya. Episode tanpa dressing tetap merender seperti sebelumnya.

### Rumah bilik (opsional)

Pakai bangunan `bilik_house` untuk dinding anyaman bambu opak, rangka kayu, undakan dan teras dengan tumpuan yang sama untuk tokoh. Bukaan pintu/jendela dibuat eksplisit. Untuk malam, pelita dalam bisa memberi sedikit warna hangat pada anyaman, tanpa membuat dinding tembus. Lihat [panduan dan contoh rumah bilik](docs/rumah-bilik.md).

### Finishing jernih di semua palet

Kit tidak menambahkan grain digital. Gradasi, pencahayaan, garis anyaman, dan tepi karakter tetap berasal dari render asli, bukan filter sharpen. Lihat [panduan finishing](docs/finishing-jernih.md).

### Dialog ilustrasi dan pembuatan NPC (opsional)

Olah viseme berdasarkan rekaman lokal milik pembuat; VO tetap dari luar, sedangkan jeda rekaman dapat menutup mulut pembicara. Buat tokoh asli dengan blueprint episode-lokal, lalu cek skala dan empat arah dari renderer yang sama. [Panduan dialog dan NPC](docs/dialog-dan-npc.md) berisi schema nyata, sampel tanpa audio, dan alur CLI.

### Kamera: zoom optik panjang (opsional)

Perbesar lensa dari wide ke dekat dalam satu pengambilan stabil, dengan target aktor atau benda yang jelas. [Panduan zoom](docs/zoom-optik.md) memuat contoh, pengukuran dan perbedaan optik vs dolly.

### POV dan penyutradaraan kamera

Tulis bidikan mata tokoh dengan tangan dan benda portabel, atau tentukan tujuan, sudut dan gerak kamera yang benar-benar dirender. [Cinematic Direction & POV guide](docs/cinematic-direction.md) memuat contoh ponsel, senter, dan cara menguji kontinuitas.

### Kit hantu opsional

[Kit hantu: wajah, siluet, gerak](docs/kit-hantu.md) membuat cast hantu per episode tanpa mengubah mesin: pocong dengan lompatan pendek dan sosok rambut panjang yang melayang atau diam. Pilih bidang wajah, mata, rahang, kain, warna serta ekspresi. Gunakan perintah `ghost` untuk blueprint/lembar desain, dan `design` untuk cast yang sudah diimpor. Episode manusia yang tidak memilihnya tetap sama.

### Staging hantu sebelum reveal

Gunakan [gate hantu samar dan reveal](docs/hantu-samar-dan-reveal.md) untuk ketegangan: tidak terlihat, fragmen tanpa detail yang singkat, atau bentuk utuh yang terikat pada frame klimaks. Paparan teaser dihitung melintasi cut. Desain dan episode lama tanpa gate tidak berubah.

### Storytelling / screenplay workbench

[Workbench authoring guide](docs/storytelling-workbench.md): draft a story and dialogue before blocking shots, then bind actual actor/prop/location evidence, decisions, reveals, narration and clean captions to the cut. Two independent sample episodes exercise the same runtime. No screenplay generator, automatic storytelling score or voice engine; record the clean words externally and import local files if needed.


### Gate naratif, dialog, dan VO eksternal

Untuk cerita baru gunakan `init --living`. [Pembuka tempat dan tokoh](docs/pembuka-tempat-dan-tokoh.md) mempertahankan reveal lokasi, judul opsional dan VO tempat sebelum handoff ke tokoh yang sedang bergerak. [Adegan hidup](docs/adegan-hidup.md) memeriksa gerak tokoh dan urutan efek/dialog di clock edit tanpa menghitung gerakan kamera sebagai akting. [Kausalitas cerita](docs/kausalitas-cerita.md) mengaitkan keputusan, pemicu yang dapat dialami penonton, akibat dan perpindahan topik ke naskah dan timeline, tanpa memaksa pola adegan. [Panduan produksi naratif](docs/cinematic-narrative-gate.md) menjelaskan kapan sebuah beat dibawa gambar, reaksi, dialog/offscreen, bunyi, keheningan atau VO; bagaimana menjaga POV dan urutan reveal; serta gate script/read-through sebelum preview dan render. Voice export berisi teks bersih per pembicara dan arahan terpisah, bukan engine sintesis. Alur lama tetap kompatibel.


### Kontinuitas suara dan pegangan

[Kit suara dan prop lintas cut](docs/kontinuitas-suara-dan-prop.md) memakai satu take eksternal yang tetap berjalan ketika picture cut berganti, serta satu properti world-space dengan pegangan yang benar-benar dipakai rig. Gunakan untuk putus dugaan, reaksi, serah-terima dan bukti visual yang tidak perlu diceritakan ulang. Tidak ada TTS.

For an original wooden house or approach, use the metric [timber, graded yard, mounted light, and entrance workflow](docs/fondasi-rumah-kayu.md). Start with readable geography and verify the same door, lamp and actor across the cut.

For warm packed earth and a real open/close action, use the opt-in [earth, hinged door and handle contact workflow](docs/tanah-dan-pintu.md). Confirm the closed leaf, hand on the lever, a clear threshold, and the same door state after the cut.
