# suiteschat-tutorial-video

Skill untuk agent (Cursor) yang membuat **video tutorial fitur SuitesChat** secara otomatis, gaya sama dengan video "cara reply pakai `/`" (Reply Templates):

- 60fps, vertikal 1080x1920, durasi sekitar 1,5 menit
- Rekaman layar iOS Simulator yang digerakkan otomatis oleh Maestro (tap dan ketik dilakukan skrip, bukan manual)
- Voice-over ElevenLabs + subtitle karaoke per kata
- Kamera zoom otomatis, titik tap ala Android, highlight di elemen yang dijelaskan
- Suara tap di setiap sentuhan dan suara ketikan keyboard saat mengetik
- Intro logo merah (komet jatuh, flash, logo terbang ke kanan atas), SFX (tanpa musik latar, opsional), outro splash asli app

Video dibuat dengan HyperFrames (HTML + GSAP, dirender jadi mp4). Hasilnya mp4 di folder kerja `out/`.

## Preview

Contoh hasil video "cara reply pakai `/`" (Reply Templates), 98 detik. Klik gambar untuk memutar videonya ([`docs/preview.mp4`](docs/preview.mp4), 720p 30fps; hasil render aslinya 1080x1920 60fps).

[![Preview video tutorial](docs/preview.gif)](docs/preview.mp4)

Cuplikan di atas adalah bagian pemakaian `/` (detik 80 sampai 88). Poster satu frame: [`docs/preview.jpg`](docs/preview.jpg).

> Penting: yang sama persis adalah **gaya** (intro, kamera, subtitle, audio, outro). Isi video (langkah, selector tombol, posisi highlight, teks) berbeda untuk tiap fitur, jadi agent menulis ulang bagian konten itu. Skill ini bukan template yang cukup ganti teks.

---

## Bagian A. Persiapan sekali saja (per laptop)

Diasumsikan kamu developer dan sudah punya Xcode, simulator, Node, dan bisa menjalankan app SuitesChat di simulator. Yang perlu dipastikan khusus untuk skill ini:

### A1. Simulator dan app siap rekam

1. Simulator **iPhone seri Pro** (17 Pro, 18 Pro, dll.), karena rekamannya **1206x2622 px** dan semua angka layout di skill ini dihitung untuk ukuran itu. Device lain membuat layout bergeser (angka di `gen.py` dan `mkcut.py` harus disesuaikan).
2. Simulator **Booted**, app SuitesChat sudah terpasang dan berjalan, bahasa Inggris (selector Maestro memakai teks tombol bahasa Inggris, mis. "Account", "Saved Replies"). Catat UDID-nya:
   ```bash
   xcrun simctl list devices booted
   ```
3. **Bundle id**: flow Maestro bawaan memakai `appId: ai.ninjasuites.suiteschat.app` (build produksi). Kalau build yang kamu jalankan beda (staging, dev), ganti `appId` di semua `flows/*.yaml` di folder kerja. Cek id yang terpasang:
   ```bash
   xcrun simctl listapps booted | grep -i CFBundleIdentifier
   ```
4. Matikan hal yang mengganggu rekaman: notifikasi sistem, dan di menu Simulator, I/O, Keyboard, lepas centang "Connect Hardware Keyboard" agar keyboard di layar muncul seperti di video.

### A2. Login dan data demo

Pakai **data demo**, bukan data pelanggan asli (nama dan nomor akan terlihat di video).

1. Login dengan akun staff demo dan biarkan session tetap login.
2. Untuk video referensi (Reply Templates): percakapan demo dengan kontak **Sarah Mitchell** (nomor demo) dan dua pesan masuk:
   1. `Hi, I paid invoice #INV-2041 two days ago but my payment status still shows Pending.`
   2. `Money already left my bank account. Can you please check?`

   Ditambah beberapa kontak demo lain supaya daftar Conversations terlihat penuh (referensi memakai sekitar 7 percakapan).
3. Untuk fitur lain, siapkan data demo yang sesuai dengan langkah yang direkam. Pakai nama fiktif.
4. Biarkan app di layar Conversations.

### A3. Tool command line

