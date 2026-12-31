# SPDX-FileCopyrightText: 2023 Melissa LeBlanc-Williams for Adafruit Industries
# SPDX-License-Identifier: MIT
"""
Simple painting demo that works with on any touch display
"""

# https://github.com/Mark-MDO47 2026-12-31
# https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/blob/master/README.md
#
# Re-organized to be a  snow-globe ornament
#    used to be qualia_paint.py https://docs.circuitpython.org/projects/qualia/en/latest/examples.html
#    modified by me https://github.com/Mark-MDO47/expt_AdaFruit_TTL666_display/blob/master/README.md#mdo_qualia_paint
#       now uses binary file for image load, can load one image after another
#
# This code now includes concepts and some code from the Circuit Playground TFT Gizmo Snow Globe by Carter Nelson
#       https://learn.adafruit.com/circuit-playground-tft-gizmo-snow-globe/
#
# To make a Christmas ornament, modified again
#    removed touch controls
#    save img_565 (type list) in scope at all times so it doesn't fragment memory, also it is background image
#    add color_region(), restore_region(), start_snow(), move_snow()
#    update main() to auto-cycle through backgrounds and do the snow displays
# To make it handle the 2.8" round display
#    change to use ROUND28 instead of ROUND21
#    https://forums.adafruit.com/viewtopic.php?p=1034614&hilit=tl028wvc01+2.8+480x480#p1034614
#        look for: Here's a basic example for the Qualia + 2.8" Round TFT:
# To make it less reliant on library modules so there is more room for images
#     This should work with an empty lib directory!
#     copy initialization code for just the displays we are using from links below to get_display_config()
#     call get_display_config() from new init_display()
#       https://learn.adafruit.com/adafruit-qualia-esp32-s3-for-rgb666-displays/qualia-rgb666-with-tl028wvc01-2-8-round-display
#       https://learn.adafruit.com/adafruit-qualia-esp32-s3-for-rgb666-displays/qualia-rgb666-with-2-1-round-480x480-display
#     add a few low-level imports and remove adafruit_qualia.graphics imports
#     remove G_GRAPHICS and replace all instances of G_GRAPHICS.display. with display.


from random import randrange
import board
import busio
import displayio
import dotclockframebuffer
import framebufferio
import io
import os
import time

# Set to True for 2.8" Round (TL028WVC01), False for 2.1" Round (TL021WVC02)
USE_28_INCH = False

GC_TIME_TILL_NEXT_BG = 5              # time in seconds till load next background
GC_SNOW_COLOR = 0xFFFF                # snow color
GC_NUM_FLAKES = 70                    # total number of snowflakes
GC_MAX_SIZE_FLAKE = 6                 # max size of square for pixels
GC_MIN_SIZE_FLAKE = 3                 # min size of square for pixels

