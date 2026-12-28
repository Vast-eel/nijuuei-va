from pathlib import Path
import struct
import argparse
from PIL import Image, ImagePalette, ImageChops

def bgr_swap(arr, delete_padding=False):
    arr = bytearray(arr)
    if delete_padding:
        del arr[3::4]
    arr[0::3], arr[2::3] = arr[2::3], arr[0::3]
    return arr

def image_export(in_name, out_name):
    with open(in_name, "rb") as file:
        if struct.unpack(">I", file.read(4))[0] != 0x4B474431: #check for "KGD1"
            raise Exception("Invalid KGD file.")

        file.seek(6)
        depth, = struct.unpack('<H', file.read(2))
        width, = struct.unpack('<I', file.read(4))
        height, = struct.unpack('<I', file.read(4))
        mask_size, = struct.unpack('<I', file.read(4))
        img_size, = struct.unpack('<I', file.read(4))

        if mask_size != 0:
            data = file.read(mask_size)
            mask = Image.frombytes('L', (width, height), data)

        if depth == 8:
            pal = bgr_swap(file.read(1024), True)
            pal = ImagePalette.ImagePalette("RGB", pal)
            data = file.read(img_size)
            im = Image.frombytes('P', (width, height), data)
            im.putpalette(pal)
        elif depth == 24:
            data = bgr_swap(file.read(img_size))
            im = Image.frombytes("RGB", (width, height), data)

        if mask_size != 0:
            im = im.convert("RGBA")
            mask = ImageChops.invert(mask)
            im.putalpha(mask)

    if not out_name:
        out_name = Path("Exported/Kgd", in_name.stem + ".png")
        Path("Exported/Kgd").mkdir(parents = True, exist_ok = True)
    im.save(out_name)


def image_import(in_name, out_name, bit_depth):
    if not out_name:
        out_name = Path("Imported/Kgd", in_name.stem + ".kgd")
        Path("Imported/Kgd").mkdir(parents = True, exist_ok = True)

    with open(out_name, "wb") as output:
        output.write(b"KGD1")
        with Image.open(in_name) as im:
            if not bit_depth:
                bpp = {
                    "RGB": 24,
                    "RGBA": 8,
                    "P": 8
                }
                bit_depth = bpp[im.mode]
            output.write(struct.pack('<H', 24))
            output.write(struct.pack('<H', bit_depth))
            output.write(struct.pack('<I', im.width))
            output.write(struct.pack('<I', im.height))
            output.write(struct.pack('<I', 0))
            output.write(struct.pack('<I', len(im.tobytes())))
            if im.palette:
                pal = bgr_swap(im.palette.tobytes())
                # this is dumb and wouldn't be needed if I didn't remove the padding bytes on export
                # idk how to get the palettes to work properly without that so it is what it is
                for i in range((len(pal) // 3) * 3, 0, -3):
                    pal[i:i] = b"\x00"
                output.write(pal)
                output.write(im.tobytes())
            else:
                data = bgr_swap(im.tobytes())
                output.write(data)
            # todo: figure out a way to split character sprites into the alpha layer and the rest
            # the graphics someone's more likely to modify like the day start cutins are fine though
            # so probably won't bother unless I'm bored

parser = argparse.ArgumentParser()
mode = parser.add_mutually_exclusive_group(required=True)
mode.add_argument("--export", "-e", const=0, dest="mode", action="store_const", help=".kgd -> .png")
mode.add_argument("--import", "-i", const=1, dest="mode", action="store_const", help=".png -> .kgd")
parser.add_argument("--bit_depth", "-bpp", action="store_true", required=False,
                    help="set bit depth for imported file (reads automatically if not given)")
parser.add_argument("in_name", action="store")
parser.add_argument("out_name", action="store", nargs='?', const=None,
                    help="outputs to a subfolder in the working directory if not given")

argv = parser.parse_args()
if argv.mode == 0:
    image_export(Path(argv.in_name), argv.out_name)
else:
    image_import(Path(argv.in_name), argv.out_name, argv.bit_depth)