Pastikan semuanya ada (install dengan Homebrew kalau belum):

| Tool | Cek | Catatan |
|---|---|---|
| ffmpeg dan ffprobe | `ffmpeg -version` | `brew install ffmpeg` |
| Node.js 22.19+ | `node -v` | HyperFrames menolak berjalan di Node yang lebih lama; `npx` mengunduhnya otomatis |
| Python 3 + Pillow | `python3 -c "import PIL"` | `pip3 install Pillow` |
| Maestro | `maestro --version` | `curl -fsSL "https://get.maestro.mobile.dev" \| bash`, tambahkan `~/.maestro/bin` ke PATH; butuh Java 17+ |

### A4. ElevenLabs di Cursor (voice-over dan SFX)

1. Akun ElevenLabs dengan kredit (satu video referensi sekitar 20 baris narasi).
2. Pasang dan login MCP/plugin **ElevenLabs** di Cursor (Settings, Tools and MCP). Cek dengan meminta agent mendaftar tool ElevenLabs; harus ada `creative_generate_speech`.
3. Jangan menaruh API key di repo atau chat.

Voice yang dipakai: `FGr8QGkaG37Ub1YI8tEG`, model `eleven_multilingual_v2` (sudah di `narration.example.json`).

### A5. Install skill ini

```bash
git clone https://github.com/fajarpancas/short-suiteschat-new.git ~/.cursor/skills/suiteschat-tutorial-video
```

Atau per project: clone ke `<project>/.cursor/skills/suiteschat-tutorial-video`.

Memperbarui skill ke versi terbaru (jalankan kapan saja):
```bash
git -C ~/.cursor/skills/suiteschat-tutorial-video pull
```

Setelah clone atau pull, buka chat Cursor baru supaya skill terbaca.

---

## Bagian B. Setiap kali membuat video baru

### B1. Tentukan isi video

Siapkan tulisan singkat berisi:

- Nama fitur dan tujuan video (mis. "Cara membuat dan memakai Reply Templates").
- Daftar langkah yang ingin ditunjukkan, urut, satu kalimat per langkah (3 sampai 10 langkah paling pas).
- Teks yang diketik di tiap langkah (judul, pesan, dst.) dan nama tombol di app persis seperti tampil di layar.
- Kontak atau data demo yang dipakai.
- Folder tujuan hasil, mis. `~/Movies/nama-video/`.

### B2. Pastikan kondisi awal

- Simulator Booted dan app sudah login, berada di layar awal (Conversations).
- Tidak ada pop-up izin, update, atau tutorial yang muncul di app.
- Data demo ada (lihat A2).
- Koneksi internet aktif. Mac tidak sleep (atur Energy / jangan tutup laptop) selama render sekitar 5 menit.

### B3. Beri perintah ke agent

Buka chat Cursor (mode Agent) di folder mana pun, salin **prompt lengkap** di bawah, isi bagian `<...>`, lalu kirim.

#### Prompt lengkap (template)

