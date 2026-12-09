# Adegan yang tumbuh dari tindakan tokoh

KitKampung tidak menulis plot secara otomatis. Gunakan kerangka ini untuk mengecek naskah **sebelum** menyusun shot: apa yang biasa terjadi di tempat ini, apa yang tokoh inginkan, apa yang mengubah situasi hari ini, dan apa akibat pilihannya? Mulai dari kehidupan tokoh, bukan dari kalimat yang ceritanya perlu dipaksakan masuk.

## Sebelum dan sesudah

### Kopi dan kuku

**Janggal:** Ujang datang, “Punten, katanya ada kopi dari kota?” Deni menjawab, “Ada kopi mah, tapi potong kuku dulu.” Deni butuh alasan untuk membicarakan kuku; pembeli kopi tidak punya alasan untuk langsung mengeluarkan gunting.

**Revisi (mainkan, jangan dinarasikan):** Ujang datang mencari kopi. Deni sedang mengusap pergelangan tangannya, habis nyangkul. Ujang lihat tangannya dan bertanya, “Nyeri, Den?” Deni minta dibantu pijat; ia meringis begitu kuku Ujang menekan kulit. “Aduh, kukumu, Jang.” Ujang meraih gunting kuku yang sudah kelihatan di meja. Deni melirik ke luar. “Isukan wae. Geus peuting.” Deni menghentikan tindakan yang sedang akan terjadi, bukan menyisipkan topik dari luar adegan. Bila pilihan Ujang untuk berhenti penting, beri ruang agar penonton melihat apa yang ia lakukan dengan gunting itu.

### Kerupuk dan sapu

**Janggal:** Cucu tiba-tiba menyapu, langsung dimarahi karena pamali, lalu VO menjelaskan kenapa ia menyapu.

**Revisi:** Cucu makan kerupuk. Remah jatuh. Nenek melihat lantai dan menegur, “Itu remahnya berceceran.” Cucu melirik remah lalu mengambil sapu, tanpa penjelasan tambahan. Nenek menghentikannya: “Eh, jangan sekarang.”

> **Cucu:** “Ih, kan tadi Nenek bilang kotor.”
>
> **Nenek:** “Isukan wae. Geus peuting, pamali.”
>
> **Cucu:** “Pamali kunaon?”

Nenek berhenti melipat kain. Tahan sebentar sebelum menjawab atau berpindah adegan. Pertanyaan lahir dari dua arahan yang kelihatan bertentangan. Jika cerita ingin menunjukkan cucu mengabaikan Nenek, beri ia alasan yang spesifik dan akibat yang mengubah adegan berikutnya, bukan sekadar potong ke kejutan. Ragam bahasa dan kepercayaan mengikuti tokoh dan tempat; pilihan contoh tidak menjadi aturan wajib semua episode.

### Di luar horor

Mira hanya berniat singgah. Ia melihat dua cangkir. Suara Ibu dari luar bingkai menawarkan satu cangkir yang masih hangat. Mira spontan berkata, “Kirain Ibu udah tidur,” lalu duduk. Ajakan dan keputusan terlihat dan terdengar melalui sumbernya; tidak perlu narator menerangkan bahwa hubungan mereka menghangat. Dalam alur tak berurutan, pembuka boleh menunjukkan tokoh menghentikan langkah; potongan kemudian memperlihatkan tanda yang ia buat lebih awal. Sebab lebih dulu **di waktu cerita**, meski penonton menemukannya belakangan. Cerita tanpa dialog mengisi daftar topik dengan kosong. Jangan memaksa pola adegan, kuota gerak, atau jumlah sebab.

## Kontrak pengarang dan penyunting

Gunakan `python main.py init --episode cerita_baru --causal`. Ini menyalakan gate sinematik beserta `project.json: "script_causality": true`; hilangnya deklarasi kausal tidak diam-diam meloloskan draft. Cerita lama dan `init --cinematic` tanpa mode baru tetap kompatibel. Episode yang sudah ada juga bisa memilih kontrak ini dengan menambahkan `narrative.causality`, dan memasang flag bila ingin mewajibkannya selama produksi.

