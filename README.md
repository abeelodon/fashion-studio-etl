<div align="center">

# 🛍️ Fashion Studio ETL Pipeline

**Pipeline ETL Data Kompetitor Fashion Berbasis Python**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Google Sheets](https://img.shields.io/badge/Google_Sheets-34A853?style=for-the-badge&logo=google-sheets&logoColor=white)
![BeautifulSoup](https://img.shields.io/badge/BeautifulSoup4-59666C?style=for-the-badge&logo=python&logoColor=white)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)

Sistem ETL end-to-end yang mengekstrak data produk dari website kompetitor fashion, membersihkan data, lalu memuatnya ke **CSV**, **Google Sheets**, dan **PostgreSQL** secara otomatis.

</div>

---

## 📋 Daftar Isi

- [Gambaran Umum](#-gambaran-umum)
- [Alur Pipeline](#-alur-pipeline)
- [Teknologi](#-teknologi)
- [Struktur Folder](#-struktur-folder)
- [Detail Setiap Tahap](#-detail-setiap-tahap)
- [Skema Data](#-skema-data)
- [Instalasi & Setup](#-instalasi--setup)
- [Menjalankan Pipeline](#-menjalankan-pipeline)
- [Menjalankan Tests](#-menjalankan-tests)
- [Output & Tujuan Data](#-output--tujuan-data)
- [Status Pengembangan](#-status-pengembangan)

---

## 🌟 Gambaran Umum

Fashion Studio ETL Pipeline adalah program otomasi pengumpulan data kompetitor dari website [fashion-studio.dicoding.dev](https://fashion-studio.dicoding.dev). Data mentah di-scrape dari hingga **50 halaman**, dibersihkan dan dikonversi, lalu disimpan ke tiga destinasi sekaligus.

> Project ini merupakan submission **Fundamental Pemrosesan Data** yang mengimplementasikan pipeline ETL lengkap dengan unit testing dan coverage report.

---

## 🔄 Alur Pipeline

```
Website fashion-studio.dicoding.dev (50 halaman)
              │
              ▼
      [1] EXTRACT
  Scraping produk per halaman
  (Title, Price, Rating, Colors, Size, Gender, Timestamp)
              │
              ▼
      [2] TRANSFORM
  • Hapus baris tidak valid
  • Konversi harga USD → IDR (× 16.000)
  • Ekstrak nilai numerik (rating, jumlah warna)
  • Bersihkan prefiks kolom (Size, Gender)
  • Hapus null & duplikat
  • Perbaiki tipe data
              │
              ▼
      [3] LOAD
  ┌───────────┬────────────────┬────────────────┐
  │           │                │                │
 CSV    Google Sheets      PostgreSQL
products.csv  Spreadsheet     Tabel 'products'
```

---

## 🛠️ Teknologi

| Bagian | Teknologi |
|---|---|
| Web Scraping | `requests` ~2.32, `beautifulsoup4` ~4.12 |
| Transformasi Data | `pandas` ~2.2 |
| Database | `sqlalchemy` ~2.0, `psycopg2-binary` ~2.9 |
| Google Sheets API | `google-auth` ~2.36, `google-api-python-client` ~2.152 |
| Testing | `pytest-cov` ~6.0 |
| Automasi (opsional) | `python-crontab` ~3.2 |

---

## 📁 Struktur Folder

```
Submission Fundamental Pemrosesan Data/
│
├── main.py                    # Entry point — orkestrasi penuh pipeline ETL
│
├── utils/
│   ├── extract.py             # Logika scraping web (requests + BeautifulSoup)
│   ├── transform.py           # Pembersihan & transformasi data (pandas)
│   └── load.py                # Pemuatan ke CSV, Google Sheets, PostgreSQL
│
├── tests/
│   ├── test_extract.py        # Unit test modul extract
│   ├── test_transform.py      # Unit test modul transform
│   └── test_load.py           # Unit test modul load
│
├── google-sheets-api.json     # Service Account credentials (jangan di-push!)
├── products.csv               # Output CSV (di-generate setelah pipeline jalan)
├── requirements.txt           # Daftar dependency Python
└── submission.txt             # Referensi perintah cepat
```

---

## 🔍 Detail Setiap Tahap

### 📥 Extract — `utils/extract.py`

Mengambil data produk dari halaman 1 hingga 50 website target menggunakan `requests.Session`.

| Fungsi | Kegunaan |
|---|---|
| `fetch_page(url, session)` | Ambil satu halaman, kembalikan objek `BeautifulSoup`. Return `None` jika error. |
| `extract_products(soup, timestamp)` | Parse kartu produk dari HTML. Ekstrak 7 field per produk. |
| `scrape_main(url, start_page)` | Scraper utama. Iterasi halaman 1–50, berhenti otomatis jika halaman kosong. |

**Pola URL:**
```
Halaman 1 : https://fashion-studio.dicoding.dev
Halaman N : https://fashion-studio.dicoding.dev/page{N}
```

**Data mentah yang diambil (contoh):**
```python
{
    "Title":     "T-shirt Oversize",
    "Price":     "25.00",              # string USD (atau "Price Unavailable")
    "Rating":    "4.5 / 5",            # string dengan skala
    "Colors":    "3 Colors",           # string dengan satuan
    "Size":      "Size: M",            # string dengan prefiks
    "Gender":    "Gender: Men",        # string dengan prefiks
    "Timestamp": "2025-01-01T00:00:00"
}
```

---

### 🔧 Transform — `utils/transform.py`

Menjalankan 10 langkah pembersihan berurutan menggunakan pandas.

| # | Fungsi | Yang Dilakukan |
|---|---|---|
| 1 | `create_dataframe()` | Konversi list dict → `pandas.DataFrame` |
| 2 | `remove_invalid_rows()` | Hapus `"Unknown Product"`, `"Invalid Rating / 5"`, `"Price Unavailable"`, dan `None` |
| 3 | `clean_price()` | Konversi harga: string USD → float IDR `(× 16.000)` |
| 4 | `clean_rating()` | Ekstrak angka dari `"4.8 / 5"` → `4.8` (float) |
| 5 | `clean_colors()` | Ekstrak angka dari `"3 Colors"` → `3` (int) |
| 6 | `clean_size()` | Hapus prefiks: `"Size: M"` → `"M"` |
| 7 | `clean_gender()` | Hapus prefiks: `"Gender: Men"` → `"Men"` |
| 8 | `remove_nulls()` | Drop baris yang masih punya nilai `NaN` |
| 9 | `remove_duplicates()` | Drop baris duplikat |
| 10 | `fix_dtypes()` | Pastikan tipe data benar untuk setiap kolom |

> 💱 **Kurs konversi:** `1 USD = Rp 16.000`

---

### 📤 Load — `utils/load.py`

Muat DataFrame bersih ke tiga destinasi. Setiap destinasi ditangani secara **independen** — jika satu gagal, proses tetap lanjut ke destinasi berikutnya.

| Fungsi | Destinasi | Perilaku |
|---|---|---|
| `save_to_csv()` | `products.csv` | Simpan tanpa index |
| `save_to_google_sheets()` | Google Sheets | Clear dulu, lalu tulis ulang dari awal |
| `save_to_postgresql()` | Tabel `products` | Replace tabel jika sudah ada (`if_exists="replace"`) |
| `load()` | Ketiga di atas | Fault-tolerant: error satu tidak stop yang lain |

---

## 🗂️ Skema Data

Skema DataFrame setelah transformasi selesai:

| Kolom | Tipe | Deskripsi | Contoh |
|---|---|---|---|
| `Title` | `str` | Nama produk | `"T-shirt Oversize"` |
| `Price` | `float` | Harga dalam IDR | `400000.0` |
| `Rating` | `float` | Rating produk (skala 5) | `4.5` |
| `Colors` | `int64` | Jumlah varian warna | `3` |
| `Size` | `str` | Ukuran yang tersedia | `"M"` |
| `Gender` | `str` | Target gender | `"Men"` |
| `Timestamp` | `str` | Waktu scraping (ISO 8601) | `"2025-01-01T00:00:00"` |

---

## 🚀 Instalasi & Setup

### Prasyarat

Pastikan sudah terinstall:
- Python **3.9+**
- PostgreSQL (lokal atau remote)
- Google Cloud Service Account dengan Sheets API & Drive API aktif

### 1. Clone / Download Project

```bash
git clone <url-repo>
cd "Submission Fundamental Pemrosesan Data"
```

### 2. Buat & Aktifkan Virtual Environment

```bash
# Buat virtual environment
python -m venv venv

# Aktifkan (Windows)
venv\Scripts\activate

# Aktifkan (macOS/Linux)
source venv/bin/activate
```

### 3. Install Dependency

```bash
pip install -r requirements.txt
```

### 4. Setup PostgreSQL

Buat database terlebih dahulu:

```sql
CREATE DATABASE fashion_db;
```

Format connection string yang digunakan:

```
postgresql://<username>:<password>@localhost:5432/fashion_db
```

> ⚠️ Jangan pernah menulis kredensial asli di kode. Gunakan file `.env` (lihat langkah berikutnya).

### 5. Konfigurasi Environment Variables

Buat file `.env` di root project dan isi dengan variabel berikut:

```env
# PostgreSQL
DB_URL=postgresql://<username>:<password>@localhost:5432/fashion_db

# Google Sheets
SPREADSHEET_ID=<spreadsheet_id_kamu>
SHEET_NAME=products
SERVICE_ACCOUNT_FILE=google-sheets-api.json
```

> 💡 Install `python-dotenv` dan load `.env` di awal program:
> ```bash
> pip install python-dotenv
> ```
> ```python
> from dotenv import load_dotenv
> import os
> load_dotenv()
> db_url = os.getenv("DB_URL")
> ```

### 6. Setup Google Sheets API

<details>
<summary><b>Langkah-langkah konfigurasi Google Sheets API</b></summary>

1. Buka [Google Cloud Console](https://console.cloud.google.com/)
2. Buat project baru atau pilih yang sudah ada
3. Aktifkan **Google Sheets API** dan **Google Drive API**
4. Buat **Service Account** → Generate JSON key
5. Rename file JSON menjadi `google-sheets-api.json` dan letakkan di root project
6. Share Google Sheet kamu ke email Service Account (akses **Editor**)

</details>

Target spreadsheet sudah dikonfigurasi di `utils/load.py`:

```python
SPREADSHEET_ID = "1Z5GWMZK9ce5TCoIPgBU9-cU8FDuz_DDNtz32KmVUnww"
SHEET_NAME     = "products"
```

---

## ▶️ Menjalankan Pipeline

```bash
python main.py
```

**Contoh output:**

```
==================================================
ETL Pipeline - Fashion Studio Competitor Data
==================================================

[1/3] Extracting data...
Scraping page 1: https://fashion-studio.dicoding.dev
  Found 20 products. Total so far: 20
Scraping page 2: https://fashion-studio.dicoding.dev/page2
  Found 20 products. Total so far: 40
...
Extraction complete. Raw records: 1000

[2/3] Transforming data...
Transformation complete. Total clean rows: 978

[3/3] Loading data...
Data saved to CSV: products.csv (978 rows)
Data saved to Google Sheets: 978 rows
Data saved to PostgreSQL: 978 rows in table 'products'

==================================================
ETL Pipeline finished successfully!
==================================================
```

---

## 🧪 Menjalankan Tests

```bash
# Jalankan semua unit test
python -m pytest tests

# Jalankan dengan output verbose
python -m pytest tests -v

# Jalankan dengan laporan coverage
coverage run -m pytest tests
coverage report

# Generate laporan coverage dalam format HTML
coverage run -m pytest tests
coverage html
```

**Cakupan unit test:**

| Modul | File Test | Yang Diuji |
|---|---|---|
| `utils/extract.py` | `tests/test_extract.py` | `fetch_page`, `extract_products`, `scrape_main` — success & error cases |
| `utils/transform.py` | `tests/test_transform.py` | Semua fungsi cleaning, validasi dtype, pipeline `transform()` penuh |
| `utils/load.py` | `tests/test_load.py` | CSV, Google Sheets, PostgreSQL — success, error handling, fault-tolerance `load()` |

<details>
<summary><b>Detail test cases per modul</b></summary>

**test_extract.py**
- `fetch_page`: sukses, `RequestException`, `GeneralException`, parse error
- `extract_products`: return list, jumlah produk, kelengkapan field, title/price/timestamp, empty soup, select error, harga tidak tersedia
- `scrape_main`: return list, kumpulkan produk, `RequestException`, `GeneralException`, multi-halaman

**test_transform.py**
- `create_dataframe`: return DataFrame, kolom benar, empty list → None, None → None
- `clean_price`: konversi ke float, dikalikan exchange rate, error handling
- `clean_rating`: ekstrak float, string invalid, error handling
- `clean_colors`: ekstrak int, error handling
- `clean_size` & `clean_gender`: hapus prefiks, error handling
- `remove_invalid_rows`: hapus "Unknown Product", hapus None price, error handling
- `remove_nulls` & `remove_duplicates`: validasi penghapusan, error handling
- `fix_dtypes`: validasi semua tipe, error handling
- `transform()`: return DataFrame, hapus invalid, no nulls, harga IDR, empty/None/error → None

**test_load.py**
- `save_to_csv`: dipanggil sekali, raise exception saat error
- `save_to_google_sheets`: sukses, file tidak ada, API error
- `save_to_postgresql`: sukses, connection error, insert error
- `load()`: panggil ketiga fungsi, lanjut jika CSV/GS/PG gagal

</details>

---

## 📦 Output & Tujuan Data

| Destinasi | Detail |
|---|---|
| **CSV** | `products.csv` di root project |
| **Google Sheets** | [Buka Spreadsheet](https://docs.google.com/spreadsheets/d/1Z5GWMZK9ce5TCoIPgBU9-cU8FDuz_DDNtz32KmVUnww/edit) |
| **PostgreSQL** | Tabel `products` · database `fashion_db` · `localhost:5432` |

---

## 📊 Status Pengembangan

| Fitur | Status |
|---|---|
| Web scraping multi-halaman (50 halaman) | ✅ |
| Transformasi & pembersihan data | ✅ |
| Konversi harga USD → IDR | ✅ |
| Load ke CSV | ✅ |
| Load ke Google Sheets | ✅ |
| Load ke PostgreSQL | ✅ |
| Fault-tolerant multi-destination load | ✅ |
| Unit test Extract | ✅ |
| Unit test Transform | ✅ |
| Unit test Load | ✅ |
| Coverage report | ✅ |

---

## 🔒 Catatan Keamanan

File yang **JANGAN** di-push ke repository:

```
.env                       # Semua kredensial & environment variables
google-sheets-api.json     # Service Account credentials Google
```

Pastikan `.gitignore` kamu sudah mengandung baris berikut:

```gitignore
.env
google-sheets-api.json
```

> ✅ Hanya file `.env.example` (berisi placeholder, tanpa nilai asli) yang boleh di-push sebagai referensi untuk kontributor lain.

---

<div align="center">

Dibuat dengan ❤️ untuk submission **Fundamental Pemrosesan Data** · Dicoding Indonesia

</div>