```
Pakai skill suiteschat-tutorial-video. Baca SKILL.md dan reference.md dari skill itu,
lalu kerjakan seluruh alurnya dari awal sampai file mp4 jadi, tanpa berhenti di tengah
kecuali ada yang memang tidak bisa kamu putuskan sendiri.

TUJUAN
Buat video tutorial fitur "<NAMA FITUR>" untuk SuitesChat dengan gaya yang sama persis seperti
video "Reply Templates" (intro logo merah, kamera zoom, tap dots, highlight, subtitle karaoke
per kata, voice-over ElevenLabs, musik dan SFX, outro splash app). Format vertikal 1080x1920,
60fps, durasi sekitar <90-120> detik.

LANGKAH YANG HARUS DITUNJUKKAN (urut)
1) <langkah 1, nama tombol persis seperti di layar>
2) <langkah 2>
3) <langkah 3, sebut teks yang diketik, mis. judul "..." pesan "...">
... dst

MASALAH DI AWAL VIDEO (untuk opening)
<satu atau dua kalimat masalah yang diselesaikan fitur ini, mis. "Pelanggan terus
menanyakan hal yang sama, staff mengetik balasan yang sama berulang-ulang">

LINGKUNGAN
- Simulator: <iPhone 18 Pro>, UDID <UDID>, sudah Booted, app sudah login dan ada di layar Conversations.
- Bundle id app: <ai.ninjasuites.suiteschat.app atau yang lain>.
- Data demo yang sudah ada: <kontak, pesan masuk, dst>.
- Kalau ada data lain yang kamu butuhkan, tanyakan ke aku, jangan mengarang data pelanggan asli.

VOICE-OVER
- Bahasa Inggris, singkat, satu kalimat per langkah.
- Voice ElevenLabs FGr8QGkaG37Ub1YI8tEG, model eleven_multilingual_v2.
- Jangan generate ulang baris yang sama berulang kali (menghabiskan kredit).

BRANDING (opsional, hapus bagian ini kalau pakai logo dan merah SuitesChat)
- Folder brand: <~/Desktop/brand berisi logo.png, wordmark.png>
- Warna dasar: <#RRGGBB>
(lihat "Kustomisasi intro" di README)

OUTPUT
- Simpan hasil render ke ~/Movies/<nama-video>/ dengan nama slash-tutorial-60fps-v1.mp4 (dst. v2, v3 untuk revisi).
- Setelah render, verifikasi dengan ffprobe (h264 60fps + aac, durasi) dan beri tahu aku path filenya
  serta ringkasan: durasi, jumlah langkah, dan hal yang perlu aku cek manual.
- Sebelum render final, tunjukkan contact sheet / snapshot frame agar aku bisa cek highlight dan caption.

ATURAN
- Kerjakan di folder kerja (init_workdir.sh), jangan ubah file skill itu sendiri.
- Jangan commit atau push apa pun.
- Jangan pakai data pelanggan asli, nama dan nomor di video harus data demo.
- Kalau rekaman gagal atau ada tap yang meleset, rekam ulang dan beri tahu aku.
```

#### Contoh yang sudah terisi (video Reply Templates)

```
Pakai skill suiteschat-tutorial-video. Baca SKILL.md dan reference.md dari skill itu,
lalu kerjakan seluruh alurnya dari awal sampai file mp4 jadi, tanpa berhenti di tengah
kecuali ada yang memang tidak bisa kamu putuskan sendiri.

TUJUAN
Buat video tutorial fitur "Reply Templates (balas dengan /)" untuk SuitesChat dengan gaya yang
sama persis seperti video referensi di skill. Format vertikal 1080x1920, 60fps, durasi sekitar
100 detik.

LANGKAH YANG HARUS DITUNJUKKAN (urut)
1) Dari Home, tap tab "Account"
2) Buka "Saved Replies"
3) Tap "Add reply template"
4) Isi Title "Payment not updated", Description "Reply when a customer's payment status has not
   updated.", Short code "payment"
5) Isi Message: "Hi " lalu tap variable {{contact.first_name}}, lanjut ketik ", thanks for reaching out.
   We're checking your payment now. Status updates can take up to 24 hours, and we'll message you as
   soon as it's confirmed."
6) Tap "Submit"
7) Kembali ke tab "Conversations", buka chat "Sarah Mitchell"
8) Ketik "/" lalu "pay", tap template "/payment", tap tombol kirim

MASALAH DI AWAL VIDEO
Pelanggan terus menanyakan hal yang sama ("Is my payment still pending?"), dan staff mengetik
balasan yang sama berulang-ulang.

LINGKUNGAN
- Simulator: iPhone 18 Pro, UDID B728AB13-970F-4EFE-9200-BEB5FF10F060, Booted, sudah login,
  ada di layar Conversations.
- Bundle id app: ai.ninjasuites.suiteschat.app
- Data demo: kontak Sarah Mitchell dengan dua pesan masuk tentang invoice #INV-2041 dan pembayaran
  yang masih pending, ditambah beberapa kontak lain di daftar.

VOICE-OVER
- Bahasa Inggris, singkat, satu kalimat per langkah.
- Voice ElevenLabs FGr8QGkaG37Ub1YI8tEG, model eleven_multilingual_v2.
- Jangan generate ulang baris yang sama berulang kali.

OUTPUT
- Simpan hasil render ke ~/Movies/reply-templates/ dengan nama slash-tutorial-60fps-v1.mp4.
- Setelah render, verifikasi dengan ffprobe dan beri tahu path file dan ringkasannya.
- Sebelum render final, tunjukkan contact sheet / snapshot frame.

ATURAN
- Kerjakan di folder kerja (init_workdir.sh), jangan ubah file skill itu sendiri.
- Jangan commit atau push apa pun.
- Jangan pakai data pelanggan asli.
- Kalau rekaman gagal atau ada tap yang meleset, rekam ulang dan beri tahu aku.
```

