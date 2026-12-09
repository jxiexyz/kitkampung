# Rumah bilik yang bisa dipakai adegan

Gunakan **`kind: "bilik_house"`** untuk rumah panggung dengan dinding anyaman bambu, bukan fasad kayu yang ditempeli motif. Rumah ini punya empat dinding opak, rangka kayu, kolong, lantai, teras, penyangga tangga, serta ambang yang berasal dari ukuran fisik yang sama dengan pijakan tokoh. `stilt_house` lama tidak berubah. Contoh ini merupakan ilustrasi bilik, bukan klaim rekonstruksi teknik anyaman daerah tertentu.

## Buat rumah di `worlds.json`

Masukkan objek ini di `objects` pada world yang dipakai shot luar **dan** dalam:

```json
{
  "id": "rumah_bilik",
  "kind": "bilik_house",
  "at": [0, 13],
  "dimensions": [4.8, 4.18, 2.4],
  "elevation": 0.72,
  "porch": 1.12,
  "yaw": 0,
  "stairs": {"width": 1.25, "run": 1.46, "steps": 4},
  "wall": "#af986b",
  "roof": "#625046",
  "bilik": {
    "pitch": 0.077,
    "door": "open",
    "windows": [
      {"side": "right", "center": 0.28, "width": 0.86, "height": 0.79, "sill": 0.93},
      {"side": "back", "center": -1.19, "width": 0.82, "height": 0.68, "sill": 1.01, "state": "shuttered"}
    ],
    "light_seep": 0.34
  }
}
```

- Ukuran, jarak, dan `pitch` diukur dalam meter. `dimensions` adalah lebar, dalam, tinggi dinding. Pintu berada di tengah sisi depan (sisi tangga dan teras). Rumah tetap berputar sebagai satu set dengan `yaw`, termasuk permukaan tumpuan dan bukaan.
- `pitch` adalah jarak satu petak anyaman, 0,035–0,12 m (default 0,066). Asalnya menempel pada bidang dinding, bukan layar. Motif melebur menjadi warna permukaan jika terlalu kecil/serong untuk dibaca. Jangan memperbesar motif jauh di luar skala tubuh hanya untuk membuatnya terlihat di shot lebar: potong ke sudut yang lebih dekat jika tekstur punya fungsi cerita.
- `door` adalah `open` atau `closed` (default `open`). Daftar `windows` opsional, dengan sisi `front`, `right`, `back`, `left` dan keadaan `open` atau `shuttered` (default `open`). `center` adalah posisi mendatar lokal dari tengah dinding (sumbu x untuk depan/belakang, z untuk kiri/kanan); `sill` adalah tinggi dari lantai. Bukaan tidak boleh tumpang tindih atau menyentuh tiang sudut / balok atas. Jendela tidak menjadi jalur tokoh.
- Tinggi pelita dihitung dari lantai. Untuk satu kehangatan kecil, letakkan `practical` sungguhan di dalam dekat dinding, pakai palet `rimba_night`, kemudian naikkan `light_seep` sedikit bila berguna. Default nol. Yang terlihat dari luar hanya warna hangat pudar pada bagian anyaman dekat sumber, **bukan alpha transparan, bukan lubang, bukan siluet daun, bukan cahaya menyebar ke semua dinding**. Sumber jauh atau tidak menyala tidak menghasilkan efek. Ini pencahayaan ilustratif setempat, bukan simulasi optik kain.
- Letakkan sedikit isi sesuai fungsi. Gunakan `dressing` bila ingin tikar, gantungan kain, tampah atau tempayan tetap di pinggir. Dipan, kursi, atau benda yang disentuh tetap menjadi `objects` dengan posisi dan ID nyata. Pindahkan benda yang mengganggu lintasan atau siluet.
- Satu world mempertahankan satu keadaan pintu/jendela. Bukaan di sistem ini tidak beranimasi buka/tutup selama shot. Jangan mengaku pintunya membuka kalau hanya mengubah angle: gunakan cut terarah dengan keadaan dan kontinuitas yang jelas, atau kerjakan mekanisme interaktif terpisah. Render adalah 2.5D berlapis, bukan renderer ray-tracing; pantau hasil aktual jika banyak bangunan dan prop bertumpuk.

## Blocking dan review

Pakai `contact: "terrain"` pada jalur tokoh. Bawa marka kaki dekat garis tengah undakan/pintu, turunkan kecepatan saat menapak, lalu teruskan ke posisi dunia yang sama pada reverse di dalam. Jangan menggeser pemain supaya pas dengan label arah wajah.

`plan` memeriksa ukuran, koridor pintu, ruang kepala, jalur yang memotong dinding, dan kamera yang mencoba menembus rumah. Kamera boleh berpindah lewat bukaan yang benar dengan clearance atau lewat cut. `review` dan gambar preview perlu memastikan jejak kaki sesuai level, skala jendela masuk akal, anyaman tidak berkedip, dinding tertutup masih tertutup ketika ganti sudut, dan cahaya malam tidak memutihkan dinding.

```sh
python main.py init --episode bilik
python -m examples.bilik_story --episode bilik
python main.py plan --episode bilik
python main.py review --episode bilik
python main.py stills --episode bilik
python main.py render --episode bilik --proxy
python main.py approve --episode bilik --by "Nama reviewer" --note "Cek pijakan, bukaan dan dinding dari kedua sisi."
python main.py render --episode bilik
python main.py validate --episode bilik --decode
```

Contoh `Pelita di Dinding Bilik` memberi tampak luar sore dan malam, lintasan naik dan masuk, reverse malam dari dalam, dan interior pagi. Pakai world yang sama untuk menjaga tata ruang. Tidak perlu menyalin tokoh atau plot contoh.
