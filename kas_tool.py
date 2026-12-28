import argparse
import struct
from PIL import Image, ImagePalette
from pathlib import Path

def image_export(in_name, out_name):
    if not out_name:
        out_name = Path("Exported/Kas")
    Path(out_name).mkdir(parents = True, exist_ok = True)

    with open(in_name, "rb") as file:
        if struct.unpack(">I", file.read(4))[0] != 0x4B415331: #check for "KAS1"
            raise Exception("Invalid KAS file.")

        file.seek(4)
        width, = struct.unpack('<I', file.read(4))
        height, = struct.unpack('<I', file.read(4))
        depth, = struct.unpack('<H', file.read(2))
        frame_count, = struct.unpack('<H', file.read(2))
        img_size, = struct.unpack('<I', file.read(4))
        file.read(4)
        pal = bytearray(file.read(1024))
        # the palette is BGR with a padding byte after every entry for some reason
        # that or it's supposed to be for alpha but nothing in these files is ever transparent
        # either way I just delete every 4th byte because its easier to deal with lol
        del pal[3::4]
        pal[0::3], pal[2::3] = pal[2::3], pal[0::3]
        pal = ImagePalette.ImagePalette("RGB", pal)
        bullshit_size, = struct.unpack('<I', file.read(4))
        file.read(bullshit_size)
        if depth == 8:
            for i in range(frame_count):
                data = file.read(img_size)
                im = Image.frombytes('L', (width, height), data)
                im.putpalette(pal)
                outp = Path(out_name, in_name.stem + "_" + str(i) + ".png")
                im.save(outp)

parser = argparse.ArgumentParser()
parser.add_argument("in_name", action="store")
parser.add_argument("out_name", action="store", nargs='?', const=None,
                    help="outputs to a subfolder in the working directory if not given")

argv = parser.parse_args()
image_export(Path(argv.in_name), argv.out_name)
