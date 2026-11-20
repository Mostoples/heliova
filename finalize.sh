#!/bin/bash
# Copy finished films/print into web/assets and make poster frames. Run after video/build_film.py + print/render_print.py
cd "$(dirname "$0")"
FF=$(python -c "import glob,os;print(glob.glob(os.path.join(os.environ['LOCALAPPDATA'],'Microsoft/WinGet/Packages/Gyan.FFmpeg*/ffmpeg-*/bin/ffmpeg.exe'))[0])")
mkdir -p web/assets/video web/assets/print web/assets/img
for l in en id; do
  [ -f video/heliova_film_$l.mp4 ] && cp video/heliova_film_$l.mp4 web/assets/video/
  [ -f video/heliova_reel_$l.mp4 ] && cp video/heliova_reel_$l.mp4 web/assets/video/
done
"$FF" -y -loglevel error -ss 9 -i video/heliova_film_en.mp4 -frames:v 1 -vf scale=1280:-2 -q:v 3 web/assets/img/film_poster.jpg
"$FF" -y -loglevel error -ss 4 -i video/heliova_reel_en.mp4 -frames:v 1 -vf scale=540:-2 -q:v 3 web/assets/img/reel_poster.jpg
cp print/heliova_poster.pdf print/heliova_brochure.pdf web/assets/print/
python -c "from PIL import Image;im=Image.open('print/heliova_poster.png');im.thumbnail((1400,1980));im.convert('RGB').save('web/assets/print/heliova_poster.jpg',quality=85)"
du -sh web
