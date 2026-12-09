# Workbench cerita dan bukti visual

Fitur ini opsional. Episode lama tetap dapat direncanakan dan dirender seperti biasa. Episode baru tidak harus mirip dengan demo mana pun.

## Dari cerita kosong ke film

1. Jalankan **main.py init --episode nama_baru**, lalu tulis story.md dalam bahasa yang natural. Tegaskan tujuan tokoh, apa yang dipertaruhkan, pertanyaan yang membuat orang penasaran, dan gambar/kejadian yang menjawab pertanyaan. Gunakan cast.json, worlds.json dan treatment.json milik episode itu.
2. Tulis **editorial.json**. Isi goal, stakes, question, ending_image, dan tag yang sungguh sesuai. Untuk setiap beat tulis intent (informasi yang perlu muncul), change (apa yang berubah), dan because (ID beat sebab sebelumnya). Payoff menyebut answers yang merujuk ke hook, dan hubungan sebab harus sampai ke hook itu. Ini menguji struktur yang ditulis, bukan menjamin ceritanya bagus.
3. Setiap beat menyebut **evidence**: id shot, time lokal, lama objek/aksi harus tetap terbaca, jenis target dan ID. Pilih world untuk tempat, actor untuk gerak/ekspresi yang direncanakan, atau prop untuk benda. Actor bisa menuntut activity persis seperti pose yang dirender. Prop rakitan bisa membidik satu part, bukan menguji pusat seluruh alat. min_size ialah panjang sisi proyeksi terbesar sebagai fraksi dari tinggi frame, bukan ukuran fisik; tentukan berdasarkan detail yang sungguh harus terlihat. Gate memblokir bukti terlalu kecil, keluar safe frame, atau aksi yang tidak aktif. Caption yang berdekatan hanya warning agar editor tetap bisa memilih.
4. line.mode boleh silent (tanpa teks/waktu), narration, atau dialogue. Untuk yang bersuara, kutip baris yang memang ditulis di story.md, tandai start/end lokal, dan cocokkan waktu bukti dengan baris tersebut. Ini **timing yang diajukan penulis**, bukan analisis atau pembuatan rekaman. Rekaman luar tetap opsional di audio/; bila belum ada, preview tidak mengandung VO. Takarir berasal dari treatment, jadi dapat diperiksa/diatur terpisah.
5. Jalankan brief/plan, review, storyboard, lalu preview. Board membuat PNG aktual pada detik bukti; JSON mencatat target, waktu, titik proyeksi, ukuran, isu, dan checksum. Lihat frame serta playback sebelum setuju. Brief mengingatkan data yang belum ditulis; tidak mengarang naskah, dialog, rekaman, skor penonton, atau maksud artistik.
6. Revisi kamera, posisi, timing atau bentuk aset berdasarkan temuan. Edit berkas sumber mengubah sidik plan. Board/proxy dan approval lama tidak boleh menutupi revisi. Untuk episode editorial, approval butuh frame bukti dan file proxy dari revisi yang sama; jangan pakai nama pemilik untuk review internal.
7. Render master dan decode. Ini alat produksi lokal, bukan publikasi. Adegan 9:16, bukan salinan rekaman referensi.

    python main.py brief --episode nama_baru
    python main.py plan --episode nama_baru
    python main.py review --episode nama_baru
    python main.py storyboard --episode nama_baru
    python main.py render --episode nama_baru --proxy
    python main.py approve --episode nama_baru --by "Reviewer" --note "Tempat, tindakan dan petunjuk terbaca pada proxy."
    python main.py render --episode nama_baru
    python main.py validate --episode nama_baru --decode

### Bentuk evidence minimum

    {
      "shot": "layang",
      "time": 1.41,
      "hold": 0.34,
      "target": {"kind": "prop", "id": "rambu", "part": "layang"},
      "must_read": "Sudut kertas, ekor dan sambungan benang terbaca.",
      "min_size": 0.08
    }

Gunakan focus dan focus_part di treatment jika review framing umum juga harus membidik bagian itu. Cursor kamera memeriksa titik dan ukuran geometri; ia tidak memahami secara otomatis bahwa suatu tanda berarti bahaya atau bahwa aktor terdengar tulus. Bentuk bisa terhalang benda lain walau lolos proyeksi. Kesimpulan semantik, oklusi, arah gerak dan koreksi warna tetap keputusan reviewer manusia/agen yang benar-benar melihat hasil.

