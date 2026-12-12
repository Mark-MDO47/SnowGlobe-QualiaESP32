"""
expand_pic.py - add black border around an image
https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32
"""
import argparse
from pathlib import Path
import argparse
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

# Register HEIC/HEIF support with Pillow
register_heif_opener()


def extend_image(image_path_str: str, percentage: int) -> None:
    if percentage < 0:
        raise ValueError("Percentage must be a non-negative integer.")

    input_path = Path(image_path_str)
    if not input_path.is_file():
        raise FileNotFoundError(f"Image file not found: {input_path}")

    with Image.open(input_path) as img:
        # Apply EXIF orientation so iPhone photos keep their upright rotation
        img = ImageOps.exif_transpose(img)

        width, height = img.size

        # Calculate padding in pixels for each side
        pad_x = round(width * (percentage / 100))
        pad_y = round(height * (percentage / 100))

        # ImageOps.expand accepts a 4-tuple: (left, top, right, bottom)
        border = (pad_x, pad_y, pad_x, pad_y)

        # Add black border
        fill_color = (0, 0, 0, 255) if img.mode == "RGBA" else 0
        extended_img = ImageOps.expand(img, border=border, fill=fill_color)

        # Construct output path: original_stem + "_extended.png"
        output_path = input_path.with_name(f"{input_path.stem}_extended.png")

        # Save as PNG
        extended_img.save(output_path, format="PNG")
        print(f"Saved: {output_path} (New size: {extended_img.size[0]}x{extended_img.size[1]})")



###################################################################################
# "__main__" processing for expand_pic
#
if __name__ == "__main__":
    my_parser = argparse.ArgumentParser(prog='expand_pic',
        formatter_class=argparse.RawTextHelpFormatter,
        description="Pads a picture with black border of size percent of original image\n writes to *.png with same filename with _extend added.",
        epilog="""Example:
python expand_pic.py --percent 20 "%s"
""" % r"D:\path-to-image\filename.jpg",
        usage='%(prog)s {--percent #} image_file')
    my_parser.add_argument('image_file',type=str,help='path to image file to expand')
    my_parser.add_argument('-prcnt', '--percent', default='10', type=int,
                           help='optional percent padding on each side; default 10')
    args = my_parser.parse_args()

    extend_image(args.image_file, args.percent)
