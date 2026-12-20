# Simulator Cache Memory: Direct-Mapped vs 2-Way Set-Associative dengan Prefetcher Confidence

Ulangan Akhir Semester Organisasi dan Arsitektur Komputer, Informatika, Fakultas Teknik, Universitas Bengkulu.

Kelompok 7 (Cache Memory). Anggota: Zora Ghaziyah Wanie (G1A025027), Atiqah Najla Fadhilah Rachman (G1A025055), Ahmad Ali (G1A025057).

## Ringkasan

Simulasi berbasis jejak alamat (trace-driven) untuk membandingkan empat desain cache dengan kapasitas dan ukuran blok yang sama:

| Desain | Keterangan |
|---|---|
| Baseline | Direct-mapped, 64 set, 1 way |
| Alternatif | 2-way set-associative, 32 set, penggantian LRU |
| Pembanding | 2-way set-associative + prefetch buta (selalu prefetch blok berikutnya) |
| Usulan | 2-way set-associative + prefetcher confidence |

Kontribusi desain orisinal kelompok: prefetcher sekuensial berbasis confidence counter. Prefetch hanya dikeluarkan setelah terlihat minimal dua miss pada blok yang tepat berurutan, sehingga akses acak tidak memicu prefetch. Hasil revisi (kebijakan `tolerant`) membuat satu gangguan akses acak hanya menurunkan counter satu tingkat, tidak mereset ke nol seperti versi awal (kebijakan `reset`).

## Asumsi dan batas model

- Parameter: cache 1 KB, blok 16 B (konstanta `SIZE` dan `BLOCK` di `run_experiment.py`). Alamat berupa bilangan bulat tanpa batas lebar bit.
- Hanya tag, hit, dan miss yang dimodelkan. Isi data, write policy (semua akses diperlakukan sebagai baca), bus, memori utama, dan hierarki lebih dari satu level tidak dimodelkan.
- Waktu dinyatakan dalam siklus relatif (hit time 1, miss penalty 20). Ini asumsi model, bukan hasil pengukuran, dan tidak boleh dibaca sebagai waktu fisik.
- Latensi prefetch dianggap tersembunyi (selesai sebelum akses berikutnya). Karena asumsi ini menguntungkan prefetch, biayanya dilaporkan lewat metrik trafik memori (jumlah miss ditambah jumlah prefetch).
- Penggantian LRU. Blok hasil prefetch dimasukkan di posisi MRU, sehingga prefetch yang salah dapat mengusir blok yang berguna.
- Workload berupa trace sintetis, bukan program nyata. Hanya satu konfigurasi utama yang diuji, dan prefetcher hanya mendeteksi pola sekuensial (stride satu blok).

## Struktur berkas

| Berkas | Fungsi |
|---|---|
| `cache.py` | Kelas `Cache` (1 way = direct-mapped), LRU, pencacah hit/miss/prefetch, `stats()` untuk hit rate, AMAT, akurasi prefetch, dan trafik memori |
| `prefetcher.py` | Kelas `ConfidencePrefetcher` dengan kebijakan `reset` (v1) dan `tolerant` (v2) |
| `workloads.py` | Pembangkit workload: sekuensial, acak, konflik, dan campuran |
| `run_experiment.py` | Menjalankan eksperimen, mencetak tabel, dan menulis CSV ke `results/` |
| `simulasi.py` | Program demo interaktif berbasis menu |
| `make_figures.py` | Membuat diagram blok, flowchart, dan grafik hasil dari `results/*.csv` ke folder `figures/` |
| `test_cache.py` | 9 uji fungsional, termasuk kasus batas |
| `results/` | `results.csv`, `revisi_campuran.csv`, dan `threshold_sweep.csv` |
| `figures/` | Gambar untuk laporan dan slide (PNG), lihat bagian Diagram dan gambar |

## Cara menjalankan

Membutuhkan Python 3 (disarankan 3.8 atau lebih baru). Simulator (`cache.py`, `prefetcher.py`, `workloads.py`, `run_experiment.py`, `simulasi.py`, `test_cache.py`) hanya memakai pustaka standar. `matplotlib` hanya diperlukan untuk `make_figures.py` (`pip install matplotlib`).

```bash
python test_cache.py        # uji fungsional, harus berakhir "9 skenario lulus"
python run_experiment.py    # eksperimen, mencetak tiga tabel dan mengisi results/
python simulasi.py          # demo interaktif
python make_figures.py      # membuat diagram dan grafik ke figures/ (jalankan setelah run_experiment.py)
```

Jalankan di terminal dari dalam folder proyek. `simulasi.py` memakai `input()`, jadi tidak bisa dijalankan lewat panel Output Code Runner. Di dalam simulasi, ketik `b` untuk kembali satu langkah dan `0` di menu awal untuk keluar. Jika perintah `python` tidak dikenal, gunakan `python3`.

