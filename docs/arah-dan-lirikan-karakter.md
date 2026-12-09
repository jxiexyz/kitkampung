# Arah badan, lirikan, berputar

Rig illustrated memakai **satu arah badan** untuk bahu, pinggul, tangan dan kaki. Saat berjalan, arah datang dari lintasan dunia. Setelah berhenti, tokoh mempertahankan arah dan pijakan terakhir; kalau satu kaki masih di udara, ia menutup langkahnya dulu. Mengganti kamera ke reverse hanya mengganti sisi tubuh yang tampak, **bukan** memutar tokoh.

## Tulis arah tokoh, bukan arah PNG kepalanya

- face adalah petunjuk tampilan awal shot untuk tokoh yang belum punya heading fisik. Nilainya front, right, rear atau left. **Jangan menggantinya di tengah shot** pada rig illustrated. Plan menolak cara lama memaksa gambar kepala berbeda arah.
- Pada blok aktor, heading opsional adalah arah badan awal **dalam koordinat dunia**: 0° = +z, +90° = +x, ±180° = −z, −90° = −x. Tulis heading yang sama di ulang-sudut/reverse jika posisinya sama dan tokoh belum berputar. Penyelesaian turn dari shot sebelumnya bisa dilanjutkan sebagai heading awal baru.
- glance pada satu event adalah putaran kepala kecil **relatif badan** dalam derajat (−32° sampai +32°). Arah kepala mengikuti badan ditambah lirikan yang masuk halus; kaki/shoulder tidak pindah hanya karena lirikan. Gunakan sekitar 10–25° untuk waspada atau melihat sekilas. Lirikan ada pada sisi yang masuk akal, bukan melihat orang yang tepat di belakang punggung. Gunakan full turn untuk itu.
- Untuk full turn, hentikan langkah, sisakan pijakan yang level, lalu gunakan act: turn dengan turn_to dan turn_seconds. Perintah memilih lintasan sudut terpendek, menggeser berat ke kaki yang menumpu, lalu menempatkan kaki yang lain; untuk hampir balik 180°, gerak dibagi jadi beberapa langkah pendek. Tidak ada kedua telapak terangkat dalam satu frame. Jangan pakai turn di undakan, pada tepi platform, atau saat masih duduk/berbaring. Berdiri/turun dulu lewat preset yang benar.
- Stop sebelum mengubah jalur hampir berbalik; jangan membuat U-turn mentah pada polyline dan membiarkan pose walk tetap aktif. Ganti jalur lewat keyframe dan event dengan waktu nyata. Jika cut menghilangkan waktu, jelaskan lewat continuity_reason.
- Bangku/dipan menentukan bidang badan sesuai geometri. Lirikan kecil saat duduk tidak menggeser kaki atau bokong; rangkaian tidur/terbangun menjaga kepala dan dada selaras. Pose menunjuk tetap menempel pada bahu/pose yang tepat. Perintah ini **bukan** solver tangan otomatis ke semua prop, dan tidak membuat kontak baru.
- Reviewer menandai perubahan heading besar antar-shot saat posisi dan ruang sama. Putar preview sebelum sign-off, lihat dua kaki, bahu, dan mata, serta pahami urutan action di sekitar cut. Bentuk rig tetap ilustrasi 2,5D dengan beberapa keluarga tampak, bukan putaran model 3D penuh. Tidak ada perubahan otomatis pada kamera, latar, atau suara.

## Contoh: tokoh berhenti lalu merespons dari belakang

    {
      "id": "lira",
      "heading": 0,
      "path": [{"t": 0, "at": [0, 3]}],
      "acting": [
        {"t": 0, "act": "idle", "face": "rear"},
        {"t": 0.55, "act": "look", "face": "rear", "glance": -20},
        {"t": 1.15, "act": "turn", "face": "rear", "turn_to": -155, "turn_seconds": 1.3}
      ]
    }

Beri shot waktu untuk menyelesaikan turn. Label face tetap rear sebagai petunjuk awal; tampilan akhir otomatis mengikuti hasil heading dan posisi kamera. Turn aktual dalam Pelita memakai data ini pada shot pagi. Di interior, Lira melirik kecil lalu memutar bahu/pinggul ke Uma, bukan mengganti wajah ke arah berlawanan dari lintasan kaki.

## Cara uji

Lembar design menguji facing dan pose umum. Untuk perubahan arah, tonton frame sebelum lirikan, di puncaknya, saat berat pindah dan saat kaki kedua menapak. Coba reverse dengan heading dunia yang sama. Pastikan kaki tidak bergeser saat mendarat dan jangan gunakan kamera baru untuk menutupi badan yang salah hadap. Tes membuka kasus balik hampir 180°, pindah arah kamera, wajah profil, lorong berjalan, undakan, serta duduk/rebah.
