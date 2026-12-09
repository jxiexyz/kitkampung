# Adegan hidup: arahkan orang, bukan antrikan kata

Pakai `python main.py init --episode cerita_baru --living`. Ini mengaktifkan gate sinematik, [kausalitas](kausalitas-cerita.md), dan audit performa. Mode lama `init --causal` / `--cinematic` dan episode lama tetap dapat dipakai. Episode lama bisa memilih audit ini dengan menambahkan `narrative.living`; flag proyek `living_scene:true` mencegah deklarasi itu hilang tanpa peringatan.

## Susun satu adegan, beberapa jalur

- Tulis urutan kejadian yang dijalani orang di lokasi. Mulai dan akhiri tindakan saat tokoh akan melakukannya, bukan saat satu baris subtitle mulai/habis. VO lokasi, ingatan atau asal perjalanan bisa mengiringi langkah; dialog bisa mengiringi tugas; lawan bicara boleh menoleh, menunggu, atau tetap mengerjakan sesuatu yang dituntut adegan.
- Jaga satu jam dunia yang sama lewat cut. Pisahkan jalur kaki/badan, tatap dan masing-masing tangan, pilihan kamera, dialog/VO, dan ambience/efek. Jangan memberi dua maksud sekaligus pada tangan yang sama. Kamera boleh memberi bingkai lebar atau potong ke pendengar; gerak kamera dan angin bukan performa orang.
- Perlakukan hening sebagai pilihan. Tahan orang saat ia mendengar, membaca respons orang lain, atau memutuskan. Jangan tambahkan idle/gesture acak agar lulus tes. Pada pengungkapan asli, [penonton mengalami dulu](voice-first-experience.md): jangan menimpa ketukan/siulan/panggilan penting dengan VO yang mengumumkannya.
- Untuk kontinuitas, pertahankan posisi dunia dan pegangan benda dari frame terakhir ke frame pertama setelah cut. Jika waktu sengaja dilompati, jelaskan lewat `continuity_reason` dan beri penonton orientasi; jangan memakainya untuk menyembunyikan pop-in atau perpindahan tas tanpa sebab.

## Jalur yang memang mengubah gambar

- Kaki/tubuh tetap memakai treatment `path`, `acting`, pijakan terrain, dan dukungan kursi yang sudah ada. Sebelum melangkah, tahan posisi. Gunakan walking pose selama marker benar-benar berpindah untuk mencegah tubuh berseluncur. Untuk mundur singkat sambil menghadapi gagang atau lawan bicara (rig ilustrasi), beri `travel:"back"` pada key `act:"walk"`; torso menghadap berlawanan dengan arah langkah, dan kaki kiri/kanan tetap mengikuti bidang tubuh. Berhenti dan gunakan turn penuh sebelum arah maju berubah besar.
- Pada rig `illustrated`, `actor.head_keys:[{t:0,yaw:0},{t:1.4,yaw:-20,ease:"smooth"},…]` adalah jalur leher *relatif terhadap torso*. Kisaran ±32°, berjarak sekurangnya .12 detik, tidak ditumpuk dengan `acting.glance` nonnol. Hips/kaki/arah jalan tetap independen. Bed poses yang menjaga kepala netral tetap demikian.
- `actor.gestures:[{hand:"right",start:3.11,touch:3.39,hold:3.42,end:3.54,at:[x,y,z]}]` adalah satu reach/touch/release yang diblending oleh IK ke titik dunia tetap; `hold` opsional. Gunakan `heading` dan rig ilustrasi. Tangan tidak boleh memiliki reach yang tumpang tindih atau berebut IK dengan tas/gagang. Jaga markah berada pada prop/permukaan yang terlihat; ini bukan collision solver untuk semua objek.
- Tas, radio, gelas dan handoff tetap memakai `treatment.continuity.props`: holder, grip, dan permukaan penopang. Pintu memakai `treatment.doors`: engsel, panel, gagang, tangan, dan jalur clear. Reach tangan bukan pengganti state kedua jalur itu.

## Kontrak audit

