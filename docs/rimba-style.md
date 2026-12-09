# Gaya Rimba · siang dan malam di kampung berpapan

Ini pilihan per proyek atau per shot, **bukan mengganti Magrib/Late Dusk**. Pilih palette rimba_night atau rimba_day di project.json atau shot treatment.json. Keduanya merender set yang sama pada satu dunia metrik; pakai perpindahan palet jika waktu dalam cerita memang berubah. Tidak ada tiang judul otomatis, logo, sumber video, suara referensi, atau TTS.

## Yang dirender, bukan janji preset

- **Malam**: langit navy ke abu-biru, bulan bulat dengan halo lembut, hutan gelap yang masih berwarna, titik pelita amber dan pendar lokal (bukan filter oranye satu frame), finishing tanpa noise digital atau matte. Bulan dikunci pada arah dan elevasi dunia sehingga tidak menempel ke crop kamera. Praktikal tetap tampak sebagai benda di siang hari, tetapi tidak berpijar.
- **Siang**: langit biru kelabu, pekarangan oker, kanopi zaitun/hijau lebih terang, pakaian/tanah dibedakan lembut. Tidak sekadar menaikkan exposure dari malam. Lampu, tekstur kayu, bukaan, dan posisi pohon tidak berpindah karena perubahan palet.
- **Hutan**: panel daun membulat tidak seragam, gumpalan cahaya kecil, beda warna berdasarkan jarak, dan batang berakar. Angin melenturkan bagian atas; kamera tidak ikut bergoyang. Band kabut tipis di jauh tidak membuat objek dekat menjadi salah ukuran. Gunakan beberapa rumpun berlainan tinggi, kedalaman, dan jarak daripada memasukkan terus-menerus semua daun.
- **Karakter**: wajah bergaris dan mata masih terbaca, warna kain terpisah dari latar, kepala dan siku bergerak dengan pose yang dipilih. Bentuk baju/aksen bisa memakai dots atau parts episode-lokal seperti saku/pita; bukan menyalin kostum referensi. Lampu lokal tidak mengubah warna seluruh tubuh menjadi hitam. Gunakan aksi lama dan preset duduk/tidur yang tetap tersedia.
- **Rumah papan**: kind stilt_house membuat deck, kolong dengan tiang, pagar/tangga, atap dan dinding berlapis papan, bukan tempelan persegi. Ruang dalam diberi lantai, plafon, sudut, dan bukaan pintu tertentu. Daun dan objek luar dibelakang dinding; tidak otomatis tampak tembus ketika menggunakan kamera interior.
- **Kamera/edit**: wide dulu saat geografi penting, lalu potong ke profil tangga atau sudut teras yang benar-benar berbeda. Pakai OTS/reverse/dekat hanya jika informasi perlu dibedakan. Gerakkan eye/look pelan dan selektif; shot dialog boleh stabil. Tidak ada shake, roll atau pan wajib.
- **Caption**: takarir kecil terang, kata belum aktif lebih redup jika timing diberi, label pembicara dari data; clean SRT tetap tersedia. Tidak meniru label/rubrik onscreen dari contoh.

## Rumah dan lampu dalam worlds.json

    {
      "id": "rumah_papan",
      "kind": "stilt_house",
      "at": [0.72, 14.0],
      "dimensions": [4.34, 3.70, 2.36],
      "yaw": 0,
      "elevation": 0.99,
      "porch": 0.92,
      "stairs": {"width": 1.19, "run": 1.92, "steps": 6}
    }

Dimensi = lebar, dalam, tinggi dinding dalam meter; elevation = tinggi lantai; porch = panjang teras di depan rumah. Pada yaw 0, pintu dan tangga menghadap z yang lebih kecil. Angka contoh membuat enam anak tangga yang masing-masing naik 0,165 m dan memiliki pijakan 0,32 m. Plan menolak ukuran undakan yang terlalu pendek/tinggi. Posisi dan rotasi rumah dipakai pula oleh pengecekan pintu/gerak.

    {
      "id": "pelita_teras",
      "kind": "practical",
      "at": [1.91, 11.80],
      "height": 1.21,
      "intensity": 0.81,
      "radius": 2.25
    }

Height relatif ke permukaan pendukung di titik yang sama. Intensity 0–1, radius meter mengatur jangkauan glow ilustratif. world.atmosphere opsional: mist 0–1, moon_yaw -180…180°, moon_elevation 3…55°, moon_strength 0–1. Gambar rumah tetap berfungsi dengan mode lama, tapi pelita/atmosfer khusus hanya pada palet Rimba.

## Gerak dengan pijakan

Tetapkan contact: terrain dan step_m (misalnya 0.318 sesuai tread) di blok actors dalam treatment, selain path/acting biasa. Selama walk, satu kaki memegang mark dunia, kaki lain menempuh busur menuju mark baru; ketinggian pijakan dihitung dari tread aktual, bukan dari posisi gambar tangga. Panggul mengikuti permukaan yang diratakan agar badan tidak terangkat mendadak pada batas tread. Atur dua/lebih path marks dari depan tangga, melalui tengah tread, ke atas teras dan melalui bukaan jika masuk. Saat hanya menjauh/menoleh, pakai idle/look atau gestur tambahan yang punya alasan cerita. Cocokkan posisi terakhir di shot sebelumnya dan posisi awal shot berikutnya. Review menandai jalur terrain yang menembus sisi/belakang dinding. Ini bukan solver tumbukan semua anggota badan; posisi pegangan railing, dua aktor yang bertabrakan, anak tangga terlalu sempit, perubahan langkah di cut, serta detail lantai tetap dilihat ulang.

## Contoh produksi

    python main.py init --episode pelita
    python -m examples.rimba_story --episode pelita
    python main.py plan --episode pelita
    python main.py review --episode pelita
    python main.py stills --episode pelita
    python main.py render --episode pelita --proxy

Lanjutkan approve → render → validate --decode setelah melihat hasil. Gunakan --baseline-palette pada **episode kosong terpisah** untuk ablation palet lama dengan blocking/set baru yang sama. Tidak ada template atau episode lama yang diganti.

**Batas:** renderer ilustrasi 2,5D, bukan set 3D fisik. Model stilt_house asli punya satu bukaan pintu; [rumah bilik opsional](rumah-bilik.md) mendukung jendela yang ditulis secara eksplisit. Bangunan, dudukan lampu dan bayangannya tidak melakukan ray trace, shadow-map, window aperture bebas, atau simulasi cloth. Perilaku hewan/monster, penyelarasan fonem otomatis, dan exact rig aplikasi pembuat referensi bukan bagian rilis. Sutradara tetap menentukan adegan, framing, waktu cue, dan kecocokan visual.
