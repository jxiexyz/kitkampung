# Panduan agen produksi Kampung Senja

- Kit baru, jangan mengubah ShadowKit atau mengambil aset dari episode pengguna lain. Jangan publikasikan apa pun tanpa arahan.
- Buat satu episode lokal dengan `main.py init`. Tulis premis Bahasa Indonesia dan peta tempat di `story.md`; tulis cara setiap beat **terlihat** di `treatment.json`. Model cerita bukan otomatis dibuat oleh CLI.
- Untuk gambar karakter illustrated, jangan ganti face sebagai rotasi kepala. Pertahankan heading dunia saat reverse, gunakan glance kecil, atau hentikan jalan lalu gunakan turn pada tumpuan rata. Lihat docs/arah-dan-lirikan-karakter.md.
- Untuk tokoh baru, pakai nilai yang didukung schemas/cast.schema.json dan panduan docs/character-design.md. Render design dari cast aktual sebelum produksi: periksa identitas depan/samping/belakang, bentuk tangan/kaki, pakaian, dan skala dalam meter. Jangan mengarang nama field/preset yang tidak dipakai renderer.
- Gunakan cast/world episode-lokal baru. Ukuran dan jalur dalam meter. Cocokkan benda yang diceritakan dengan benda yang terbaca pada frame; pematang berarti jalur di antara petak, bukan lorong rumah. Tanam satu geografi lalu ambil sudut baru di ruangan/dunia itu, bukan mengganti latar dengan gambar lepas.
- Awali dengan tempat atau suasana jika masuk akal; judul terpisah bukan default. Tidak harus satu formula: wide untuk orientasi, OTS/reverse untuk lawan bicara, insert untuk petunjuk yang betul-betul menambah informasi. Jangan menyisipkan shot hanya untuk variasi.
- Gunakan pergerakan aktor yang memulai/mengakhiri tindakan pada waktu bermakna; pilih depan/rear/profil, bukan semuanya terlihat dari samping. Dialog merupakan teks sampai pengguna memberi rekaman. Tidak ada TTS atau lip-sync.
- Untuk episode dengan editorial.json, ikuti docs/editorial-workbench.md. Tautkan hook, eskalasi dan payoff ke frame/aksi yang dapat diperiksa; sertakan bukti dan konteks saat memakai learn. Catatan yang belum diverifikasi bukan pelajaran untuk episode lain.
- Untuk duduk, tidur, dan jongkok, pakai preset sendi dan mark furnitur yang dibahas di docs/movement-library.md. Lihat tumpuan saat awal, puncak, akhir, dan cut.
- Lihat `schemas/` dan `docs/authoring.md` untuk yang benar-benar dirender. Buat preview, periksa frame sebelum/saat/sesudah aksi, dan putar hasil decode. Lalu lintas kamera, tatapan, gerak, skala kaki/lantai, keterbacaan caption, dan estetika tetap penilaian editor.
- `plan → review → stills/--proxy → revisi → approve → render → validate --decode`. Approval harus mencatat reviewer/sidik yang benar, tidak boleh menyatakan user menyetujui jika tidak. Jaga file sumber dan asset di episode itu. Jangan sertakan video rujukan, merek, tulisan, pemeran, musik atau dialog rujukan dalam karya baru.

- Jika memilih palet Rimba, posisikan cahaya lokal, geografi rumah panggung, pintu, undakan, dan pijakan kaki di dunia yang sama, lalu cek angle luar/dalam. Lihat docs/rimba-style.md. Hindari menyalin cerita/teks/watermark/rekaman sumber.