############################################################
# get_display_config()
#   this chooses init_sequence and tft_timings based on USE_28_INCH
#
#   these byte sequences come from
#       https://learn.adafruit.com/adafruit-qualia-esp32-s3-for-rgb666-displays/qualia-rgb666-with-tl028wvc01-2-8-round-display
#       https://learn.adafruit.com/adafruit-qualia-esp32-s3-for-rgb666-displays/qualia-rgb666-with-2-1-round-480x480-display
#
# RETURNS: init_sequence, tft_timings
def get_display_config():
    if USE_28_INCH: # 2.8" Round
        init_sequence = bytes((
            b'\xff\x05w\x01\x00\x00\x13'
            b'\xef\x01\x08'
            b'\xff\x05w\x01\x00\x00\x10'
            b'\xc0\x02;\x00'
            b'\xc1\x02\x10\x0c'
            b'\xc2\x02\x07\n'
            b'\xc7\x01\x00'
            b'\xcc\x01\x10'
            b'\xcd\x01\x08'
            b'\xb0\x10\x05\x12\x98\x0e\x0f\x07\x07\t\t#\x05R\x0fg,\x11'
            b'\xb1\x10\x0b\x11\x97\x0c\x12\x06\x06\x08\x08"\x03Q\x11f+\x0f'
            b'\xff\x05w\x01\x00\x00\x11'
            b'\xb0\x01]'
            b'\xb1\x01-'
            b'\xb2\x01\x81'
            b'\xb3\x01\x80'
            b'\xb5\x01N'
            b'\xb7\x01\x85'
            b'\xb8\x01 '
            b'\xc1\x01x'
            b'\xc2\x01x'
            b'\xd0\x01\x88'
            b'\xe0\x03\x00\x00\x02'
            b'\xe1\x0b\x060\x080\x050\x070\x0033'
            b'\xe2\x0c\x11\x1133\xf4\x00\x00\x00\xf4\x00\x00\x00'
            b'\xe3\x04\x00\x00\x11\x11'
            b'\xe4\x02DD'
            b'\xe5\x10\r\xf50\xf0\x0f\xf70\xf0\t\xf10\xf0\x0b\xf30\xf0'
            b'\xe6\x04\x00\x00\x11\x11'
            b'\xe7\x02DD'
            b'\xe8\x10\x0c\xf40\xf0\x0e\xf60\xf0\x08\xf00\xf0\n\xf20\xf0'
            b'\xe9\x026\x01'
            b'\xeb\x07\x00\x01\xe4\xe4D\x88@'
            b'\xed\x10\xff\x10\xafvT+\xcf\xff\xff\xfc\xb2Eg\xfa\x01\xff'
            b'\xef\x06\x08\x08\x08E?T'
            b'\xff\x05w\x01\x00\x00\x00'
            b'\x11\x80x'
            b':\x01f'
            b'6\x01\x00'
            b'5\x01\x00'
            b')\x802'))        
        tft_timings = {
            "frequency": 15000000,
            "width": 480,
            "height": 480,
        
            "hsync_pulse_width": 2,
            "hsync_back_porch": 10,
            "hsync_front_porch": 10,
            "hsync_idle_low": False,
        
            "vsync_pulse_width": 6,
            "vsync_back_porch": 10,
            "vsync_front_porch": 10,
            "vsync_idle_low": False,
        
            "pclk_active_high": True,
            "pclk_idle_high": False,
            "de_idle_high": False}
    else: # 2.1" Round
        init_sequence = bytes((
            0xff, 0x05, 0x77, 0x01, 0x00, 0x00, 0x10,
            0xc0, 0x02, 0x3b, 0x00,
            0xc1, 0x02, 0x0b, 0x02,
            0xc2, 0x02, 0x00, 0x02,
            0xcc, 0x01, 0x10,
            0xcd, 0x01, 0x08,
            0xb0, 0x10, 0x02, 0x13, 0x1b, 0x0d, 0x10, 0x05, 0x08, 0x07, 0x07, 0x24, 0x04, 0x11, 0x0e, 0x2c, 0x33, 0x1d,
            0xb1, 0x10, 0x05, 0x13, 0x1b, 0x0d, 0x11, 0x05, 0x08, 0x07, 0x07, 0x24, 0x04, 0x11, 0x0e, 0x2c, 0x33, 0x1d,
            0xff, 0x05, 0x77, 0x01, 0x00, 0x00, 0x11,
            0xb0, 0x01, 0x5d,
            0xb1, 0x01, 0x43,
            0xb2, 0x01, 0x81,
            0xb3, 0x01, 0x80,
            0xb5, 0x01, 0x43,
            0xb7, 0x01, 0x85,
            0xb8, 0x01, 0x20,
            0xc1, 0x01, 0x78,
            0xc2, 0x01, 0x78,
            0xd0, 0x01, 0x88,
            0xe0, 0x03, 0x00, 0x00, 0x02,
            0xe1, 0x0b, 0x03, 0xa0, 0x00, 0x00, 0x04, 0xa0, 0x00, 0x00, 0x00, 0x20, 0x20,
            0xe2, 0x0d, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
            0xe3, 0x04, 0x00, 0x00, 0x11, 0x00,
            0xe4, 0x02, 0x22, 0x00,
            0xe5, 0x10, 0x05, 0xec, 0xa0, 0xa0, 0x07, 0xee, 0xa0, 0xa0, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
            0xe6, 0x04, 0x00, 0x00, 0x11, 0x00,
            0xe7, 0x02, 0x22, 0x00,
            0xe8, 0x10, 0x06, 0xed, 0xa0, 0xa0, 0x08, 0xef, 0xa0, 0xa0, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
            0xeb, 0x07, 0x00, 0x00, 0x40, 0x40, 0x00, 0x00, 0x00,
            0xed, 0x10, 0xff, 0xff, 0xff, 0xba, 0x0a, 0xbf, 0x45, 0xff, 0xff, 0x54, 0xfb, 0xa0, 0xab, 0xff, 0xff, 0xff,
            0xef, 0x06, 0x10, 0x0d, 0x04, 0x08, 0x3f, 0x1f,
            0xff, 0x05, 0x77, 0x01, 0x00, 0x00, 0x13,
            0xef, 0x01, 0x08,
            0xff, 0x05, 0x77, 0x01, 0x00, 0x00, 0x00,
            0x36, 0x01, 0x00,
            0x3a, 0x01, 0x60,
            0x11, 0x80, 0x64,
            0x29, 0x80, 0x32))
        tft_timings = {
            "frequency": 16_000_000,
            "width": 480,
            "height": 480,
            "hsync_pulse_width": 20,
            "hsync_front_porch": 40,
            "hsync_back_porch": 40,
            "vsync_pulse_width": 10,
            "vsync_front_porch": 40,
            "vsync_back_porch": 40,
            "hsync_idle_low": False,
            "vsync_idle_low": False,
            "de_idle_high": False,
            "pclk_active_high": True,
            "pclk_idle_high": False}
    return init_sequence, tft_timings
	# end get_display_config()

