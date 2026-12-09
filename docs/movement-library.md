# Kit gerak karakter sehari-hari

Preset ini menggerakkan **sendi tubuh yang terlihat**, selain gerak lama idle/walk/look/call/point/hold. Setiap event pada acting aktif pada detik lokal shot. Angka seconds opsional hanya untuk transisi. Pose akhir ditahan sampai event berikut. Pilih face: front, rear, left, atau right; arah left/right berarti profil pada gambar. Furnitur dan sendi diproyeksikan oleh kamera yang sama; agen tidak perlu menggeser PNG tangan/kaki.

| Yang dibutuhkan | Rangkaian event |
|---|---|
| Duduk | ready → sit_down → seated → stand_up → ready, target kursi/bangku yang sama. Boleh mulai dari seated jika shot dibuka saat sudah duduk. Pinggul turun dan mundur ke dudukan, badan condong untuk pindah berat, kaki tetap di pijakan. |
| Tidur & bangun | bed_sit → lie_down → sleep → wake → get_up → ready, target dipan/kasur yang sama. bed_sit adalah duduk di tepi. Boleh mulai dari sleep jika sudah tidur sebelum cut. wake membuka mata dan mengangkat badan masih di kasur. get_up menurunkan kaki dulu, baru berdiri. Saat sleep, napas kecil menggerakkan dada tanpa menggeser pinggul/kaki. |
| Jongkok | Tanpa target: ready → crouch_down → crouched → crouch_up → ready. Pinggul turun, lutut menekuk, sepatu menetap. |
| Bungkuk / raih dekat tanah | Tanpa target: ready → reach_low → reach_hold → straighten → ready. Tangan meraih rendah; bukan animasi mengambil atau menempelkan barang. |
| Kaget | startle: badan tersentak dan siku/tangan naik lalu kembali, tanpa melompat. Sisakan jeda. |

## Siapkan permukaan nyata

Di worlds.json atur kind: bench, chair, atau bed. dimensions adalah [panjang/lebar sepanjang sumbu furnitur, kedalaman dari muka ke belakang, tinggi permukaan dari tanah] dalam meter. at adalah pusat furnitur di lantai. yaw memutar furnitur dalam derajat. Pada yaw 0, panjang mengikuti x dan muka menghadap z yang lebih kecil. Pilihan warna: material (kayu), cloth (kasur); head_end: negative atau positive memilih ujung bantal sepanjang sumbu panjang, default negative.

Contoh bangku at: [-1.36,9.4], dimensions: [1.62,.46,.45], yaw: 0. **Pijakan tokoh berada di depan bangku, bukan pusatnya:** z = 9.4 − (.46/2 + .155) = **9.015 m**. Untuk kasur, tambahan di luar tepi .165 m. Jika yaw tidak nol, gunakan arah depan v = (sin(yaw), −cos(yaw)) di bidang x/z, kali jarak itu. Plan melaporkan koordinat mark yang harus dipakai jika salah.

    {
      "id": "sari",
      "path": [{"t": 0, "at": [-1.36, 9.015]}],
      "acting": [
        {"t": 0, "act": "ready", "face": "left", "target": "bangku"},
        {"t": 0.6, "act": "sit_down", "face": "left", "target": "bangku", "seconds": 0.85},
        {"t": 1.6, "act": "seated", "face": "left", "target": "bangku"},
        {"t": 2.9, "act": "stand_up", "face": "left", "target": "bangku", "seconds": 0.9}
      ]
    }

- Ready tanpa target cocok untuk lantai. Ready dengan target memakai **pijakan dan arah dukungan yang sama** sebelum/sesudah transisi. Jangan tiba-tiba ganti target atau ready tanpa target saat kaki masih terkunci; buat langkah penghubung sesuai kebutuhan.
- Selesaikan satu transisi sebelum memotong atau menambahkan event. Aksi ditambatkan ke furnitur hanya selama intervalnya; boleh berjalan ke mark sebelum mulai. Plan mencegah salah jenis furnitur, pose awal/akhir tak cocok, dudukan terlalu tinggi/kasur terlalu pendek, dan mark bergeser saat aksi.
- Review menandai pose/tumpuan tak konsisten antar-cut pada lokasi sama jika belum dijelaskan. continuity_reason hanya untuk loncatan waktu yang diniatkan. Cek outline tokoh, garis sepatu, bantal, tepi kasur, tangan, dan oklusi pada angle yang dipakai. Tidur paling jelas dari samping atau tiga perempat, bukan end-on. Untuk kursi bersandaran, lihat apakah bentuk tubuh/tumpuan masih terbaca.
- Rig ilustrasi 2,5D, bukan simulasi tabrakan/furnitur penuh. Bentuk dan tumpuan dihitung bersama, tetapi objek yang saling memotong mungkin perlu staging terpisah. Tidak ada pegangan prop otomatis, selimut melilit, tidur bebas menggeliat, melompat, atau VO tambahan.
- Pose lama tetap berjalan. Preset ini digunakan per shot/aktor, bukan penggantian default. Demo tanpa trek audio agar perbedaan gerak mudah diperiksa.

## Lihat contoh yang benar-benar dirender

    python main.py motion-demo --episode jeda
    python main.py plan --episode jeda
    python main.py review --episode jeda
    python main.py stills --episode jeda
    python main.py render --episode jeda --proxy

Untuk master setelah melihat preview, lanjutkan approve → render → validate --decode dari README. examples/movement.py adalah contoh data utuh. Demo Lonceng di Pematang tidak berubah.