Tips: makin spesifik teks tombol, teks yang diketik, dan data demo, makin sedikit revisi. Revisi cukup dengan kalimat biasa (lihat B5).

#### Prompt revisi (contoh singkat)

```
Pakai skill suiteschat-tutorial-video, lanjutkan dari folder kerja yang tadi.
Revisi: <mis. highlight di detik 40 meleset ke bawah, narasi langkah 5 diganti menjadi "...",
zoom saat menjelaskan field terlalu pelan>. Build ulang, render sebagai v2 di folder yang sama.
```

### B4. Yang dikerjakan agent (urutan)

Kamu tidak perlu mengetik ini, tapi agar paham kalau ada yang macet:

1. **Folder kerja**: `scripts/init_workdir.sh` membuat `/tmp/suiteschat-tutorial-<slug>` berisi salinan skrip, aset, dan proyek HyperFrames.
2. **Menulis flow Maestro** dan narasi per langkah.
3. **Merekam**: `scripts/record.sh` merekam simulator sambil Maestro menjalankan langkah, lalu `scripts/to_cfr.sh` mengubah rekaman ke 30fps konstan. Agent akan memeriksa frame hasil rekaman; kalau ada tap yang meleset, rekam ulang.
4. **Voice-over**: satu file mp3 per baris narasi lewat ElevenLabs, lalu `scripts/transcribe_all.sh` mengambil waktu per kata (untuk subtitle karaoke).
5. **Pemetaan waktu**: agent menyusun `segments.json` (potongan rekaman, kecepatan, tahan frame) dan menyesuaikan durasi dengan panjang suara.
6. **Konten visual**: agent mengubah bagian konten di `gen.py` (caption, titik tap, posisi highlight, kartu penjelas).
7. **Build dan cek**: `scripts/build_all.sh` lalu snapshot beberapa frame untuk diperiksa. Agent akan menunjukkan hasilnya.
8. **Render**: `scripts/render.sh` merender 60fps (sekitar 5 menit), lalu memeriksa dengan `ffprobe`.

### B5. Review dan revisi

Tonton video penuh. Revisi bisa diminta dengan kalimat biasa, mis. "highlight di menit 0:40 meleset", "zoom terlalu pelan", "ganti kalimat narasi ke-5". Tiap revisi dirender sebagai versi baru (`v2`, `v3`, ...), jadi versi lama tidak hilang.

---

## Kustomisasi intro (cukup kasih PNG)

Konsep intro tetap sama: latar polos berwarna, komet jatuh ke tengah, flash + cincin + sinar + percikan, logo muncul lalu teks logo terbuka ke kanan dan menutup lagi. Setelah itu layar berwarna **mengecil menjadi layar HP** (seolah animasi tadi berjalan di dalam HP), logo terbang ke kanan atas menjadi ikon kecil, layar HP memudar menjadi app, lalu kamera zoom masuk. Di akhir video: lingkaran warna merek menutupi layar lalu logo muncul.

**Yang perlu disiapkan hanya file PNG.** Warna, ukuran, dan posisi dihitung otomatis.

### Cara memberi logo ke agent (pilih salah satu)

**Cara A, disarankan: lewat folder (paling pasti berhasil).** Simpan PNG di folder, lalu tulis lokasinya di prompt (contoh: `~/Desktop/brand`). Agent membaca file langsung dari disk.

