from pathlib import Path
import struct
import argparse
from PIL import Image, ImagePalette

def image_export(in_name, out_name):
    with open(in_name, "rb") as cbm:
        if in_name.stem[0] == 'E':
            pal = "E.pal"
        elif in_name.stem[:3] == "S02":
            which = int(in_name.stem[4:6])
            if which <= 8:
                pal = "S02_1.pal"
            else:
                pal = "S02_2.pal"
        else:
            pal = in_name.stem[:3] + ".pal"

        cbm.seek(4)
        width, = struct.unpack('<I', cbm.read(4))
        height, = struct.unpack('<I', cbm.read(4))
        img_size, = struct.unpack('<I', cbm.read(4))
        data = cbm.read(img_size)
        im = Image.frombytes('P', (width, height), data)

        with open(Path(in_name.parent, pal), "rb") as palette:
            pal = bytearray(palette.read())
            pal[0::3], pal[2::3] = pal[2::3], pal[0::3]
            pal = ImagePalette.ImagePalette("RGB", pal)
            im.putpalette(pal)


        if not out_name:
            out_name = Path("Exported/Cbm", in_name.stem + ".png")
            Path("Exported/Cbm").mkdir(parents = True, exist_ok = True)

        im.save(out_name)


parser = argparse.ArgumentParser()
mode = parser.add_mutually_exclusive_group(required=True)
mode.add_argument("--export", "-e", const=0, dest="mode", action="store_const", help=".cbm -> .png")
parser.add_argument("in_name", action="store")
parser.add_argument("out_name", action="store", nargs='?', const=None,
                    help="outputs to a subfolder in the working directory if not given")

argv = parser.parse_args()
if argv.mode == 0:
    image_export(Path(argv.in_name), argv.out_name)
