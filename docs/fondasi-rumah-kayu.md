# Fondasi rumah kayu, halaman, dan orang masuk

Pakai **silau kecil, bentuk besar yang jelas, dan tempat yang punya fungsi**. Kalau
yang perlu terlihat cuma jalan menuju sebuah rumah, cukup satu persil, satu tanda
masuk, satu sumber cahaya, dan satu-dua benda yang benar-benar berguna. Jangan
menambah tekstur bintik, papan warna-warni, atau perabot untuk menutupi arah yang
tidak terbaca. Versi baru ini opt-in; fasad lama, rumah panggung, dan bilik tidak
diubah menjadi kayu secara otomatis.

## Rakit set, bukan backdrop

1. Di `worlds.json`, buat `kind: "timber_house"`. `at` dan `yaw` menentukan satu
   orientasi ruang (depan di **−Z lokal**). `dimensions: [lebar, dalam, tinggi dinding]`,
   `elevation`, `porch`, dan `stairs: {width,run,steps}` diukur dalam meter.
   Pilih ukuran pintu berdasarkan orang yang akan lewat, bukan crop kamera.
2. `timber` mengatur `door` (open/closed), `door_width`, `door_height`,
   `windows` (side/center/width/sill/height/state), `wall_direction` (vertical atau
   horizontal), `floor_direction` (along atau across), `board_width`,
   `board_strength`, dan `trim`. Warna besar `wall` dan `roof` tetap pada objek.
   Ambang, plank, balok, tiang, wajah samping, lubang pintu/jendela dan bayangan
   setempat dibuat dalam koordinat ruang yang sama. Bukaan samping bisa
   `shuttered` tanpa menampilkan pepohonan dari luar.
3. Untuk halaman opsional, tambah `yard: {building, sections, earth, trail}`.
   Setiap section punya `distance` dari **bawah anak tangga, menjauh ke depan**,
   `half_width` jalur, `crown` tinggi jalur, `verge` tinggi bahu kiri, dan
   `wing` lebar bahu. Bahu kanan sedikit lebih landai. `offset` opsional
   menggeser pusat jalur agar bisa belok; penampang pertama wajib 0. Section pertama berjarak 0
   dan tingginya 0, section terakhir juga kedua tingginya 0 agar menyatu ke bumi.
   Simpan 3–8 penampang. Selisih ketinggian dibatasi 0,22 m/m sepanjang jalur dan
   lebarnya tidak boleh melompat. Orang, kaki, benda terendah, dan batang mengikuti
   titik yang sama dengan permukaan yang digambar. Jangan melapisi halaman ini
   dengan `paths`, `fields`, atau `ground` lain yang mengirisnya.
4. Benda yang masuk akal lebih berguna dari dekorasi massal: misalnya tempayan
   di luar, bangku untuk melepas sepatu, dan palang jika fungsi besi diperlukan.
   Tetap kosongkan jalur, mulut tangga, dan pintu. `dressing` untuk rumah/ruang/teras
   tetap opsional dan memahami rumah kayu. Kit tidak menebak tingkat ekonomi,
   geografi, atau benda cerita dari kata “rumah”.

Contoh objek (pada satu set, tanpa Episode Danu):
```json
{
  "id": "rumah_kayu", "kind": "timber_house", "at": [0, 13], "yaw": -12,
  "dimensions": [4.6, 3.8, 2.45], "elevation": 0.58, "porch": 1.05,
  "stairs": {"width": 1.34, "run": 1.28, "steps": 4},
  "wall": "#9d7356", "roof": "#494447",
  "timber": {"door": "open", "door_width": 1.14, "door_height": 2.10,
    "wall_direction": "horizontal", "floor_direction": "along",
    "board_width": 0.24, "board_strength": 0.56, "trim": "#71503d",
    "windows": [
      {"side": "right", "center": 0.25, "width": 0.98, "sill": 0.89,
       "height": 0.86, "state": "open"}
    ]}
}
```

## Cahaya harus punya dudukan

