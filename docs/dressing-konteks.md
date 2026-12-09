# Latar yang hidup tanpa penuh barang

Mulai dari **tempat dan pemakaian ruang**, bukan dari banyaknya barang. Pilih 2–4 detail yang menjawab “ruang ini dipakai untuk apa?” atau “apa yang wajar tumbuh/jatuh di sini?”. Benda yang harus dimainkan tokoh, dipindah, dipakai duduk atau menjadi petunjuk penting tetap dibuat sebagai `objects` yang punya ID, tumpuan, dan blocking. `dressing` menjaga suasana dan lapisan; ia bukan properti interaktif.

| Konteks | Pilihan terukur | Contoh |
|---|---|---|
| Ruang dalam `room` | `living`, `work`, atau `sleep`; pilih finish | Di ruang tamu sederhana: tikar, keranjang, gantungan kain. Tempat kerja: rak wadah, bukan pajangan acak. Ruang yang lebih rapi/mewah: tikar bertepi jahit, penyimpanan berpanel, satu bingkai. |
| Teras `porch` | `use: "entry"`; pilih finish | Tempayan dan tampah, pot dan tampah, atau pot berglasir dan kisi. Seluruh lebar undakan dan akses pintu tetap bebas. |
| Hutan `forest` | `bamboo`, `humid`, atau `dry` | Bambu: serasah panjang, pakis, batu lumut. Lembap: pakis, kayu lapuk, batu lumut. Kering: serasah kering, kayu lapuk, batu tanpa lumut. Jangan menaruhnya di sawah atau tengah jalan. |

`modest`, `ordinary` dan `refined` adalah arahan material/kerapian, **bukan** kode siapa miskin/kaya, tertib/kotor atau baik/buruk. Semua kelas sama-sama bisa memakai tikar, keranjang, benda warisan atau rumah yang terawat. Tentukan pilihan berdasarkan cerita. Kit tidak menebak kekayaan dari teks, wajah, daerah atau pakaian.

## Tulis di `worlds.json`

Tambahkan `dressing` pada satu world; jangan mengulang dekorasi per shot. Contoh: world sudah punya `stilt_house` ber-ID `rumah_papan` dan pohon dekat titik hutan. Kelompok ruangan dan teras diikat ke rumah yang sama tetapi punya permukaan dan aturan masing-masing.

```json
{
  "dressing": [
    {
      "id": "ruang_tamu",
      "context": "room",
      "building": "rumah_papan",
      "use": "living",
      "finish": "modest",
      "reason": "Orang duduk di tikar; kain dan barang sehari-hari tetap di tepi."
    },
    {
      "id": "di_ambang",
      "context": "porch",
      "building": "rumah_papan",
      "use": "entry",
      "finish": "ordinary",
      "reason": "Teras habis disapu, pot dan tampah dikembalikan ke sisi.",
      "items": [
        {"kind": "porch_plant", "offset": [0.08, 0]},
        {"kind": "reed_tray"}
      ]
    },
    {
      "id": "tepi_bambu",
      "context": "forest",
      "habitat": "bamboo",
      "at": [0.18, 8.18],
      "yaw": 0,
      "reason": "Pakis dan batu lembap berada di sisi jalur yang terlindung rumpun bambu."
    }
  ]
}
```

Ini fragmen, bukan seluruh schema film. Gunakan `configs/dressing-presets.json` untuk kombinasi bawaan yang benar-benar dirender. Jika tidak ada `items`, dipakai daftar bawaan yang cocok. Jika ada `items`, daftar ini **mengganti**, bukan menambah. Pilih 2–4 jenis unik yang cocok dengan konteks. Art boks/rak/peti, kain, anyaman, tanaman, batu, log dan serasah adalah geometri asli dalam kit, menyesuaikan palet shot tanpa mengubah warna karakter/cahaya. Tidak ada tekstur atau video eksternal.

- Room: `woven_mat`, `bound_mat`, `reed_basket`, `low_shelf`, `paneled_chest`, `cloth_peg`, `vessel_shelf`, `glazed_shelf`, `picture_rail`.
- Porch: `water_jar`, `reed_tray`, `porch_plant`, `glazed_planter`, `slat_screen`.
- Forest: lihat habitat yang diterima di `kampung/dressing.py` (`FOREST`). Aset hutan tidak bisa dipanggil sebagai furnitur tanpa dibuat sendiri.
- `offset: [x,z]` adalah koreksi **meter lokal** dari slot pilihan. Untuk rumah, koordinatnya mengikuti putaran `stilt_house`; untuk hutan mengikuti `yaw` grup. Dudukan dinding hanya boleh digeser pada sumbu x dinding, tidak dilepas dari dinding. Satu grup room dan satu porch per bangunan. Hutan butuh pohon/bambu yang nyata dekat anchor.
- Pada rumah yang sempit atau teras pendek, preset bisa gagal memang karena tidak muat. Pilih dua benda yang layak atau atur ulang layout; jangan paksa furnitur menembus konstruksi. `house` adalah fasad luar lama, bukan ruangan; untuk unsur dalam gunakan `stilt_house`. Untuk level/fasad lain, susun geometri memakai `objects`.
- Jika benda ditunjuk, disentuh atau dianggap bukti cerita, buat prop `objects` dengan ID dan bagian yang dibidik. Dekor tidak menjadi target pose/interaksi, tidak menyalakan lampu, dan tidak punya simulasi gerak sendiri.

## Review seperti editor

1. `main.py plan` memeriksa konteks, tumpuan, dinding/pintu, ukuran, benturan benda, jalur langkah dan kamera. Ambang/tangga punya koridor bebas. Pemeriksaan memakai dimensi/proyeksi konservatif, bukan collision mesh fisik lengkap.
2. `main.py review` mencatat daftar akhir dengan ID, posisi meter, alasan penulis dan fungsi benda di `build/review.json`. Shot dengan benda besar di depan wajah fokus atau area caption memperoleh peringatan geometris jika berulang. Peringatan belum tentu kesalahan artistik: putar preview. Kemunculan detail dari luar rumah dibatasi pada bukaan pintu yang benar; dinding belakang tidak tembus.
3. `main.py stills` atau `render --proxy`: cek detail berpijak dan tidak muncul/hilang karena cut; sisakan ruangan bernapas; cek pintu/anak tangga, alur kaki, wajah, dan keterbacaan caption. Niat/konteks dan kontras tetap perlu penilaian manusia.
4. `approve → render → validate --decode`. Menambah atau mengubah dressing pada `worlds.json` membuat plan lama kedaluwarsa. Tidak menambah dressing berarti menggunakan hasil lama tanpa perubahan.

Contoh yang dapat diulang dari checkout:

```sh
python main.py init --episode konteks
python -m examples.dressing_story --episode konteks
python main.py plan --episode konteks
python main.py review --episode konteks
python main.py stills --episode konteks
python main.py render --episode konteks --proxy
python main.py approve --episode konteks --by "Nama reviewer" --note "Sudah periksa detail latar, jalur, dan caption pada preview."
python main.py render --episode konteks
python main.py validate --episode konteks --decode
```

Buat episode kontrol baru, panggil author dengan `--baseline`; adegan/kamera/waktu sama persis tetapi lapisan dressing ditiadakan. Contoh menguji teras, tiga pilihan ruang, dan hutan bambu. Pilihan hutan lain ada pada pengujian. Kit tidak mencoba mendekorasi ruang hanya dari kata “rumah” atau memenuhi semua sudut sekaligus.
