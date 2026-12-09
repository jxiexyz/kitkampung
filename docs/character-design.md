# Rancang karakter Kampung Senja

Mulai dari peran dan ukuran di cerita. Apakah penonton perlu membedakan dua orang dalam satu wide? Pilih dua tanda yang bereaksi baik terhadap jarak, misalnya bentuk rambut, siluet pakaian, atau aksen warna. Jangan mengandalkan motif kecil bila tokoh masih jauh. Pastikan warna kulit, baju dan rambut dipakai konsisten dari depan, kiri, kanan dan belakang.

## Kontrak cast.json

| Kolom | Yang benar-benar diterapkan |
|---|---|
| id, name | ID unik untuk blocking/camera; nama dibaca pada lembar desain. |
| height | Tinggi dalam **meter**, bukan persen layar. Skema mengizinkan 0,73–2,22. Jaga perbandingan yang masuk akal dengan kursi, pintu, tangga dan tokoh lain. Jangan membesarkan orang untuk menyiasati kamera. |
| build | Lebar ilustrasi 0,68–1,28. Tidak mengubah tinggi atau posisi tumpuan. |
| rig | illustrated = visual baru, legacy atau tidak ditulis = renderer lama. Template init baru memberi satu contoh illustrated. Demo Pelita memakai dua cast illustrated; episode lain tetap memakai pilihan semula. |
| face_shape | Untuk illustrated, pilih oval, round, atau tapered. Mengubah lebar/jaw, bukan menggambar wajah dari foto. |
| hair | crop, tie, long; illustrated juga menerima scarf. Gunakan hair_color untuk rambut. Untuk scarf, scarf_color opsional dan jika kosong mewarisi warna baju. |
| skin, shirt, bottom, hair_color, shoe | Warna heksadesimal RGB. shoe opsional. Palet adegan tetap memberi bayang/warna, tidak mengubah data tokoh. |
| garment | skirt, trousers, shorts. Illustrated menampilkannya lewat bentuk yang berbeda dan tetap terhubung ke sendi. |
| pattern | plain, dots; illustrated juga menerima weave. Tekstur ringan mengikuti bidang badan, tanpa perhiasan acak. |
| parts | Opsional: penanda kecil polygon/ellipse menempel ke head, torso, hip, near_hand, far_hand; offsets pecahan tinggi. Ini aksesori, tidak mengubah struktur tubuh atau membuat kontak prop otomatis. |

Nilai lengkap diperiksa oleh schemas/cast.schema.json. Pilih preset sebagai titik awal dari configs/character-presets.json; salin satu objek, tambahkan id dan name, lalu ganti ciri yang cocok dengan karakter baru. Itu contoh palet/proporsi yang benar-benar diterima renderer, bukan daftar karakter wajib. Untuk illustrated, tulis face_shape, hair, dan garment secara eksplisit. Opsi baru tidak boleh ditaruh pada rig legacy karena tidak akan dirender dengan benar.

## Sebelum bikin adegan panjang

    python main.py init --episode tokoh_baru
    # Edit cast.json. Episode template berisi ID sari; ganti sesuai tokoh asli.
    python main.py design --episode tokoh_baru --character sari --palette rimba_day
    python main.py design --episode tokoh_baru --character sari --palette rimba_night --compare

Design bisa dijalankan sebelum treatment selesai. Hasilnya build/design/ID.jpg serta JSON ringkas berisi tinggi, palet, waktu/aksi dan SHA frame panel. Ini gambar dari renderer produksi, bukan ilustrasi terpisah: empat arah diam, jalan, menunjuk, duduk di bangku, dan rebah di dipan. Crop inspeksi dikunci per pose, sama untuk pasangan sebelum/sesudah. Compare mempertahankan kamera dan tinggi yang sama, tetapi legacy hanya bisa menunjukkan pola plain sebagai padanan weave, dan long sebagai padanan scarf.

Periksa bahwa semua sudut masih orang yang sama: garis wajah dan belahan rambut, warna, postur, panjang baju, alas kaki, dan satu tanda khasnya. Lihat profil kiri dan kanan, bukan hanya depan. Mata tidak boleh muncul di belakang kepala. Periksa siku/tangan saat menunjuk; lutut/pergelangan saat langkah; tepi bangku/dipan saat duduk/rebah. Gunakan shot luas untuk menilai ukuran terhadap set, bukan dari crop zoom. Kalau tokoh tampak terlalu besar, periksa meter dan jarak kamera sebelum mengubah tinggi.

Pada rig illustrated, face di acting adalah petunjuk awal, bukan tombol memutar kepala di tengah shot. Gunakan heading untuk arah dunia antarsudut, glance kecil untuk lirikan relatif, dan turn untuk memutar badan serta menapak ulang. Lihat [arah dan lirikan](arah-dan-lirikan-karakter.md). Rig masih ilustrasi 2,5D dengan keluarga tampak, tanpa penyelarasan fonem otomatis atau solver tabrakan lengkap. Untuk bentuk mulut bertanda waktu dan blueprint tokoh baru, gunakan [dialog dan NPC](dialog-dan-npc.md). Kontak tangan bertumpu pada apa yang bisa diperiksa dari pose dan staging, bukan deteksi prop ajaib. Jika kamera terlalu dekat sampai anggota badan memotong near plane, staging ulang shot.

## Pengetesan akhir

Jalankan plan, review, stills/proxy, dan tonton transisi; lembar pose tidak membuktikan semua benturan, pakaian atau skala di shot final. Pelita memperbaiki cast dan arah/pose tokohnya saja. Tidak ada perubahan dunia, kamera, dialog, cahaya atau audio. Master sebelum dan sesudah dibandingkan pada waktu sama.

Untuk variasi kepala ilustrasi, `short_part` dan `short_wave` memiliki garis pelipis dan tengkuk berbeda pada depan/profil/belakang. Gunakan `face_shape: "square"` untuk variasi rahang dan `brow_shape: "straight"` untuk alis lebih lurus bila cocok. Ini pilihan gambar untuk siapa pun, bukan aturan bentuk berdasarkan gender.