**Cara B: attach di chat Cursor.** Drag and drop `logo.png` (dan `wordmark.png`) ke kotak chat, lalu tulis di prompt: "logo terlampir, simpan ke folder kerja sebagai logo.png". Agent bisa melihat gambar yang di-attach, tetapi tidak selalu mendapat path file aslinya. Kalau agent bilang tidak menemukan file-nya, pakai Cara A. Jangan attach hasil screenshot atau JPG: logo harus **PNG transparan**, kalau tidak, latar putihnya ikut jadi bentuk logo.

### Warna dasar (mengganti merah SuitesChat)

Warna dasar menentukan: latar intro, glow di latar gelap sepanjang video, ikon kecil di kanan atas, lingkaran penutup di akhir, dan warna ubin "/" di kartu. Ada tiga cara menentukannya, urut dari prioritas tertinggi:

1. **Tulis di prompt**, mis. `Warna dasar: #0A84FF` (hex 6 digit). Agent meneruskannya ke skrip (`--color '#0A84FF'`).
2. **File `color.txt`** di folder brand berisi satu baris hex.
3. **Kosongkan**: warna dideteksi otomatis dari logo (warna paling dominan yang jenuh). Hasilnya dicetak di terminal dan di snapshot; kalau kurang pas, pakai cara 1.

Tips warna: pilih warna yang cukup gelap atau jenuh karena teks dan logo di atasnya putih (hindari kuning pucat atau abu muda). Jangan pakai hitam atau putih sebagai warna dasar.

### Langkah (untuk siapa pun yang membuat video)

1. Buat satu folder, mis. `~/Desktop/brand`, dan isi:

   | File | Wajib? | Isi |
   |---|---|---|
   | `logo.png` | **wajib** | **simbol** logo saja (tanpa teks), PNG **transparan**, ideal tinggi 600 px ke atas |
   | `wordmark.png` | opsional | **teks** logo, PNG transparan. Tanpa file ini intro hanya menampilkan simbol |
   | `color.txt` | opsional | satu baris warna dasar, mis. `#0A84FF`. Boleh diganti dengan menulis warna di prompt |
   | `outro.json` | opsional | Lottie untuk penutup. Tanpa file ini penutup = lingkaran warna dasar + logo |

2. Di prompt ke agent, sebut lokasi folder itu **dan warna dasar** (lihat contoh prompt di bawah). Agent menjalankan:
   ```bash
   python3 ~/.cursor/skills/suiteschat-tutorial-video/scripts/make_brand_assets.py --brand-dir ~/Desktop/brand --color '#0A84FF'
   ```
   (`--color` dihilangkan kalau warna diambil dari `color.txt` atau deteksi otomatis.) Skrip membuat aset intro, mengganti warna di `gen.py` folder kerja, dan memilih jenis penutup. Hasil `mark.png`, `mark_red.png`, `word.png` ditulis ke `hf/assets/`.
3. Agent menjalankan `gen.py` dan menunjukkan snapshot intro (detik 0,3 sampai 3,6) dan penutup. Kalau warna kurang pas, beri tahu warna yang benar dan agent menjalankan ulang langkah 2.

### Tips menyiapkan PNG

- Logo tampil sebagai **siluet satu warna** (putih saat intro, warna merek untuk ikon kecil), jadi logo multi-warna menjadi satu warna. Detail di dalam logo hanya terlihat kalau bagian itu **transparan (berlubang)**, bukan berwarna putih.
- Pangkas ruang kosong di sekeliling logo (skrip juga memangkas otomatis).
- Teks logo sebaiknya sudah dalam bentuk PNG (bukan font), tanpa tagline kecil kalau bisa, supaya tetap terbaca di video.
- Pakai `--name "NamaApp"` sebagai ganti `wordmark.png` kalau tidak punya file teks logo (teks biasa dibuat otomatis).
- Pastikan warna merek cukup terang agar putih terbaca di atasnya.

### Cara manual (kontrol penuh)

Semua pengaturan ada di blok `BRAND / INTRO CUSTOMISATION` di bagian paling atas `gen.py` (folder kerja):