Untuk sebuah `practical`, pakai `mount: {building, side, center, height, face}`,
dengan `face: "inside"` atau `"outside"`. `center` diukur sepanjang dinding dan
`height` dari lantai papan, bukan dari muka tanah jalan. Pertahankan `at` (isi
dengan pusat rumah) dan `height` umum untuk bentuk schema practical lama; saat
ada mount, **hanya mount menentukan lokasi model, bracket, glow, dan bidikan**.
Jika lampu dimaksudkan terlihat dari pintu, cari geometri kamera yang memang
punya garis pandang kepadanya. Backplate tidak boleh menabrak balok/sudut/lubang.
`intensity` dan `radius` mengatur cahaya hangat yang terbatas pada sisi dinding
dan lantai yang benar; pagi lampu bisa tetap terlihat tanpa glow. Bukaan yang
terbuka memberi cahaya lunak setempat ke papan lantai; bukan lampu tambahan yang
muncul di potongan gambar.

## Kedatangan harus terlihat sebelum potongan

- Mulai cukup lebar agar penonton membaca sumber cahaya, jalan dan pintu.
- Gunakan status `contact: "terrain"` untuk gerak melewati tangga/papan; jalur
  berjalan memasuki lebar anak tangga, bukan memotong ke sisi panggung.
- Baru potong setelah penonton sempat melihat minimal satu bagian gerak dan
  orientasinya. Ulangi koordinat akhir di frame awal reverse; jangan menukar
  `heading` atau mengganti pelita untuk memudahkan framing. Potong boleh
  sengaja melompati waktu dengan konteks yang jelas.
- Untuk pintu masuk langsung tanpa elipsis, opt-in di `treatment.json`:
  `"entrances": [{"actor":"danu","building":"rumah_ulin","shot":"jalan_pulang",
  "next":"pelita_ambang","arrival":"porch","practical":"pelita_serambi"}]`.
  Gunakan `arrival: "room"` jika harus lewat pintu di shot sebelum cut.
  `plan` memeriksa dua shot berurutan di set sama, posisi kaki/mark antar-cut,
  pendekatan dari tanah, setidaknya dua sampel tubuh dan kaki in-frame di jalur
  dan di masukannya, serta lampu terpasang sudah in-frame sejak frame awal
  (jika nama practical dicantumkan). Ini bukan pengganti playback; periksa
  apakah objek depan, actor lain, atau crop menutupi bukti secara visual.

## Jalankan dan cek di ukuran HP

```sh
python main.py init --episode beranda_coba
python -m examples.timber_story --episode beranda_coba
python main.py plan --episode beranda_coba
python main.py review --episode beranda_coba
python main.py storyboard --episode beranda_coba
python main.py render --episode beranda_coba --proxy
# Review shot, bukan hanya status CLI. Ini contoh identitas peninjau, bukan izin Raihan.
python main.py approve --episode beranda_coba --by "reviewer aktual" --note "Cek video proxy: jalan, ambang, dan lampu terbaca."
python main.py render --episode beranda_coba
python main.py validate --episode beranda_coba --decode
```

Untuk contoh yang benar-benar berbeda, buat episode lain dan jalankan
`examples.timber_story --day`: rumah diputar, papan dinding tegak, lantai
melintang, tinggi dan jumlah tangga berubah, penampang tanah beda. Opsi
`--baseline` hanya untuk pembanding rumah panggung lama pada kamera/aktor sama.
Tidak ada title, VO, AI scenery, atau upload di workflow ini.

**Batas nyata:** ini proyeksi dan komposit ilustrasi CPU, bukan ray tracer
atau CAD. Bayangan kontak/aperture wash hanya bentuk sederhana, bukan
pantulan fisik global atau simulasi cahaya berulang. Daun pintu berengsel, jalur orang, dan material tanah tersedia via [modul tanah/pintu](tanah-dan-pintu.md). Belum ada lorong bersiku banyak ruang, cutaway struktural, atau
z-buffer penuh untuk objek bebas menyilang di depan balok; tes occlusion dan
arah badan di frame nyata, terutama pada sudut dekat dan tangga. Cahaya
yang menempel pada prop bergerak bukan bagian dari modul mount dinding ini.