# get these structures defined so always in scope to avoid memory fragmentation
G_FLAKE_REGIONS = [[0 for _ in range(4)] for _ in range(GC_NUM_FLAKES)] # region of this flake

G_WHICH_IMAGE = 0 # index of which .bin file to use as next background

############################################################
# within_region(x,y, region)
#
# INPUTS:
#    x, y   - coordinates to check
#    region - indexes to bitmap: (x_bgn, x_end, y_bgn, y_end)
#
# returns True or False, True if coordinates within region
#
def within_region(x,y, region):
    x_bgn, x_end, y_bgn, y_end = region
    if (x < x_bgn) or (x >= x_end) or (y < y_bgn) or (y >= y_end):
        return False
    return True
    # end within_region()
	
############################################################
# color_region(bitmap, color, region)
#
# INPUTS:
#    bitmap - RGB 565 that refreshes into the screen; width-first then height
#    color  - RGB 565 color to use
#    region - indexes to bitmap: (x_bgn, x_end, y_bgn, y_end)
#
def color_region(bitmap, color, region):
    x_bgn, x_end, y_bgn, y_end = region
    for i in range(x_bgn, x_end):
        for j in range(y_bgn, y_end):
            bitmap[i, j] = color
    # end color_region()

############################################################
# restore_region(bitmap, img_565, region, wd, ht)
#
# INPUTS:
#    bitmap - RGB 565 that refreshes into the screen; width-first then height
#    region - indexes to bitmap: (x_bgn, x_end, y_bgn, y_end)
#    wd, ht         - total width and height of the screen bitmap area
#    img_565 - buffer for RGB 565 pixels, arranged per .bin file which is width-first
#
def restore_region(bitmap, img_565, region, wd, ht):
    x_bgn, x_end, y_bgn, y_end = region
    for i in range(x_bgn, x_end):
        for j in range(y_bgn, y_end):
            bitmap[i, j] = img_565[i + j*wd]
    # end restore_region()

############################################################
# start_snow(bitmap, wd, ht)
#    puts initial set of snowflakes onto background
#
# INPUTS:
#    bitmap - RGB 565 that refreshes into the screen; width-first then height
#    wd, ht         - total width and height of the screen bitmap area
#
# GLOBAL CONSTANTS:
#    GC_MAX_SIZE_FLAKE - maximum size of flake in pixels
#    GC_MIN_SIZE_FLAKE - minimum size of flake in pixels
#    GC_NUM_FLAKES     - total number of snowflakes
#    GC_SNOW_COLOR     - snow color
#
# GLOBAL STRUCTURES:
#    G_FLAKE_REGIONS   - x,y position of this flake
#
def create_flake_region(bitmap, wd, ht):
    x_bgn = randrange(0,wd)
    y_bgn = randrange(0,ht)
    size = randrange(GC_MIN_SIZE_FLAKE, GC_MAX_SIZE_FLAKE+1)
    x_end = min(x_bgn+size,wd-1)
    y_end = min(y_bgn+size,ht-1)
    return [x_bgn, x_end, y_bgn, y_end]
    # end create_flake_region()

############################################################
# start_snow(bitmap, wd, ht)
#    puts initial set of snowflakes onto background
#
# INPUTS:
#    bitmap - RGB 565 that refreshes into the screen; width-first then height
#    wd, ht         - total width and height of the screen bitmap area
#
# GLOBAL CONSTANTS:
#    GC_MAX_SIZE_FLAKE - maximum size of flake in pixels
#    GC_MIN_SIZE_FLAKE - minimum size of flake in pixels
#    GC_NUM_FLAKES     - total number of snowflakes
#    GC_SNOW_COLOR     - snow color
#
# GLOBAL STRUCTURES:
#    G_FLAKE_REGIONS   - x,y position of this flake
#
def start_snow(bitmap, wd, ht):
    global G_FLAKE_REGIONS

    for flake_idx in range(GC_NUM_FLAKES):
        G_FLAKE_REGIONS[flake_idx] = create_flake_region(bitmap, wd, ht)
        color_region(bitmap, GC_SNOW_COLOR, G_FLAKE_REGIONS[flake_idx])
    # end start_snow()