`narrative.living = {tracks:[…], events:[…], holds:[…]}`. Setiap track memiliki `id, actor, lane, role, from:{shot,t}, to:{shot,t}, intent`; lane `body|head|left_hand|right_hand`, role `primary|secondary`. Track boleh melewati cut dalam scene yang sama. Pilih gerakan penting, bukan satu track untuk setiap frame. Sekunder harus berbagi waktu dengan performa utama tanpa menguasai aktor+lane yang sama. Bila keseluruhan bagian sengaja minimal dan tak punya track, gunakan `static_intent` dan tinjau alasannya.

Hubungkan event ke sumber yang **sudah ada** di naskah/edit:

| Jenis | Sumber |
|---|---|
| `cue` | ID baris asli terjadwal, termasuk subtitle timing-only sebagai rehearsal |
| `sound` | indeks audio lokal `role:fx` |
| `touch` | `actor,hand,at:{shot,t}` pada frame wrist reach yang benar-benar menyentuh markah |
| `mark` | `actor,at,mark:[x,z]` (opsional radius); tubuh memang datang dari tempat lain |
| `pickup/release` | `actor,target,at` tepat di state transition grip/rest pada track yang sama |
| `door` | `actor,target,at` tepat di awal swing yang dioperasikan aktor |

`after:[{event,edge:"start"|"end"}]` pada event/track mensyaratkan respons dimulai sesudah sumber (default `start`); `sync:{event,seconds}` pada event menyelaraskan misalnya saat kontak kayu dan onset efek. `holds:[{cue,actor,at:{shot,t},reason}]` mengecualikan jendela VO yang sengaja ditahan hanya jika aktornya masih terbingkai. `script-review.json.living_readthrough` membutuhkan `status,movement,continuity,holds_checked` dari template, bukan pass otomatis. Jangan memalsukan nama editor/persetujuan pengguna.

Pada audit terikat, CLI memakai jam frame editing dan sampel pose dunia dari rig yang sama dengan renderer, termasuk IK tangan. Cek meliputi tumpang tindih lane, pemicu datang terlambat, walk yang meluncur dalam pose diam, lompatan posisi antar cut kontinu, pop-in di setup kamera hampir sama, dan VO dengan sedikit atau tanpa bukti gerak tujuan. Cek overlap menilai kira-kira 35% jendela VO untuk performa primer terukur atau hold yang disengaja; itu ambang pengecekan, **bukan aturan artistik atau kuota gerak**. Laporan membantu mencari masalah; bukan pengenal piksel/semantik atau pengganti lihat playback. Khususnya, batas proyeksi kepala/pinggul tidak membuktikan semua landmark terlihat melewati dinding, bahu, atau foreground; mata editor tetap perlu mengecek framing dan kontak.

```sh
python main.py init --episode uji_pulang --living
python -m examples.living_home --episode uji_pulang
python main.py narrative --episode uji_pulang --draft
# Isi script-review.json dari build/script-review-template.json, pakai nama editor sebenarnya.
python main.py narrative --episode uji_pulang --draft --action approve --by "Nama editor" --note "Apa yang diperiksa"
python main.py plan --episode uji_pulang
python main.py narrative --episode uji_pulang
python main.py storyboard --episode uji_pulang
python main.py render --episode uji_pulang --proxy
# Tonton urutan shot dan suara. Lanjutkan review, approve, render, validate --decode.
```

**Contoh 29,8 detik — Sampai Sebelum Magrib.** Dua orang berjalan saat konteks “baru pulang dari kota”; Sari mendekat dan menyapa setelah tiba; genggaman tas dipindah ke peti. Sentuhan pada daun dan efek ketukan bertepatan, lalu Nini menoleh dari kain dan berbalik, berjalan, menjawab, membuka daun, dan mengambil tas. Sari serta Deni lewat sebelum daun ditutup dengan gagang. Contoh buruk `--case static` memakai kamera yang sama namun mengganti gerak pembuka dengan orang berdiri sampai VO habis; pintu dan tas tidak menghapus temuan `LIVING_STATIC_VO`. Contoh tidak mengekspor rekaman aktor: ucapan dalam rehearsal hanya subtitle; suara lokal non-voice ada pada bunyi kayu dan lapisan ambience. Gunakan rekaman asli eksternal jika ada; tidak ada engine suara atau panggilan ElevenLabs.
