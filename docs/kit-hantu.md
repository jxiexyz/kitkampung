# Kit hantu: wajah, siluet, gerak

Hantu adalah pemeran episode, tidak aktif secara otomatis. Gunakan untuk membantu cerita: penonton bisa paham keberadaan dan arah gerak dari jauh, baru membaca wajah saat wajah itu mengubah arti adegan. Wajah mengandalkan kelopak, rongga, sisi rahang, dan bagian yang ditutupi. Warna kain atau mata boleh berbeda; mata bukan sumber cahaya. Tidak ada darah, kilatan, filter grain, atau suara yang dibuat otomatis.

## Buat hantu baru tanpa membuka renderer

Di root kit:

    python3 main.py init --episode penjaga_sumur
    cp templates/ghost.example.json episodes/penjaga_sumur/ghost.json
    python3 main.py ghost --episode penjaga_sumur --palette rimba_night
    python3 main.py ghost --episode penjaga_sumur --palette rimba_night --apply
    python3 main.py design --episode penjaga_sumur --character penjaga_sumur --palette rimba_day

Edit blueprint sebelum mengimpor. `ghost` tanpa `--apply` memeriksa blueprint dan menulis fragmen cast serta lembar desain di `build/ghost/`; `--apply` hanya menambah ID baru ke `cast.json`. Tidak pernah mengganti tokoh yang sudah ada. Untuk revisi, hasilkan fragmen tanpa `--apply`, bandingkan, lalu ubah record yang dimaksud secara eksplisit dan jalankan `plan` ulang. Setting render bersumber dari record cast hasil impor, bukan dari blueprint yang belum diimpor. `design` membaca cast aktual; lembar dengan empat sudut dan empat ekspresi dirender oleh runtime video yang sama. Buat satu lembar untuk palet adegan, bukan hanya pencahayaan terang.

### Pilih bentuk, lalu buat identitas

| Kontrol blueprint | Nilai yang dirender |
| --- | --- |
| `role`, `name`, `id` | Peran tertulis untuk mengarahkan reveal; ID dipanggil di dalam shot. Nama dan peran tidak dibakar ke film. |
| `preset` | `pocong`: kain kafan kusam/warna sendiri, simpul kepala, badan terbungkus dan kaki rapat. `rambut_panjang`: massa rambut yang menutup pipi, lengan yang menyambung ke kain, dan hem tipis yang ikut bergerak. |
| `height`, `build` | Tinggi 1,05–2,10 m; lebar 0,70–1,20 relatif bentuk. Hasil dibandingkan pada kamera/mark bermeter sama; tinggi tidak termasuk lift. |
| `face.eyes` | `sunken` (iris kusam di dalam rongga), `milky` (mata tanpa pupil terang), `veiled` (garis redup di bawah kelopak). |
| `face.brows`, `face.jaw`, `face.mouth` | `level/pinched/absent`; `oval/angular/long`; `sealed/hollow/downturned`. Bukaan mulut kecil ekspresif, bukan sinkron dialog. Lebar rahang terlihat jelas dari depan; profil mempertahankan satu bidang wajah dan bentuk dagu yang masuk akal. |
| `face.cover`, `face.hollows` | `open/half/narrow`; kedalaman warna rongga 0,20–0,85. Penutup bisa menyisakan satu mata. Kombinasi yang tertutup sengaja membatasi keterbacaan ekspresi. |
| `colors` | `skin` = bidang muka; `shirt` = kain utama; `bottom` = sisi gelap kain; `hair_color` = rambut/tepi; `accent` = warna mata jika tampak. Semua hex RGB. Pilih warna redup dan cek konteks malam/siang, bukan menyalakan mata atau menaikkan exposure global. |
| `motion`, `lift_m` | `still` menjaga XZ dan tidak menerima lift; `hop` hanya untuk kain terikat, puncak 0,08–0,23 m; `drift` hanya untuk kain panjang, jarak dasar dari tanah 0,10–0,42 m dan napas naik-turun kecil. |

Skema: `schemas/ghost.schema.json` untuk blueprint; hasil jadi `rig: "apparition"` di `schemas/cast.schema.json`. Tidak ada hubungan ke gender, NPC manusia, atau jenis kamera tertentu. Jangan menambah field yang tidak tercantum; kontrol artistik yang didukung memang dipakai runtime.