| Variabel | Fungsi |
|---|---|
| `C_MAIN`, `C_LIGHT`, `C_DARK` | warna latar intro (gradien terang, utama, gelap) dan lingkaran penutup di akhir video |
| `C_SOFT`, `C_KICK` | warna awal gradien ubin "/" di kartu dan teks kecil di atas judul kartu |
| `C_RGB`, `C_DEEP_RGB` | warna glow di latar gelap sepanjang video, format `"r,g,b"` (utama dan versi lebih gelap) |
| `MARK_W` | lebar simbol logo saat intro (px di kanvas 1080) |
| `LS` | skala teks logo; jaga supaya tingginya sama dengan simbol (default 0,8155) |
| `LOCK_CY` | posisi vertikal pusat logo (flash dan cincin ikut) |
| `IC_W`, `IC_L`, `IC_T` | ukuran dan posisi ikon kecil di kanan atas setelah logo terbang |

Aset gambar di `hf/assets/` (timpa file-nya kalau tidak mau pakai skrip): `mark.png` simbol **putih**, `mark_red.png` simbol berwarna merek (rasio sama dengan `mark.png`), `word.png` teks **putih** dengan tinggi sama dengan simbol (287 px).

Parameter animasi yang masih bisa diubah tanpa mengubah konsep (di bagian `opening logo reveal` di `gen.py`): `FL` (detik jatuhnya komet/flash), `WR0` (kapan teks logo menutup), `SH0` dan `SH_D` (kapan layar mengecil ke dalam HP dan lamanya), `FLY0`/`FLY1` (logo terbang ke kanan atas), `CV0`/`CV1` (layar warna memudar jadi app), jumlah sinar `NR`, jumlah percikan (`range(22)`), sudut dan arah komet (`o-comet`). Panjang segmen `logo_open` di `segments.json` (3,4 detik) harus sedikit lebih panjang dari `FLY0` supaya daftar conversation mulai tepat setelah layar HP terbuka; kalau waktu di atas diubah, sesuaikan angka itu.

### Penutup (outro)

- **Tanpa `outro.json`** (default untuk merek lain): lingkaran warna merek menutupi layar, lalu logo (simbol putih + teks) muncul. File `splash.json` SuitesChat dipindah ke `splash.suiteschat.json` sehingga tidak ikut terpakai. Untuk kembali ke penutup SuitesChat, ganti namanya kembali jadi `splash.json` dan kembalikan warna merah di `gen.py`.
- **Dengan `outro.json`**: Lottie itu diputar setelah lingkaran penutup. Samakan `C_MAIN` dengan warna latar Lottie. Kode mengasumsikan Lottie berdurasi 126 frame pada 60fps (`SPLASH_S = 126 / 60` dan `sp['op']` di `gen.py`); kalau beda, ubah dua angka itu.

### Hal yang tidak ikut berubah

Warna aksen caption (biru, kuning, hijau, merah "THE PROBLEM"), warna highlight, dan font tidak terikat merek; ubah di `gen.py` bagian `RED, BLUE, YEL, GRN` dan CSS kalau perlu. Musik latar **dimatikan secara default** (`BGM_VOL = 0.0` di blok konfigurasi `gen.py`; isi `0.15` untuk menyalakan `assets/bgm.mp3`). SFX intro (`sfx_logo.mp3`, `sfx_whoosh.mp3`) dan suara saat logo bergerak ke atas (`sfx_fly.mp3`) tetap dipakai; timpa file dengan nama yang sama untuk menggantinya.

### Contoh prompt untuk intro kustom

Logo dari folder:
```
Pakai skill suiteschat-tutorial-video. Seperti biasa, tapi pakai branding kustom:
- Folder brand: ~/Desktop/brand (isi: logo.png, wordmark.png)
- Warna dasar: #0A84FF (ganti merah SuitesChat di latar intro, glow, ikon kanan atas, dan penutup)
Jalankan scripts/make_brand_assets.py dengan --brand-dir itu dan --color tersebut,
tunjukkan snapshot intro (0.3 s sampai 3.6 s) dan penutup, dan tunggu persetujuanku sebelum render penuh.
```

