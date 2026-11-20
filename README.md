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
firebase deploy --only hosting                  # deploy (project: heliova-id)
```

## Asumsi yang perlu dicek tim
- **Angka performa adalah target desain/simulasi, bukan hasil uji lapangan:** 250 W_e + 450 W_th per pod, ~200 suns, efisiensi gabungan 72%, ±0,1°, biaya ≈ Rp 6,5 jt/pod, CO₂ 0,55 t/pod/tahun. Sesuaikan dengan data prototipe nyata.
- Fakta latar: iradiasi rata-rata Indonesia ±4,8 kWh/m²/hari (ESDM), 17.000+ pulau, PLTS CSP komersial umumnya >50 MW.
- Placeholder yang perlu diisi: nama anggota, institusi, dan kontak (poster, brosur, footer web).
- Data di app adalah simulasi (mode demo) dan diberi label "DEMO MODE".
