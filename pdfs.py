"""Turn a day's carousel slides into the cheat-sheet PDF that the auto-DM sends.
Usage: python pdfs.py <slides_dir> <day> <out.pdf>   (CTA slide is left out)"""
import glob
import json
import os
import sys

from PIL import Image


def make(slides_dir, day, out_pdf):
    car = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "content", "series30", "carousel", f"{day}.json"),
                         encoding="utf-8"))
    files = sorted(glob.glob(os.path.join(slides_dir, f"{day}_slide*.jpg")))
    keep = [f for f, s in zip(files, car["slides"]) if s["kind"] != "cta"]
    ims = [Image.open(f).convert("RGB") for f in keep]
    ims[0].save(out_pdf, save_all=True, append_images=ims[1:], resolution=150)
    print("[PDF]", out_pdf, len(ims), "pages")
    return out_pdf




def make_tips(slides_dir, name, out_pdf):
    """PDF from a v2 'Tips' carousel (content/carousels/<name>.json), CTA slide left out."""
    car = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "content", "carousels", f"{name}.json"),
                         encoding="utf-8"))
    files = sorted(glob.glob(os.path.join(slides_dir, f"{name}_slide*.jpg")))
    keep = [f for f, s in zip(files, car["slides"]) if s["kind"] != "cta"]
    ims = [Image.open(f).convert("RGB") for f in keep]
    ims[0].save(out_pdf, save_all=True, append_images=ims[1:], resolution=150)
    print("[PDF]", out_pdf, len(ims), "pages")
    return out_pdf


if __name__ == "__main__":
    if sys.argv[1] == "tips":
        make_tips(*sys.argv[2:5])
    else:
        make(*sys.argv[1:4])