Logo di-attach di chat (drag and drop file PNG ke kotak chat bersama prompt):
```
Pakai skill suiteschat-tutorial-video, dengan branding kustom. Logo (simbol) dan teks logo
terlampir sebagai PNG transparan: simpan ke folder ~/Desktop/brand sebagai logo.png dan
wordmark.png (kalau kamu tidak bisa mengakses file aslinya, bilang dan aku kirim path-nya).
Warna dasar: #0A84FF. Lalu jalankan make_brand_assets.py dengan --brand-dir itu dan --color tersebut,
tunjukkan snapshot intro dan penutup, dan tunggu persetujuanku sebelum render penuh.
```

Tanpa warna di prompt (warna dideteksi dari logo):
```
Pakai skill suiteschat-tutorial-video dengan branding kustom dari ~/Desktop/brand.
Deteksi warna dasar dari logo, sebutkan hasilnya, dan tunggu persetujuanku sebelum render penuh.
```

---

## Struktur repo

```
SKILL.md              instruksi untuk agent (alur dan aturan)
reference.md          format file, keputusan gaya, jebakan yang sudah pernah terjadi
scripts/              init_workdir, record, to_cfr, transcribe_all, build_all, render, serta gen.py / build_master.py / mkcut.py / marks.py
templates/            contoh segments/narration/patches dan flow Maestro (video Reply Templates)
assets/               logo merah, lockup, musik latar (opsional), SFX (logo, whoosh, fly, notifikasi, tap), Lottie splash
docs/                 preview video untuk README (preview.mp4, preview.gif, preview.jpg)
```

---

## Troubleshooting

| Masalah | Penyebab | Solusi |
|---|---|---|
| `maestro: command not found` | PATH belum berisi `~/.maestro/bin` | Tambahkan ke `~/.zshrc`, buka terminal baru |
| Maestro tidak menemukan device | Simulator belum Booted atau ada banyak device | `xcrun simctl list devices booted`; pakai `--device <UDID>` |
| Flow gagal di tombol tertentu | Teks tombol di app beda dari flow | Cek teks persis di layar, ubah selector di `flows/main.yaml` |
| App tidak terbuka / bundle id salah | `appId` di flow tidak sama dengan app terpasang | Ganti `appId` di semua `flows/*.yaml` (lihat A1) |
| Video rekaman kosong atau pendek | Simulator tertutup / tidak aktif saat merekam | Biarkan jendela Simulator terbuka; jangan pindah device saat merekam |
| Highlight meleset dari elemen | Waktu rekaman vs waktu aksi tidak dikalibrasi, atau `master.mp4` basi | Jalankan ulang `scripts/build_all.sh`; minta agent kalibrasi dengan frame tap |
| Posisi list/bingkai bergeser | Device bukan 1206x2622 | Pakai iPhone Pro atau minta agent sesuaikan konstanta di `gen.py` / `mkcut.py` |
| `Pillow` / `PIL` tidak ditemukan | Python berbeda yang dipakai | `python3 -m pip install Pillow` dengan python3 yang sama |
| Voice-over gagal dibuat | MCP ElevenLabs belum terhubung / kredit habis | Cek A4; jangan jalankan ulang baris yang sama berulang (menghabiskan kredit) |
| `hyperframes check` error | Overlap tween / elemen tak terlihat | Baca pesan error, minta agent memperbaiki `gen.py`; lihat bagian Pitfalls di `reference.md` |
| Render sangat lama atau mati | Mac sleep / RAM habis | Tutup aplikasi berat, pastikan Mac tidak sleep, jalankan ulang `render.sh` |
| Suara musik terlalu keras / pelan | Volume di `gen.py` | Minta agent ubah `data-volume` untuk SFX, atau `BGM_VOL` kalau musik latar dinyalakan |

## Batasan

- Hanya iOS Simulator. Android butuh skrip rekam dan konstanta bingkai berbeda.
- Selector di `templates/flows/` untuk layar Reply Templates; fitur lain butuh selector baru.
- SFX notifikasi adalah nada orisinal, bukan nada WhatsApp (hak cipta).
- Voice-over memakai kredit ElevenLabs; render memakai CPU/RAM cukup besar.
