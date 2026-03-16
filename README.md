<div align="center">

# 🐾 Roblox Macro Tool

### v5.0 · Kemono Edition

**AFK Bot · Macro Recorder · Discord Webhook · Dual Theme**

*by [rezkiplay](https://github.com/rezkiplay)*

---

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=flat-square&logo=python)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey?style=flat-square&logo=windows)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)
![Version](https://img.shields.io/badge/Version-5.0-ff7eb3?style=flat-square)

</div>

---

## ✨ Fitur Utama

| Fitur | Deskripsi |
|-------|-----------|
| 🤖 **Auto AFK** | Tekan tombol secara otomatis untuk mencegah kick dari server |
| 🎯 **Macro Recorder** | Rekam dan putar ulang gerakan mouse + keyboard |
| 🔔 **Discord Webhook** | Laporan otomatis aktivitas ke channel Discord |
| ⏱ **Auto-Stop Timer** | Hentikan semua proses otomatis setelah X menit |
| 🕐 **Scheduler** | Jadwalkan AFK/Macro mulai pada jam tertentu |
| 🖱️ **Mouse Jiggler** | Gerakkan mouse kecil untuk cegah screen lock / idle kick |
| 🔍 **Window Check** | Deteksi apakah window Roblox sedang aktif |
| 📊 **Session Stats** | Counter siklus AFK, macro plays, dan events |
| 🎨 **Dual Theme** | Pilih antara tema Cyber Blue ⚡ atau Kemono 🐾 |
| ⌨️ **Global Hotkey** | 4 hotkey terpisah yang bisa dikustomisasi |

---

## 🖼️ Tampilan

<div align="center">

**Tema Cyber Blue ⚡**
> Warna biru gelap futuristik dengan aksen cyan

**Tema Kemono 🐾**
> Warna ungu-pink dengan nuansa kemono

</div>

---

## 🚀 Cara Penggunaan

### Metode 1 — Jalankan Langsung (Python)

**1. Install Python**
Download Python 3.8+ dari [python.org](https://www.python.org/downloads/).
Saat install, centang ✅ **"Add Python to PATH"**.

**2. Install dependencies**
```bash
pip install pyautogui keyboard pynput requests
```

**3. Jalankan**
```bash
python roblox_macro_tool.py
```

---

### Metode 2 — Build ke .exe (Windows)

**1. Clone repo ini**
```bash
git clone https://github.com/rezkiplay/roblox-macro-tool.git
cd roblox-macro-tool
```

**2. Double-click `build.bat`**

Script akan otomatis:
- Install semua dependencies
- Build `RobloxMacroTool.exe` menggunakan PyInstaller
- Membuka folder `dist/` berisi hasil build

**3. Jalankan `dist/RobloxMacroTool.exe`**

> 💡 Jika `build.bat` gagal, coba `build_simple.bat` sebagai alternatif.

---

## ⌨️ Hotkey Default

| Key | Fungsi |
|-----|--------|
| `K` | Toggle AFK on/off |
| `X` | Toggle Macro Play on/off |
| `Q` | Stop **semua** proses sekaligus |
| `C` | Toggle Macro Record on/off |

> Semua hotkey bisa diubah di tab **Config**.

---

## 📖 Panduan Fitur

### 🤖 Auto AFK

1. Set **interval** (jeda antar keypress, detik)
2. Set **keys** yang ingin ditekan (pisah koma, contoh: `a,d,w,s`)
3. Set **hold time** (berapa lama tombol ditahan)
4. Set **random delay** untuk variasi natural (rekomendasi: `0.5`)
5. Set **countdown** sebelum AFK mulai
6. Centang ✅ **Auto-minimize** agar keypress dikirim ke Roblox
7. Klik **MULAI AFK** atau tekan `[K]`

> ⚠️ **PENTING**: Aktifkan "Auto-minimize" agar keypress AFK masuk ke Roblox, bukan ke aplikasi ini.
> Setelah klik mulai, window akan minimize otomatis. Pastikan Roblox terbuka di taskbar.

---

### 🎯 Macro Recorder

**Merekam:**
1. Pilih apa yang ingin direkam: Mouse, Keyboard, atau keduanya
2. Klik **⏺ RECORD** atau tekan `[C]`
3. Lakukan aksi di Roblox yang ingin direkam
4. Tekan `[C]` lagi atau klik **STOP REC** untuk berhenti
5. Klik **💾 Save** untuk menyimpan ke `macro.json`

**Memutar:**
1. Klik **📂 Load** (jika menggunakan macro dari file)
2. Atur **Repeat** (0 = loop selamanya), **Jeda**, dan **Speed Multiplier**
3. Klik **▶ PLAY MACRO** atau tekan `[X]`

| Setting | Penjelasan |
|---------|-----------|
| Repeat | Berapa kali macro diulang. `0` = tak terbatas |
| Jeda repeat | Jeda antar pengulangan (detik) |
| Speed factor | Base speed. Nilai kecil = lebih lambat |
| Speed multiplier | `1.0` = normal · `2.0` = 2x lebih cepat · `0.5` = setengah |

---

### 🔔 Discord Webhook

1. Buka Discord server → **Settings** → **Integrations** → **Webhooks** → **New Webhook**
2. Copy URL webhook
3. Paste di kolom **Webhook URL** di aplikasi
4. Set interval laporan (menit)
5. Centang **Aktifkan laporan otomatis**
6. Klik **💾 Simpan**
7. Klik **📤 Test** untuk memastikan koneksi berhasil

---

### 🎨 Ganti Tema

Buka tab **Config** → bagian **TEMA APLIKASI**:
- Klik **⚡ Cyber Blue** untuk tema biru futuristik
- Klik **🐾 Kemono** untuk tema pink/ungu kemono

Aplikasi akan restart otomatis untuk menerapkan tema.

---

### ⏱ Auto-Stop Timer

- Masukkan jumlah menit di kolom **Stop setelah**
- Klik **⏱ Aktifkan**
- Countdown akan tampil di UI
- Semua proses (AFK + Macro) berhenti otomatis saat timer habis

---

### 🕐 Scheduled Start

- Masukkan jam mulai format `HH:MM` (contoh: `22:30`)
- Pilih **Target**: `afk`, `macro`, atau `keduanya`
- Klik **🕐 Set Jadwal**
- Jika waktu sudah lewat hari ini, otomatis dijadwalkan besok

---

## 📁 Struktur File

```
roblox-macro-tool/
├── roblox_macro_tool.py     # Source code utama
├── roblox_macro_tool.spec   # PyInstaller config
├── build.bat                # Build script (full)
├── build_simple.bat         # Build script (alternatif)
├── README.md                # Dokumentasi ini
├── macro_settings.json      # Disimpan otomatis saat pakai
└── macro.json               # Disimpan saat klik Save Macro
```

---

## 🛠️ Requirements

```
Python      >= 3.8
pyautogui   >= 0.9.54
keyboard    >= 0.13.5
pynput      >= 1.7.6
requests    >= 2.28.0
```

Install semua sekaligus:
```bash
pip install pyautogui keyboard pynput requests
```

---

## ❓ Troubleshooting

<details>
<summary><b>❌ AFK tidak bekerja / keystroke masuk ke aplikasi, bukan Roblox</b></summary>

**Solusi:**
1. Pastikan centang ✅ **"Auto-minimize window saat AFK"**
2. Setelah klik Mulai AFK, tunggu countdown habis — window akan minimize otomatis
3. Pastikan Roblox ada di taskbar dan tidak di-minimize sebelum AFK mulai
4. Jika masih bermasalah: jalankan aplikasi sebagai **Administrator**

</details>

<details>
<summary><b>❌ Hotkey tidak merespons</b></summary>

**Solusi:**
1. Jalankan aplikasi sebagai **Administrator** (klik kanan → Run as administrator)
2. Pastikan tidak ada aplikasi lain yang memakai hotkey yang sama
3. Coba ganti hotkey di **Config** ke tombol yang berbeda
4. Pastikan keyboard layout bukan yang menyebabkan karakter berbeda

</details>

<details>
<summary><b>❌ Error saat build .exe</b></summary>

**Solusi:**
1. Pastikan Python versi 3.8–3.11 (PyInstaller belum stabil di 3.12+)
2. Coba `build_simple.bat` sebagai alternatif
3. Jalankan manual:
```bash
pip install pyinstaller
pyinstaller --onefile --noconsole --name RobloxMacroTool roblox_macro_tool.py
```
4. Jika ada error `ModuleNotFoundError: pynput`, tambahkan:
```bash
--hidden-import pynput.keyboard._win32 --hidden-import pynput.mouse._win32
```

</details>

<details>
<summary><b>❌ Discord webhook tidak terkirim</b></summary>

**Solusi:**
1. Pastikan URL webhook benar dan tidak ada spasi
2. Klik **📤 Test** — jika gagal, cek koneksi internet
3. Pastikan webhook belum dihapus dari Discord
4. Cek apakah antivirus memblokir koneksi keluar

</details>

<details>
<summary><b>⚠️ Windows Defender / Antivirus mendeteksi sebagai virus</b></summary>

Ini adalah **false positive** yang umum terjadi pada program Python yang di-compile dengan PyInstaller. Program ini open source dan bisa kamu audit sendiri.

**Solusi:**
1. Tambahkan exception di Windows Defender untuk folder `dist/`
2. Atau jalankan langsung dari source: `python roblox_macro_tool.py`

</details>

---

## 📝 Changelog

### v5.0 — Dual Theme Update
- ✅ Tambah dual theme: Cyber Blue & Kemono
- ✅ Fix AFK — ganti pyautogui ke pynput.Controller
- ✅ Tambah auto-minimize sebelum AFK mulai
- ✅ Tambah countdown sebelum AFK
- ✅ Hotkey AFK ([K]) dan Macro ([X]) terpisah
- ✅ Restart otomatis saat ganti tema

### v4.0 — Kemono Edition
- ✅ Tema kemono
- ✅ Single page layout (tanpa tabs)
- ✅ Quick start buttons di Config
- ✅ 4 hotkey terpisah (Stop/AFK/Play/Record)

### v3.0 — Pro Tools
- ✅ Mouse Jiggler
- ✅ Auto-stop timer
- ✅ Scheduled start
- ✅ Session stats
- ✅ Window checker

### v2.0 — Single Page
- ✅ Layout tanpa tab
- ✅ Discord webhook reporter

---

## ⚠️ Disclaimer

Tool ini dibuat untuk keperluan **edukasi dan automasi pribadi**. Penggunaan tool ini sepenuhnya menjadi tanggung jawab pengguna. Selalu patuhi **Terms of Service** dari platform yang kamu gunakan.

---

## 📄 License

MIT License — bebas digunakan, dimodifikasi, dan didistribusikan.

---

<div align="center">

Made with 💜 by [rezkiplay](https://github.com/rezkiplay)

⭐ Jika berguna, kasih star ya!

</div>