############################################################
# move_snow(bitmap, wd, ht, img_565)
#    lets snow fall down a bit
#
# INPUTS:
#    bitmap  - RGB 565 that refreshes into the screen; width-first then height
#    wd, ht  - total width and height of the screen bitmap area
#    img_565 - buffer for RGB 565 pixels, arranged per .bin file which is width-first
#
# GLOBAL CONSTANTS:
#    GC_NUM_FLAKES     - total number of snowflakes
#    GC_SNOW_COLOR     - snow color
#    GC_MIN_SIZE_FLAKE - minimum size of flake in pixels
#
# GLOBAL STRUCTURES:
#    G_FLAKE_REGIONS   - x,y position of this flake
#
def move_snow(bitmap, wd, ht, img_565):
    global G_FLAKE_REGIONS

    for flake_idx in range(GC_NUM_FLAKES):
        restore_region(bitmap, img_565, G_FLAKE_REGIONS[flake_idx], wd, ht)
        x_bgn, x_end, y_bgn, y_end = G_FLAKE_REGIONS[flake_idx]
        down = max(((y_end - y_bgn) * 2) // GC_MIN_SIZE_FLAKE, GC_MIN_SIZE_FLAKE)
        y_bgn_moved = y_bgn + down
        y_end_moved = min(y_end+down, ht-1)
        if (y_bgn_moved+1) >= y_end_moved:
            x_bgn, x_end, y_bgn, y_end = create_flake_region(bitmap, wd, ht)
            y_bgn_moved = y_bgn // 8 # put them up near the top
            y_end_moved = min(y_bgn_moved-y_bgn+y_end, ht-1)
            G_FLAKE_REGIONS[flake_idx] = [x_bgn, x_end, y_bgn_moved, y_end_moved]
        else:
            G_FLAKE_REGIONS[flake_idx] = [x_bgn, x_end, y_bgn_moved, y_end_moved]
        color_region(bitmap, GC_SNOW_COLOR, G_FLAKE_REGIONS[flake_idx])
    # end move_snow()

############################################################
# rd_dotbin_file(fname, numPxls, img_565)
#
# THIS IS FOR BIG-ENDIAN BINARY FILE
#    see https://github.com/Mark-MDO47/expt_AdaFruit_TTL666_display/blob/master/README.md#mdo_qualia_paint
#        for mdo_tablegen.py which can produce these files
#    The original Adafruit tablegen.py (basis for mdo_tablegen.py) can be found here:
#        https://github.com/adafruit/Uncanny_Eyes commit d2103e84aa33da9f6924885ebc06d880af8deeff
#
# INPUTS:
#    fname   - path to *.bin file created by mdo_tablegen.py
#              arranged width-first then height
#              RGB 565 in big-endian format, two bytes per pixel
#    numPxls - total number of pixels expected in *.bin file
#    img_565 - buffer for RGB 565 pixels, arranged per .bin file which is width-first
#
def rd_dotbin_file(fname, numPxls, img_565):
    fptr = io.open(fname,'rb')
    ba = bytearray(fptr.read())
    fptr.close()
    foundPxls = int(len(ba) / 2) # two bytes per pixel 16 bits
    oddBytes = len(ba) % 2       # must be an even number of pixels
    if (foundPxls != numPxls) or (0 != oddBytes):
        raise RuntimeError("pxl found=%d expected %d oddBytes %d." % (foundPxls,numPxls,oddBytes))
    # convert bytes (big-endian) into 16 bit RGB 565 (aka 666)
    for i, j in enumerate(range(0,foundPxls*2,2)):
        img_565[i] = int(ba[j]<<8) | int(ba[j+1])
    del ba
    # end rd_dotbin_file()

############################################################
# load_bitmap(bitmap, list_of_bin, skipleft_width, wd, ht, img_565)
#
# INPUTS:
#    bitmap         - RGB 565 that refreshes into the screen; width-first then height
#    list_of_bin    - list of paths to *.bin files to display
#    skipleft_width - width of the color palette on the left, in pixels
#    wd, ht         - total width and height of the screen bitmap area
#    img_565        - type=list; buffer for the matched set of pixels, arranged width-first
#
# INFO:
#    left half of screen is first skipleft_width pixels
#    right have of screen is from coordinate (wd-skipleft_width) to wd
#    total screen is wd width by ht height pixels
#
# GLOBAL:
#    G_WHICH_IMAGE contains index within list_of_bin to use for display
#
def load_bitmap(bitmap, list_of_bin, skipleft_width, wd, ht, img_565):
    global G_WHICH_IMAGE
    # get img_565 and prepare G_WHICH_IMAGE for next call
    rd_dotbin_file(list_of_bin[G_WHICH_IMAGE], (wd-skipleft_width)*ht, img_565)
    G_WHICH_IMAGE += 1
    if G_WHICH_IMAGE >= len(list_of_bin):
        G_WHICH_IMAGE = 0
    # copy img_565 into left half of bitmap
    for i in range(skipleft_width,wd):
        for j in range(ht):
            """
            # debug checking code
            if (i < skipleft_width) or (i > wd):
                raise RuntimeError("i(%d) out of range." % i)
            if (j < 0) or (j > ht):
                raise RuntimeError("j(%d) out of range." % j)
            if ((i - skipleft_width + j*(wd-skipleft_width)) < 0) or ((i - skipleft_width + j*(wd-skipleft_width)) >= numPxls):
                raise RuntimeError("i(%d) j(%d) calc(%d) out of range." % (i, j, i + j*(wd-skipleft_width)))
            """
            bitmap[i, j] = img_565[i - skipleft_width + j*(wd-skipleft_width)]
    # end load_bitmap()

############################################################
# init_display() - init for the 2.1inch or 2.8inch round display
#    
def init_display():
    displayio.release_displays()
    init_sequence, tft_timings = get_display_config()
    
    bus = busio.I2C(board.SCL, board.SDA)
    dotclockframebuffer.ioexpander_send_init_sequence(
        bus, init_sequence, **dict(board.TFT_IO_EXPANDER)
    )
    bus.deinit()
    
    fb = dotclockframebuffer.DotClockFramebuffer(**dict(board.TFT_PINS), **tft_timings)
    return framebufferio.FramebufferDisplay(fb, auto_refresh=False)
	# end init_display()

#
# GLOBAL STRUCTURES:
#    G_GRAPHICS        - Graphics display structure
#
def main():
    display = init_display()
    wd = display.width
    ht = display.height
    numPxls = wd * ht

    # The init_display does a low-level init to remove the need for big library files
	#     so that there is more room for images
    # For other displays:
    # 2.1" Round = Displays.ROUND21
    # 2.8" Round = Displays.ROUND28
    # 3.4" Square = Displays.SQUARE34
    # 320 x 820 Bar - Displays.BAR320X820
    # G_GRAPHICS = Graphics(Displays.ROUND28, default_bg=None, auto_refresh=False)
    # prepare to read image map - get number of pixels for our display
    #numPxls = G_GRAPHICS.display.width * G_GRAPHICS.display.height # 480 * 480 - make sure we have room

    # create pixel buffer for TFT 16-bit values and don't let it go - we don't want memory fragmentation
    # this buffer is just a Python list
    img_565 = [0]*numPxls # make sure we have room

    # do a directory of /pix and make list of *.bin files
    pix_files = os.listdir("pix")
    list_of_bin = []
    for a_fn in pix_files:
        if (len(a_fn) > 4) and ((a_fn.rfind(".bin") + len(".bin")) == len(a_fn)):
            list_of_bin.append("pix" + os.sep + a_fn)
    list_of_bin = sorted(list_of_bin)

    # create the bitmap for the display
    bitmap = displayio.Bitmap(wd, ht, 65535)

    # Create a TileGrid to hold the bitmap
    tile_grid = displayio.TileGrid(
        bitmap,
        pixel_shader=displayio.ColorConverter(input_colorspace=displayio.Colorspace.RGB565)
    )

    # Add the TileGrid to the Group
    root_group = displayio.Group()
    root_group.append(tile_grid)

    # Add the Group to the Display
    display.root_group = root_group

    # load the first background image
    load_bitmap(bitmap, list_of_bin, 0, wd, ht, img_565)
    start_snow(bitmap, wd, ht)

    # for now we will just let it auto-refresh and see if that is a problem
    display.auto_refresh = True

    start_time = time.time() # time in seconds since 1970 as an int
    #  ESP32 boards should support arbitrarily large integers in CircuitPython
    while True:
        if (time.time() - start_time) > GC_TIME_TILL_NEXT_BG:
            # cycle through images
            load_bitmap(bitmap, list_of_bin, 0, wd, ht, img_565)
            display.auto_refresh = False
            start_snow(bitmap, wd, ht)
            display.auto_refresh = True
            start_time = time.time() # time in seconds
        else:
            display.auto_refresh = False
            move_snow(bitmap, wd, ht, img_565)
            display.auto_refresh = True
        display.refresh()

if __name__ == "__main__":
    main()