- **Satu sumber urutan:** tulis `screenplay.json` seperti biasa. `because` menunjuk sebab langsung yang terjadi lebih dahulu dalam waktu dunia cerita. Gunakan `choice` untuk keputusan yang benar-benar berpengaruh, bukan tiap gerakan tangan. `change` adalah fakta tentang apa yang berubah; jangan hanya menulis ulang aksi. Tujuan tiap tokoh tetap di `narrative.scenes[].wants`.
- **Pilih momen untuk diperiksa.** Isi `narrative.causality.drivers` (setidaknya satu untuk episode) untuk semua `choice` dan perubahan penting lain yang perlu ditinjau. Gunakan `beat, actor, routine, why_now, presentation, result` (jenis perubahan: `information|relationship|risk|choice|material|emotion`). `actor` wajib jika beat adalah pilihan; discovery/circumstance boleh tidak berpusat pada pengambil keputusan. `consequences_in` opsional untuk akibat di beat berikutnya yang sungguh memiliki driver ini dalam `because`. Akibat dapat terjadi di beat yang sama melalui `change`.
- **Pilih cara penonton menemui sebab.** Untuk `witnessed`, `trigger:{beat,channel[,cue]}` menunjuk sebab di `because` yang diperlihatkan atau diperdengarkan sebelum aksi memerlukannya. Channel `picture` merujuk bukti visual, `sound` butuh efek non-VO yang memang terikat ke timeline, `dialogue` butuh ID `cue` dari tokoh sungguhan, dan `silence` merujuk beat hening tanpa suara dialog/narasi terjadwal di jendela bukti. `established` hanya untuk tindakan awal atau rutinitas mandiri tanpa sebab sebelumnya yang sudah ditulis. Untuk `withheld`, sebab **terjadi lebih awal** tapi ditampilkan belakangan; jelaskan bagaimana penonton akan paham lewat `orientation`. Peraturan `timeline_bridge` yang sudah ada tetap berlaku saat kembali ke masa lampau. `at_cue` opsional menilai awal ucapan tokoh yang melakukan tindakan; bila tidak dipakai, gate memakai frame bukti aksi.
- **Tandai topik yang nyata.** `topics:[{cue,thread}]` memberi satu topik pada setiap dialog tokoh yang benar-benar ditayangkan, bukan baris VO atau tertulis saja. Beberapa balasan boleh memakai `thread` sama. Untuk dua cue berdampingan dengan topik berbeda **di scene yang sama**, tulis `topic_bridges:[{from,to,source,reason}]`. Sumber adalah aksi, suara, dialog atau hening yang benar-benar menjembatani, bukan label “topik baru”. Untuk interupsi berniat, `source.interrupt` berisi alasan; runtime mengecek baris sumber sudah mulai sebelum respons, bukan memaksa menunggu seluruh baris selesai. Tetap patuhi aturan playback/crosstalk yang sudah ada.
- **Lakukan read-through, bukan mengetik kata “lolos”.** Isi `script-review.json.causal_readthrough.drivers` dari template yang dibuat CLI: `{beat,status,routine,first,why_now,consequence}`. Bayangkan cerita utamanya dihapus: apa yang masih orang itu lakukan? Di mana dan kapan penonton menemui pemicu asli? Kenapa orang ini melakukan itu **sekarang**, bukan hanya karena penulis perlu pindah adegan? Apa yang berubah, dan kapan terlihat? Untuk `topic_bridges` isi `{cue,status,notes}`: baca kedua dialog dan jeda/aksi di antaranya; apakah percakapan masuk akal tanpa menerangkan fakta yang sudah sama-sama mereka tahu? Status `revise` menahan persetujuan sampai revisi ditinjau. Kalimat yang mengulang fakta terdaftar yang sudah diketahui kedua pembicara ditandai untuk ditinjau, bukan dilarang: menekan, bercanda, atau mengingatkan masih dapat berfungsi.

```sh
python main.py init --episode uji_mira --causal
python -m examples.causal_rehearsal --episode uji_mira --kind room
python main.py narrative --episode uji_mira --draft
# Baca build/narrative.json dan isi build/script-review-template.json sebagai script-review.json.
python main.py narrative --episode uji_mira --draft --action approve --by "Nama editor" --note "Apa yang dicek"
python main.py plan --episode uji_mira
python main.py narrative --episode uji_mira
python main.py storyboard --episode uji_mira
python main.py render --episode uji_mira --proxy
```

Contoh dari CLI: `room` drama sehari-hari tanpa narator, `trail` kalimat memori berbahasa Inggris dengan sebab ditahan dan keputusan tanpa dialog, `jump` draft identik dengan `room` tetapi tanpa jembatan yang dideklarasikan: ditolak sampai sumber dan alasannya ditulis. Contoh membuat sumber, tidak mengisi persetujuan. Gunakan contoh untuk belajar kontrak, bukan template cerita yang harus diikuti.

Laporan membandingkan referensi dan frame/jendela cue yang betul-betul terikat; pada tahap draf, waktu layar baru perkiraan urutan. `plan` masih boleh dibuat untuk membantu revisi; preview/storyboard/output tidak boleh lewat tanpa persetujuan naskah dan gate terikat. Gate tidak memahami perubahan topik dari teks bebas, melihat akting di piksel, memeriksa nada rekaman, atau menilai apakah motivasinya manusiawi. Itu pekerjaan penulis dan penyunting. Periksa juga [penonton mengalami dulu](voice-first-experience.md): VO yang baik menyumbang konteks atau pengalaman baru, bukan menutup kekurangan sebab, membocorkan kejadian, atau merangkum aksi. Tetap gunakan rekaman eksternal jika ada; tidak ada engine suara baru.