Hasil dapat diulang: workload acak memakai seed tetap (42 untuk workload acak, 7 untuk workload campuran, di `workloads.py`). Satu-satunya bagian yang berubah setiap dijalankan adalah workload Random Access pada `simulasi.py`.

## Diagram dan gambar

Semua gambar dibuat oleh `make_figures.py` dan disimpan di `figures/`. Grafik dibaca langsung dari file CSV di `results/`, sehingga angkanya selalu sama dengan hasil eksperimen.

| Gambar | Isi |
|---|---|
| `diagram_blok.png` | Diagram blok cache: pemecah alamat, set, komparator tag, penggantian blok, memori utama, dan prefetcher (desain usulan) |
| `flowchart_akses.png` | Flowchart satu akses cache (jalur hit dan miss) |
| `flowchart_prefetcher.png` | Flowchart `train()` prefetcher confidence, termasuk kebijakan `tolerant` |
| `hasil_eksperimen.png` | Hit rate dan trafik memori untuk empat desain pada tiga workload |
| `hasil_revisi.png` | Perbandingan v1 (reset) dan v2 (tolerant) pada workload campuran |

digram_blok

![image alt](https://github.com/zoraghaziyah-ui/UAS-Oarkom-Kelompok-7-/blob/main/Oarkom%20Diagram/diagram_blok.png?raw=true)

flowchart_akses

![image alt](https://github.com/zoraghaziyah-ui/UAS-Oarkom-Kelompok-7-/blob/main/Oarkom%20Diagram/flowchart_akses.png?raw=true)

flowchart_prefetcher

![image alt](https://github.com/zoraghaziyah-ui/UAS-Oarkom-Kelompok-7-/blob/main/Oarkom%20Diagram/flowchart_prefetcher.png?raw=true)

hasil_eksperimen

![image alt](https://github.com/zoraghaziyah-ui/UAS-Oarkom-Kelompok-7-/blob/main/Oarkom%20Diagram/hasil_eksperimen.png?raw=true)

hasil_revisi

![image alt](https://github.com/zoraghaziyah-ui/UAS-Oarkom-Kelompok-7-/blob/main/Oarkom%20Diagram/hasil_revisi.png?raw=true)

## Workload

| Workload | Definisi |
|---|---|
| Sekuensial | Baca array 16 KB berurutan per kata (stride 4 B), 4096 akses |
| Acak | 4096 akses acak seragam per kata pada region 64 KB (64 kali ukuran cache), seed 42 |
| Konflik | Bergantian membaca `a[i]` dan `b[i]`, dengan `b = a + 1024 B` (index sama pada direct-mapped), 8 elemen, 200 iterasi (3200 akses) |
| Campuran | Scan sekuensial 4096 akses yang disisipi akses acak dengan probabilitas noise 0 sampai 0,4, seed 7 (dipakai untuk uji revisi) |

Ringkasan hasil pada tiga workload utama:

| Workload | Baseline DM | 2-way LRU | Prefetch buta | Usulan |
|---|---|---|---|---|
| Sekuensial (hit rate) | 0,750 | 0,750 | 1,000 | 0,999 |
| Acak (hit rate) | 0,013 | 0,013 | 0,015 | 0,013 |
| Acak (trafik memori, blok) | 4043 | 4042 | 8056 | 4042 |
| Konflik (hit rate) | 0,000 | 0,999 | 0,999 | 0,999 |

## Revisi berbasis bukti

Versi awal prefetcher (`policy="reset"`) mereset confidence ke nol pada setiap miss yang tidak berurutan. Pada workload campuran dengan noise 0,10, hasilnya hit rate hanya 0,753 (AMAT model 5,94 siklus) karena stream sekuensial harus dipelajari ulang setelah setiap gangguan. Kebijakan diubah menjadi `policy="tolerant"`: satu gangguan hanya menurunkan confidence satu tingkat dan pointer stream tidak digeser. Hasilnya hit rate naik menjadi 0,879 (AMAT model 3,43 siklus) dengan akurasi prefetch tetap sekitar 0,999 dan trafik memori hanya naik satu blok (1352 menjadi 1353). Data lengkap ada di `results/revisi_campuran.csv`. Kedua versi tetap tersedia lewat parameter `policy`, dan uji nomor 9 memeriksa perbedaannya.

Keterbatasan yang tercatat: pada noise 0,4 kedua versi hampir tidak melakukan prefetch, sehingga prefetch buta menang pada hit rate (0,596 dibanding 0,454) dengan biaya trafik memori yang jauh lebih besar (3892 dibanding 2246 blok).

## Penggunaan AI

Asisten AI generatif (Claude) digunakan secara terbatas untuk membantu proses debugging kode dan pengujian. Seluruh keluaran diverifikasi dengan menjalankan ulang 9 uji fungsional dan eksperimen, serta menyamakan angka pada laporan dengan hasil eksekusi program. [Isi: rincian bagian debugging yang dibantu AI dan bagian yang dikerjakan sendiri oleh tiap anggota.].