## Letakkan di shot, jangan tempel di layar

`heading` adalah arah badan dunia yang sama dari sudut depan, profil dan belakang. `face` tetap ditulis sebagai petunjuk konsisten pada setiap key, bukan rotasi kepala; kamera dan heading menentukan sisi yang terlihat. Ganti sudut dengan kamera nyata. Pada `acting`, gunakan `idle` atau `look` ketika menetap, `haunt` selama bergerak, dan ekspresi `still`, `sorrow`, `menace`, atau `hushed` bila wajah terlihat. Pergantian ekspresi memerlukan setidaknya 0,32 s.

Bagian dari `shot.actors` untuk satu lompatan:

    {
      "id": "penunggu_balok",
      "heading": 170,
      "path": [
        {"t": 0, "at": [0.18, 10.90]},
        {"t": 0.45, "at": [0.18, 10.90]},
        {"t": 1.00, "at": [0.20, 10.55], "ease": "smooth"},
        {"t": 1.60, "at": [0.20, 10.55]}
      ],
      "acting": [
        {"t": 0, "act": "idle", "face": "front", "expression": "still"},
        {"t": 0.45, "act": "haunt", "face": "front", "expression": "menace"},
        {"t": 1.05, "act": "idle", "face": "front", "expression": "menace"}
      ]
    }

- **Pocong:** satu segmen pindah dengan `ease: "smooth"` menjadi satu lompatan. Tahan XZ sebelum lepas dan setelah menyentuh; satu lompatan 0,30–0,76 s, jarak 0,065–0,56 m, maks 1,15 m/s, di bidang rata. Sisakan 0,24 s sebelum penerbangan pertama, 0,26 s sesudah yang terakhir, serta 0,34 s antara dua lompatan. Jangan beri step kaki manusia atau memaksa melewati undakan.
- **Melayang:** path bermeter yang sama, mulus, minimal 0,24 s per gerakan dan maks 0,72 m/s; bayang tanah kecil mengisyaratkan jarak. Kain bergerak dari pangkal yang tersambung, bukan potongan terbang. Tidak perlu membuat semua hantu melayang; ganti ke `still` bila hanya menunggu.
- **Wajah seram:** siapkan geografi dengan wide atau medium dahulu; perlihatkan badan/jejak gerak sebelum menahan close yang memuat tatapan. Pakai penutup dan bidang bayangan, bukan selalu mata menyala, kamera goyang, atau saturasi merah. Setelah reveal, beri reaksi atau kembalikan penonton ke tempat awal.
- **Cek:** inspeksi ekspresi pada frame saat figur menghadap kamera. Cek puncak dan pendaratan, profil yang hanya punya satu mata terlihat, dan bagian belakang yang tidak pernah mengecat muka. Tonton versi decode untuk memastikan kain, warna, geografi dan skala; review bukan penilai otomatis tingkat seram.

Dukungan kamera: manual, target `direction` dan zoom optik head/chest mengikuti jangkar ghost aktual. Tubuh diurutkan dengan latar/prop dan pintu, bukan overlay di depan semua geometri. Batas sekarang: ilustrasi 2.5D dengan empat orientasi dan peralihan sudut diskret, dua bentuk tubuh; bukan mesh 3D, kepala bebas, simulasi fisika kain, jalan manusia, lipsync hantu, atau POV dari mata hantu. Shot sebelumnya yang tanpa hantu tidak berubah. VO jika dibutuhkan tetap direkam/impor di luar kit.

## Contoh utuh: Batas Pelita

    python3 main.py init --episode batas_pelita
    python3 -m examples.ghost_story --episode batas_pelita
    python3 main.py npc --episode batas_pelita --apply
    python3 main.py ghost --episode batas_pelita --apply
    python3 main.py plan --episode batas_pelita
    python3 main.py review --episode batas_pelita
    python3 main.py render --episode batas_pelita --proxy

Tonton proxy dan pakai alur `approve → render → validate --decode` untuk master 1080×1920. Lembar pembanding `rimba_day` / `rimba_night` tidak mengubah setting episode. Contoh orisinal senyap, bukan video yang diwajibkan sebagai template cerita.


Untuk produksi cerita bergate, ikuti [staging hantu samar dan reveal](hantu-samar-dan-reveal.md).
Blueprint ini memilih desain dan gerak; bukan alasan untuk menampilkan wajah pada awal film.
