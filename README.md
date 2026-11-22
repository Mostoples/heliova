# Heliova — paket lomba I2ASPO 2026

**Heliova: An AIoT-Enabled Plug-and-Play Concentrated Solar Power System with Modular Scalability for Smart and Affordable Renewable Energy**

Semua visual dihasilkan oleh skrip (Blender CLI, Playwright, FFmpeg, PIL), sehingga revisi cukup dengan mengubah konstanta lalu menjalankan ulang.

## Isi
| Folder / file | Isi |
|---|---|
| `web/index.html` | Landing page: hero video loop + HUD live, ticker, exploded view yang di-scrub dengan scroll, hex builder interaktif, iframe dashboard, film, spesifikasi, FAQ. Tersedia EN/ID. |
| `web/app.html` | Web app/dashboard (mode demo): Overview, Digital twin 3D (GLB), Array (simulasi plug-and-play), AI forecast + kamera langit, Maintenance, dan asisten "Helio". PWA. |
| `blender/heliova.py` | Model parametrik Heliova Pod (`DIM`) beserta semua shot sinematik dan still. |
| `blender/render_all.sh` | Render semua still dan sequence (auto-resume). |
| `blender/make_assets.py` | Mengubah hasil render menjadi aset web (jpg/webp, sequence scroll, loop.mp4) dan aset cetak. |
| `video/build_film.py` | Film 16:9 dan reel 9:16 (EN/ID) dengan musik synth bebas lisensi. |
| `print/poster.html` → `heliova_poster.pdf/png` | Poster A2 (2100×2970 CSS px, PNG 4200×5940). |
| `print/brochure.html` → `heliova_brochure.pdf` | Brosur trifold A4 landscape, 2 halaman. |

## Perintah build ulang
```bash
bash blender/render_all.sh                      # render 3D (±1 jam, RTX 3070 Ti)
python blender/make_assets.py                   # aset web
python blender/serve.py web                     # server lokal :8765 (MIME benar)
python video/build_film.py en all               # film + reel EN (butuh server)
python video/build_film.py id all               # versi ID
python print/shot_app.py                        # screenshot app untuk cetak
python print/render_print.py                    # poster + brosur
firebase deploy --only hosting                  # deploy (project: heliova-apps)
```


## v2 — Parabolic trough (desain aktif)
Desain produk sekarang berupa **modul parabolic trough** plug-and-play (2,4 × 1,4 m, ~32× line focus, tracking satu sumbu) dengan **Heliova Core** (AIoT + LiFePO₄ + tangki PCM) di ujung tiap baris. Desain pod heksagonal v1 tetap ada di `blender/heliova.py` sebagai arsip.

| File | Isi |
|---|---|
| `blender/trough.py` | Model trough parametrik, 11 shot sinematik (intro/outro logo 3D, dawn, glide, tube, track, explode, plug, field, hero, loop) + still. |
| `blender/render_v2.sh` | Render semua shot + still v2 ke `renders/v2/` (auto-resume). |
| `blender/make_assets2.py` | Render v2 → aset web/cetak + posisi label anatomi. |
| `video/build_film2.py` | Film sinematik v2 (≈50 s) + reel 9:16 (≈21 s), EN/ID, dengan bloom, grain, glow matahari, musik + SFX. |
| `blender/update_v2_*.py` | Skrip satu kali yang mengganti teks web/app/cetak ke desain trough. |

```bash
bash blender/render_v2.sh                 # ±3 jam di RTX 3070 Ti
python blender/make_assets2.py
python blender/serve.py web               # lalu, di terminal lain:
python video/build_film.py en app && python video/build_film.py id app
python video/build_film2.py en all && python video/build_film2.py id all
python print/shot_app.py && python print/render_print.py
```
Angka v2 (target desain, bukan hasil uji): 500 W<sub>e</sub> + 1,3 kW<sub>th</sub> per modul, ≈55% surya-ke-energi berguna, ≈ Rp 9 jt/modul, ≈1,2 t CO₂/modul/tahun.

## Asumsi yang perlu dicek tim
- **Angka performa adalah target desain/simulasi, bukan hasil uji lapangan.** v2 (aktif): 500 W_e + 1,3 kW_th per modul trough, ~32× line focus, ≈55% surya-ke-energi berguna, ±0,1°, ≈ Rp 9 jt/modul, ≈1,2 t CO₂/modul/tahun. (v1 pod, arsip: 250 W_e + 450 W_th, ~200 suns.) Sesuaikan dengan data prototipe nyata.
- Fakta latar: iradiasi rata-rata Indonesia ±4,8 kWh/m²/hari (ESDM), 17.000+ pulau, PLTS CSP komersial umumnya >50 MW.
- Placeholder yang perlu diisi: nama anggota, institusi, dan kontak (poster, brosur, footer web).
- Data di app adalah simulasi (mode demo) dan diberi label "DEMO MODE".
