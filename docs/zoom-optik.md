# Zoom halus dari jauh ke dekat

Pakai bila pergeseran perhatian **dalam satu shot** berguna: penonton sempat mengenali pelataran, kemudian membaca ekspresi atau detail benda. Contoh ini menahan tempat sekitar 1,3 detik, memperbesar lensa selama 5,8 detik, lalu menahan hasil dekat sekitar 1,8 detik. Tidak ada potongan tersembunyi, crop dari gambar jadi, upscale, atau getar kamera.

## Tulis pada satu shot di `treatment.json`

Di bawah ini fragmen shot, bukan pengganti field normal (aktor, world, durasi, dan lain-lain).

```json
{
  "camera": [{
    "t": 0,
    "eye": [0.16, 1.62, 3.57],
    "look": [-0.53, 1.55, 8.01],
    "lens": 0.385,
    "anchor": 0.42
  }],
  "zoom": {
    "start": 1.28,
    "end": 7.08,
    "to_lens": 2.98,
    "screen": [0.50, 0.38],
    "target": {"kind": "actor", "id": "raka", "anchor": "head"}
  }
}
```

- `camera` menyimpan satu key tripod; `eye` tetap. `look` adalah arah dasar yang wajar dari setup awal. Lensa awal tetap field `camera[0].lens`; `zoom.to_lens` adalah lensa akhir dan bukan persentase crop, milimeter, atau zoom editor video.
- `start/end` dihitung dalam detik shot. Sebelum mulai dan sesudah selesai, lensa menahan nilai masing-masing. Transisi memakai kurva quintic pada log lensa agar tidak ada bantingan percepatan di ujung. Batas rasio 1,10×–8× dan minimal .40 detik. Untuk zoom panjang yang terasa tenang, beri waktu beberapa detik dan sisakan hold.
- `screen: [x,y]` adalah posisi target di frame 0–1; contoh `[.50,.38]` menempatkan kepala dekat tengah atas. Jika dihilangkan, posisinya `[.50,camera[0].anchor]`. **Posisi target bukan jaminan seluruh badan atau benda masuk frame**. Tentukan bagian yang penting saat lensa paling besar, dan periksa komposisinya.
- Target aktor memakai ID illustrated pada shot yang sama; pilih `anchor: "head"` (bawaan) atau `"chest"`. Arah bidik mengikuti sendi yang dirender, dengan sedikit peredam gerak cepat. Angka posisi tidak mengubah reka gerak, arah tatapan, atau kontak kaki.
- Contoh target benda: `{"kind":"prop","id":"peti","part":"kunci"}` jika `peti` adalah objek `authored` dengan part `kunci`. Tanpa part, pilih anchor objek. Pelita mengikuti pusat lampu dan lonceng mengikuti posisi lonceng. Tidak perlu membuat ID tambahan untuk tiap posisi kamera.
- **Zoom bukan dolly.** Zoom mengubah sudut pandang lensa dari tempat yang sama, jadi tidak menghasilkan pergeseran parallax seperti kamera yang berpindah. Untuk mendekat secara fisik atau keluar dari halangan, pakai beberapa key `camera.eye/look/lens` biasa pada shot tanpa `zoom`. Keduanya sama-sama memakai proyeksi asli kit dan tidak memakai zoom bitmap.

## Cek sebelum jadi

`main.py plan` menolak ID/part yang tidak ada, jarak ekstrim, timing di luar shot, dan penggunaan lebih dari satu key tripod. `main.py review` menulis rasio, posisi target, ukuran perkiraan bagian yang dibidik, dan waktu pengukuran di `build/review.json → zooms`. Ada peringatan untuk target terlalu kecil di akhir, keluar batas aman, benturan area caption, perubahan arah terlalu tiba-tiba, dan lintasan fokus yang menembus dinding stilt/bilik yang tertutup. Pemeriksaan dinding bersifat geometris; bingkai, daun, prop lain, arah lihat, cahaya, dan komposisi tetap harus diperiksa saat memutar hasil. Jika akhir terlalu sempit, kecilkan lensa akhir atau pilih bagian yang lebih kecil; jangan menggeser tokoh agar kamera tampak beres.

```sh
python main.py init --episode zoom_raka
python -m examples.zoom_story --episode zoom_raka
python main.py plan --episode zoom_raka
python main.py review --episode zoom_raka
python main.py stills --episode zoom_raka
python main.py render --episode zoom_raka --proxy
python main.py approve --episode zoom_raka --by "Nama reviewer" --note "Periksa hold awal/akhir, posisi pandang dan pembingkaian."
python main.py render --episode zoom_raka
python main.py validate --episode zoom_raka --decode
```
