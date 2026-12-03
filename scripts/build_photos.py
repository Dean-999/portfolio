"""Resize the original photos into web-sized copies under photos/<entry>/.

Each photo becomes NN.jpg (long edge 1600 px, for the full-screen viewer) and
NN-t.jpg (320 px tall, for the strip on the page). Saving through Pillow drops
all EXIF data, so phone GPS locations never reach the public site.

Edit GALLERIES to add or reorder photos, then run from the repository root:
    python3 scripts/build_photos.py /path/to/originals
The page markup in the HTML files is edited by hand to match.

The IntelliRock video (photos/intellirock/build.mp4 and its build-t.jpg poster)
was made once with ffmpeg; -map_metadata -1 drops its location data:
    ffmpeg -i Project.MOV -map 0:v:0 -map 0:a:0 -map_metadata -1 -vf scale=-2:720,fps=30
           -c:v libx264 -crf 27 -preset slow -pix_fmt yuv420p -c:a aac -b:a 96k
           -movflags +faststart photos/intellirock/build.mp4
"""
import sys
from pathlib import Path

from PIL import Image, ImageOps

GALLERIES = {
    "red-panda": ["Internship1.JPG", "Zoo2.png", "Internship2.JPG", "Zoo3.png",
                  "Internship3.JPG", "Zoo1.png", "Internship4.JPG"],
    "intellirock": ["Project1.png", "Project14.JPEG", "Project5.png", "Project2.png",
                    "Project3.png", "Project7.png", "Project6.png", "Project4.png",
                    "Project12.png", "Project13.png", "Project10.png", "Project11.png",
                    "Project8.png", "Project9.png"],
    "ftc-darbots": ["Robotics3.jpg", "Robotics1.jpg", "Robotics4.png", "Robotics2.JPG",
                    "Robotics6.png", "Robotics7.JPG", "Robotics5.png", "Robotics8.JPG"],
    "math-team": ["Math5.JPG", "Math6.JPG", "Math4.png", "Math1.png", "Math3.png", "Math2.png"],
    "science-club": ["Science1.JPG"],
    "swimming": ["Swim10.jpg", "Swim4.jpg", "Swim9.jpg", "Swim2.JPG", "Swim1.jpg",
                 "Swim3.jpg", "Swim11.JPG", "Swim5.png"],
    "tele": ["TELE2.PNG", "TELE1.PNG", "TELE3.JPG"],
    "repo-curator": ["Repo-Curator1.jpeg", "Repo-Curator5.jpeg", "Repo-Curator3.jpeg",
                     "Repo-Curator4.jpeg", "Repo-Curator2.jpeg"],
}

src = Path(sys.argv[1])
out_root = Path(__file__).resolve().parent.parent / "photos"
for slug, names in GALLERIES.items():
    out = out_root / slug
    for old in out.glob("[0-9]*.jpg"):
        old.unlink()
    out.mkdir(parents=True, exist_ok=True)
    for i, name in enumerate(names, 1):
        im = ImageOps.exif_transpose(Image.open(src / name)).convert("RGB")
        full = im.copy()
        full.thumbnail((1600, 1600), Image.LANCZOS)
        full.save(out / f"{i:02d}.jpg", quality=80, optimize=True, progressive=True)
        thumb = im.copy()
        thumb.thumbnail((10_000, 320), Image.LANCZOS)
        thumb.save(out / f"{i:02d}-t.jpg", quality=76, optimize=True, progressive=True)
        print(f"photos/{slug}/{i:02d}.jpg  {thumb.width}x{thumb.height}  <- {name}")