## Catat perbaikan untuk episode berikut

    python main.py learn --episode nama_baru --beat kertas --reviewer "Reviewer" --category framing --issue EVIDENCE_TOO_SMALL --problem "Benda yang menjawab hook terlalu kecil." --correction "Pertahankan wide, tambah insert dekat pada bukti." --reuse
    # Revisi sumber, plan ulang, review, storyboard ulang. Gunakan id note yang benar dari keluaran learn.
    python main.py learn --episode nama_baru --resolve ID_NOTE --reviewer "Reviewer" --verification "Bentuk dan benang terbaca pada frame terbaru."

- Catatan pertama menunjuk ke episode, beat, shot, part/actor/world, time dan sidik frame yang benar. Jika menyebut kode isu otomatis, kode harus benar-benar muncul pada frame yang diperiksa.
- Catatan **observed** tidak bisa diwariskan. **Verified** memerlukan revisi sumber, bukti gambar yang berubah dengan target yang sama dan lolos pengecekan, serta catatan nyata reviewer. Ini bukan sertifikasi pemilik dan bukan pembelajaran model otomatis.
- Brief episode lain memilih catatan terbatas yang diizinkan lewat --reuse, berstatus verified, masih merujuk file bukti/sumber yang segar, berbagi minimal satu tag, dan sejenis target (prop/aktor/tempat). Jangan pakai tag generik untuk memaksa kecocokan. Catatan muncul sebagai usulan bertaut ke episode/shot, bukan otomatis mengedit treatment. Catatan lokal ada di episodes/NAMA/feedback.json dan tidak dikemas ke dalam source kit.
- Pelajaran yang tidak relevan, tidak dibuktikan, kadaluarsa, tidak diizinkan dipakai ulang, dari episode yang sedang dibuat, atau bukti yang rusak akan diabaikan. Jangan mencatat feedback penonton yang tidak pernah diberikan.

## Rakit properti, set, dan penanda tokoh baru

- Di worlds.json, objek kind: authored memiliki at [x,z] dalam meter, anchor lokal [x,y,z], yaw, scale, dan lift opsional. Rakit parts per ID dari box (dua sudut rendah/tinggi), polygon (titik bidang), atau line (titik dan stroke). Semua bagian memiliki warna. Letakkan besaran dalam meter dan uji beberapa kamera; bentuk ditata pada lokasi yang sama, bukan ditambal sebagai overlay layar.
- Bagian bisa diberi pivot, axis (y untuk memutar di tanah, z untuk putaran pada bidang lokal x/y), dan turn (key detik episode, derajat, ease). Anchor untuk evidence ikut transformasi bagian. Kamera melihat props kustom yang sama dari cut berbeda. Sort bidang bekerja dalam rakitan, objek 2,5D tetap bisa membutuhkan staging ketika saling memotong.
- Di cast.json, parts lokal menerima polygon atau ellipse, anchor head/torso/hip/near_hand/far_hand dan daftar views opsional. Offset adalah pecahan tinggi badan terhadap titik layar yang diproyeksikan dari pose; +y ke bawah. Pakai untuk aksesori, bentuk saku atau benda kecil yang **sudah dibawa** tangan. Bagian menempel pada titik rig, bukan pembuat wajah baru, rig nonmanusia, sudut model 3D, atau pengambilan prop otomatis. Jenis aksi/struktur tubuh baru masih memerlukan kode dan tes.
- Pastikan benda yang disebut hadir pada frame, skala masuk akal, dan anggota badan benar-benar menumpu. Kit gerak yang terpisah dibundel; lihat [gerak harian](movement-library.md).

## Contoh verifikasi end-to-end

Contoh dalam examples/editorial_story.py mengisi episode yang baru dibuat dengan init, bukan mengganti episode yang sedang diedit. Mode draft sengaja membuat layang-layang payoff terlalu kecil; buat board dan catat isu dulu. Mode fix mengubah **hanya kamera shot insert**. Verifikasi catatan lalu buat episode terpisah lewat init + mode followup. Brief cerita lain yang serupa akan memperlihatkan pelajaran yang memenuhi syarat. Tidak perlu menyalin narasi, cast, properti atau blockingnya ke episode produksi.
