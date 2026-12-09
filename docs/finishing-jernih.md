# Finishing jernih untuk seluruh Kampung Senja

`magrib`, `late_dusk`, `rimba_day`, dan `rimba_night` tidak menambah grain/noise digital pada frame. Ini berlaku otomatis pada episode lama maupun baru dengan renderer kit ini, bukan opsi ekspor khusus rumah bilik. Langit tetap punya gradasi, bahan masih punya rupa, dan jauh/dekat tetap dibedakan. Jangan mengganti palet siang dengan malam demi ketajaman.

- **Malam:** navy/abu biru, amber pelita, pendar lokal, dan vignette dipertahankan. Warna dasar `rimba_night` tidak diubah; hanya lapisan noise digital dilepas.
- **Siang:** langit tetap terang, hutan lebih tenang, kayu dan bambu hangat tapi tidak tertutup selubung kuning seragam. Aksen kecil daun dan serat halus bilik lebih terukur. Garis anyaman utama masih di bidang dinding. Ketika kamera jauh atau sudut serong, serat kecil melebur lebih dulu daripada bentuk anyaman.
- **Magrib dan late dusk:** warisan warna senja tetap; yang dicopot hanya grain digital.
- Tidak ada sharpen, blur global, noise reduction video, efek kamera, perubahan rajutan rumah, atau upscaling. Footage nyata, ornamen, warna bahan, dan suara eksternal tetap sesuai episode.

Pada `configs/palettes.json`, `leaf_mottle` mengatur intensitas aksen kecil daun Rimba, `mist_strength` mengatur skala tipis kabut untuk palet ketika `world.atmosphere.mist` dipakai, dan `weave_fiber` mengatur berapa banyak serat mikro bilik yang boleh dihitung pada palet tersebut. Rumah tetap punya skala anyaman fisik `bilik.pitch`. Ketiganya bukan pengganti desain latar. Biarkan preset sebagai default; sesuaikan kamera, cahaya, dan kontras benda yang penting sebelum membuat variasi palet sendiri.

## Review

1. Lihat `stills` atau proxy untuk komposisi, lalu putar file master native 1080×1920 seperti penonton. `validate --decode` memeriksa format dan integritas, bukan selera.
2. Cek frame bergerak, bukan hanya satu screenshot: langit dan plafon jangan bergemerisik; lihat garis dinding, bingkai, ujung daun, dan kain tokoh saat kamera pelan bergerak. Tekstur yang benar-benar punya bentuk tidak perlu dihilangkan seluruhnya.
3. Pakai palet cerita, pertahankan kontras dan fokus. Gelap yang disengaja bukan alasan menaikkan grain, dan tepi tajam bukan alasan memberi halo dari filter sharpen.

[Contoh Rumah Bilik](rumah-bilik.md) melewati siang, malam dan interior dengan geografi serta blok gerak yang sama.
