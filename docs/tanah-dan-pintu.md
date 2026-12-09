# Tanah kampung, daun pintu, dan gerak gagang

Ini bagian fondasi KitKampung, **bukan efek yang otomatis dipasang di setiap cerita**.
Episode lama tetap mengecat dengan warna tanah asal dan pintu lama. Gunakan fitur
ini jika pijakan, masuknya tokoh, atau keadaan pintu punya arti dalam adegan.

## Tanah cokelat, tidak burik

Di objek lokasi `worlds.json`:
```json
"earth_material": {
  "color": "#9d754f", "damp": 0.16, "contrast": 0.68, "scale": 1.10, "seed": 226
}
```
- `color` ialah warna dasar tanah, bukan grade kamera. Bawaan cokelat hangat.
  Bekerja pada bidang tanah dan `yard` yang sudah ada, bukan langit, interior,
  sawah/air, tanaman, atau blok warna buatan sendiri. Gunakan `yard` kalau
  karakter harus menapak pada permukaan berkontur.
- `damp` 0–1 meredupkan tanah basah secara ilustratif; tidak menambah pantulan
  film, hujan, atau efek partikel. Warna senja/malam dari preset masih berlaku.
- `scale` 0,65–2,5 mengatur ukuran variasi dalam meter; nilai lebih besar
  memberi perubahan lebih luas. `contrast` 0–0,85 mengatur besarnya variasi.
  `contrast: 0` mempertahankan warna material, tanpa pola. `seed` memilih tata
  pola yang stabil: jangan mengganti per cut. Kerjakan bentuk dulu, jangan
  menaikkan kontras atau membuat pola halus untuk mengisi layar.
- **Tekan detail** di latar jauh. Pola berada di X/Z tanah dan mengikuti
  proyeksi segitiga halaman; bukan grain atau layer transparan yang menempel ke HP.

## Pintu rumah harus punya daun, engsel, dan gagang

Pada objek `timber_house`, di dalam `timber`:
```json
"door": "open",
"door_width": 1.20,
"door_height": 2.12,
"hinge": {
  "side": "left", "swing": "inward", "initial": 0,
  "handle_height": 1.087, "color": "#936944"
}
```
`door: "open"` adalah **bukaan arsitekturnya**, bukan keadaan daun berengsel;
`hinge.initial` menentukan sudut daun pada frame pertama (0 tertutup).
Abaikan `door` bila Anda memakai `hinge` atau biarkan nilainya `"open"`.
`side` dilihat dari luar (kiri/kanan), `swing` ke dalam/luar, sudut 0–98°.
Gunakan meter dari lantai yang sama untuk tinggi gagang. Pintu rana tertutup
lama masih tersedia tanpa `hinge`, tetapi tidak bergerak.

Pastikan jarak gagang dari tepi set dan tiang teras. Cek dua sudutnya: dari
luar daun harus menutup bukaan, dari dalam daun yang sudah terbuka tidak
boleh kembali menempel ke rangka. Kit ini memakai panel volume, bukan overlay
bergeser. Daun pintu tertutup juga mengurangi masuknya cahaya dari pintu
(tidak memadamkan cahaya dari jendela lain).

## Tangan menggerakkan pintu, bukan berpura-pura

Aktor harus memakai rig `illustrated`, `contact: "terrain"`, dan memiliki
`heading` dunia. Tulis geraknya dahulu: mendekat, berhenti di sisi gagang,
menjangkau, dorong/tarik sambil mengikuti busur, lepas, baru maju ketika
jalurnya longgar. Cek arah tubuh; jangan menoleh 180° untuk mengejar sudut kamera.

Di `treatment.json`:
```json
"doors": [{
  "world": "beranda_ulin", "building": "rumah_ulin",
  "actions": [{
    "start": {"shot":"buka","t":0.7},
    "end": {"shot":"buka","t":2.8666666666666667},
    "angle": 78,
    "by": {"actor":"danu", "hand":"left", "face":"outside"}
  }]
}]
```
- Gunakan angka frame lokal yang sungguh dirender (contoh 21/30, 86/30),
  bukan timestamp setelah shot habis. Referensi dapat melewati cut, tetapi
  tidak melewati lokasi lain, dan operator tetap hadir selama memegang.
- `by.face` memilih sisi fisik gagang saat daun tertutup; `by.hand` adalah
  tangan aktor, bukan sisi gambar. Kit mengarahkan lengan menggenggam ujung
  gagang, menekannya sedikit, mengikuti daun, lalu melepas dengan transisi.
  Gunakan path aktor untuk pijakan dan gerak pinggul sendiri.
- Untuk menutup, tulis action berikut dengan `angle: 0` dan penempatan aktor
  yang memang dapat meraih dari sisi tersebut. Untuk gerakan yang memang
  tanpa operator manusia (misalnya ada penyebab offscreen), hilangkan `by`:
  tetap tulis timing, arah, dan alasan. Jangan melakukan itu untuk adegan
  yang seharusnya memperlihatkan tangan membuka pintu.
- `plan` memblokir daun yang ditembus kaki/badan, kamera beririsan dengan
  daun, operator tidak hadir, tangan dobel dengan prop, pose di luar jangkauan,
  lengan menembus daun, dan waktu aksi tidak valid. Tinjau 3 hal di playback:
  jari/pegangan terbaca dari sudut itu, badan tidak tertutup tanpa sengaja,
  dan ide ceritanya tetap dipahami tanpa label.

## Uji dari CLI

```sh
python main.py init --episode beranda_pintu
python -m examples.door_story --episode beranda_pintu
python main.py plan --episode beranda_pintu
python main.py review --episode beranda_pintu
python main.py storyboard --episode beranda_pintu
python main.py render --episode beranda_pintu --proxy
# Review proxy 9:16 terlebih dahulu, baru tandatangani rencana yang sama.
python main.py approve --episode beranda_pintu --by "Nama peninjau aktual" --note "Pegangan, daun, pijakan, dan sudut kamera sudah dilihat."
python main.py render --episode beranda_pintu
python main.py validate --episode beranda_pintu --decode
```
Buat episode baru dan pakai `--day` untuk konfigurasi lain: engsel kanan,
bukanya keluar, menutup ke rangka, tanah lebih lembap. Ini uji satu shot;
gunakan `stills` alih-alih `storyboard` untuk proof siang yang tidak punya
brief editorial. Kedua video tanpa VO/sintesis dan tanpa title bawaan.

**Batas:** saat ini satu daun di bukaan depan per rumah kayu (bukan pintu
geser/dua daun/jendela otomatis/pintu custom di rumah bilik). Ini ilustrasi
berperspektif dengan IK pergelangan dan radius tabrakan, bukan simulasi dinamika,
grip jari, seluruh tulang, pintu mengunci, bayangan optis penuh, atau z-buffer
universal. Pintu tidak memindahkan aktor dengan sendirinya. Periksa di render
sudut ekstrem, dan jangan pasang jalur kamera yang menembus daun bergerak.
