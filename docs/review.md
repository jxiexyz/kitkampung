# Cek sebelum final

**Pengecekan nyata:** rujukan aset, format/schema dan fps, urutan track, batas waktu caption/audio, jumlah frame, SAR/DAR, ukuran, codec, sidik input/ekspor, fokus yang keluar dari crop pada sampel, lintasan tokoh terlalu cepat, perubahan posisi cut tanpa alasan, kamera masuk rumah, caption yang terlalu berat dibaca. `validate --decode` mendekode seluruh video dan audio.

**Lihat/putar**, jangan hanya membaca JSON:
- Apakah shot awal sudah menunjukkan tempat yang sungguh dipakai? Pastikan sawah/jalan/rumah sesuai dengan ucapan. Dimensi pintu, orang, properti di kedalaman sama harus masuk akal.
- Cek tiang/atap/kaki menginjak atau bergantung pada sesuatu. Benda dekat menghalangi benda jauh dengan masuk akal. Shell rumah dan objek di kit adalah ilustrasi dengan urut lapis per objek, bukan Z-buffer per piksel; objek saling potong bisa perlu reposisi.
- Ikuti arah Sari/Bayu antar cut. OTS memperlihatkan mana yang dekat dan yang jauh. Reverse masih memegang tempat yang sama. Tanyakan jika penonton tahu siapa yang menoleh atau menunjuk ke mana.
- Jika bunyi/clue dipakai, putar campuran audio dan lihat sebelum/sesudah onset. Jangan menyebut ada VO bila belum ada rekaman. Verifikasi pita yang diam tetap terbaca di dekat lonceng bergerak.
- Caption terbaca pada HP: cukup lama, tidak menutup wajah/bukti, bukan cara untuk menutupi staging tidak jelas. Cek bahasa natural, bukan salinan.
- Cek pola tanah, tepian picture, noise digital, kontras detail halus, dan highlight di render native. Proxy bukan ukuran hasil master.
- Batas utama: ilustrasi 2,5D melewati proyeksi yang sama, bukan animasi 3D penuh. Tidak ada collision solve otomatis, penyelarasan fonem otomatis, cloth physics, rig hewan/makhluk yang matang, pencahayaan fisik, pemodelan air, atau efek title/map otomatis. Tambahkan perilaku khusus dengan tes jika proyek membutuhkannya.
