#!/usr/bin/env python3
"""
CircleCapture.py - capture a square portion of an image, displaying the
   inscribed circle, and resize to 480x480 *.png for use on SnowGlobe
https://github.com/Mark-MDO47/SnowGlobe-TFT-Gizmo
"""

import os
import sys        # leave so can use Nuitka to put in same directory
import subprocess # leave so can use Nuitka to put in same directory
import argparse

import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
from tkinter import messagebox
from pathlib import Path

from PIL import Image, ImageTk

# set INCLUDE_HEIF False to not process iPhone *.heic/*.heif images and not need special libraries and other bothersome stuff
INCLUDE_HEIF = True
if INCLUDE_HEIF:
    from pillow_heif import register_heif_opener
    register_heif_opener()

# https://github.com/Mark-MDO47 and ChatGPT using GPT 5.5 2026-06-16
# https://github.com/Mark-MDO47/SnowGlobe-TFT-Gizmo/blob/master/GO_BIG.md
# Inputs: JPG / PNG / BMP / HEIC / HEIF
# Outputs: 480x480 file in same directory as input named <original>_circle.png
#          *.txt with metadata named <original>_circle.txt
# Preview automatically scaled to fit screen
#     Full-resolution coordinate system
#
# | Control          | Function                |
# | ---------------- | ----------------------- |
# | F1               | Open help this window   |
# | Mouse drag       | Move circle             |
# | Mouse wheel      | Radius ±5 px            |
# | Arrow            | Move 100 px             |
# | Shift+Arrow      | Move 10 px              |
# | Ctrl+Shift+Arrow | Move 1 px               |
# | +                | Radius +1 px            |
# | Shift++          | Radius +10 px           |
# | -                | Radius -1 px            |
# | Shift+-          | Radius -10 px           |
# | M or m           | Center circle of max size |
# | Ctrl+S           | Save PNG + BIN + TXT and exit |

# LIBRARIES USED
# --------------
# tkinter
    # Standard Python GUI library.
    # Used for:
        # • window creation
        # • keyboard handling
        # • mouse handling
        # • drawing graphics overlays

# Pillow (PIL)
    # Python Imaging Library fork.
    # Used for:
        # • loading image files
        # • resizing images
        # • cropping images
        # • converting images for Tkinter display

# pillow-heif
    # Adds HEIC/HEIF support to Pillow.
    # Used so Apple iPhone images can be loaded directly.

# os
    # Used for file name manipulation.

# sys
    # Used for command-line argument handling.

# COORDINATE SYSTEM
# -----------------
# All coordinates are maintained in the ORIGINAL image coordinate space.
# A scaled preview image is displayed to fit the user's screen.
# Example:
    # Original image:
        # 8000 x 6000
    # Display preview:
        # 1600 x 1200
# The circle position and radius are stored in original-image pixels.
# This allows:
    # • accurate coordinates
    # • full-resolution crops
    # • responsive display

# The preview simply converts original coordinates using:
    # display_coordinate = original_coordinate * scale
# and mouse positions are converted back using:
    # original_coordinate = display_coordinate / scale

#
# ============================================================================
# USER CONFIGURATION
# ============================================================================
#
# All programmer-adjustable settings are collected here.
#
# Much future customization should require changing only these values.
#
# ============================================================================
#
# Output PNG dimensions.
#
# The selected square is resampled to this size before saving.
#
OUTPUT_SIZE = 480

#
# Initial circle size.
#
# Radius is initialized to:
#
#     min(image_width, image_height) / INITIAL_RADIUS_DIVISOR
#
MAX_RADIUS_DIVISOR = 2     # gives maximum size circle to fit in current image
INITIAL_RADIUS_DIVISOR = MAX_RADIUS_DIVISOR # usually we want a maximum size circle

#
# Limits, move sizes, step sizes, and display feature sizes are given in pixels within the current image size

#
# Radius limits
#
MIN_RADIUS = 5

#
# Mouse wheel radius adjustment.
#
# Each wheel click changes radius by this amount.
#
MOUSE_WHEEL_RADIUS_STEP = 5

#
# Keyboard radius adjustment.
#
# example is +, but - is just the same
# +       => KEYBOARD_RADIUS_STEP pixels
# Shift+  => KEYBOARD_RADIUS_SHIFT_STEP pixels
#
KEYBOARD_RADIUS_STEP = 1
KEYBOARD_RADIUS_SHIFT_STEP = 10

#
# Circle movement increments.
#
# Arrow                => MOVE_COARSE
# Shift+Arrow          => MOVE_MEDIUM
# Ctrl+Shift+Arrow     => MOVE_FINE
#
MOVE_COARSE = 100
MOVE_MEDIUM = 10
MOVE_FINE = 1

#
# Preview sizing.
#
# Preview image is scaled so it occupies at most:
#
#     SCREEN_WIDTH  * PREVIEW_SCREEN_WIDTH_FRACTION
#     SCREEN_HEIGHT * PREVIEW_SCREEN_HEIGHT_FRACTION
#
PREVIEW_SCREEN_WIDTH_FRACTION = 0.75
PREVIEW_SCREEN_HEIGHT_FRACTION = 0.80

#
# Overlay colors.
#
CIRCLE_COLOR = "lime"
SQUARE_COLOR = "red"
CENTER_COLOR = "cyan"

#
# Overlay line thicknesses.
#
CIRCLE_LINE_WIDTH = 2
SQUARE_LINE_WIDTH = 2
CENTER_LINE_WIDTH = 2

#
# Center marker size.
#
CENTER_MARK_SIZE = 10

#
# Canvas background.
#
CANVAS_BACKGROUND = "black"

#
# Status line font.
#
STATUS_FONT = ("Consolas", 10)

#
# Window title.
#
WINDOW_TITLE = "Circle Capture"

#
# Extra pixels added to window height
# for status bar and decorations.
#
WINDOW_VERTICAL_MARGIN = 60

#
# Output Image and Metadata filename suffix.
#
OUTPUT_IMAGE_SUFFIX = "_circle.png"
OUTPUT_TEXT_SUFFIX = "_circle.txt"
OUTPUT_BIN_SUFFIX = "_circle.bin"

#
# saved directory history filename
#
DIR_HISTORY_FNAME = ".circle_capture.rc"


if INCLUDE_HEIF:
    IMAGE_EXTENSIONS = ("*.heic *.heif *.jpg *.jpeg *.png *.bmp *.webp *.tif *.tiff")
else:
    IMAGE_EXTENSIONS = ("*.jpg *.jpeg *.png *.bmp *.webp *.tif *.tiff")

IMAGE_EXT_CHECK = IMAGE_EXTENSIONS.replace("*", "").split(" ")

def select_image_file(dir_history_fname):
    # try to find saved directory file
    cwd_dir = Path(os.getcwd())
    start_dir = cwd_dir if cwd_dir.is_dir() else Path.home()
    saved_dir_file = os.path.join(start_dir,dir_history_fname)
    if not os.path.isfile(saved_dir_file): # no file - write one
        fptr = None
        try:
            fptr = open(saved_dir_file, 'wt')
            fptr.write("%s\n" % start_dir)
            fptr.close()
        except:
            fptr = None # cannot open file
    else: # existing saved directory file - read it
        try:
            fptr = open(saved_dir_file, 'rt')
            tmp = fptr.readline().strip()
            fptr.close()
            if os.path.isdir(tmp):
                start_dir = tmp
        except:
            fptr = None # cannot open file

    my_filetypes = [
        ("Image files", IMAGE_EXTENSIONS),
        ("JPEG/PNG files", "*.jpg *.jpeg *.png")]
    if INCLUDE_HEIF:
        my_filetypes.append(("HEIC/HEIF files", "*.heic *.heif"))
    my_filetypes.append(("All files", "*.*"))

    file_path = None
    file_path = filedialog.askopenfilename(
        initialdir=start_dir,
        title="Select an Image",
        filetypes=my_filetypes
    )

    # askopenfilename returns an empty string "" if the user clicks Cancel
    if (not file_path) or (not os.path.isfile(file_path)):
        return None

    # save directory path for this file
    new_dir_path = os.path.split(file_path)[0]
    try:
        fptr = open(saved_dir_file, 'wt')
        fptr.write("%s\n" % new_dir_path)
        fptr.close()
    except:
        fptr = None # cannot open file
    return Path(file_path)
    # end select_image_file()


#######################################################################
# generate_565_bin(image_fname, bin_fname)
#   reads image_fname (typically a *.png file) and outputs a binary file
#        converted to RGB 565 format.
#
# Originally from d2103e84aa33da9f6924885ebc06d880af8deeff commit
#     of https://github.com/adafruit/Uncanny_Eyes
# Image converter for 'Uncanny Eyes' project.  Generates tables for
# eyeData.h file.  Requires Python Imaging Library.  Expects six image
# files: sclera, iris, upper and lower eyelid map (symmetrical), upper
# and lower eyelid map (asymmetrical L/R) -- defaults will be used for
# each if not specified.  Also generates polar coordinate map for iris
# rendering (pass diameter -- must be an even value -- as 7th argument),
# pupil is assumed round unless pupilMap.png image is present.
# Output is to stdout; should be redirected to file for use.
#
# modified by github.com/Mark-MDO47/Uncanny_Eyes to just allow generation
# from directory of image files to RGB 565 C-language tables for Arduinos that
# can store the tables in program memory due to RAM limitations.
#
# also modified to do *.h files for above and *.bin files for efficient
# loading of binary TFT images.
#
# Further modified by github.com/Mark-MDO47/SnowGlobe-TFT-Gizmo to
# make just the binary output file callable from within
#   .../code_CircleCapture/CircleCapture.py
#
def generate_565_bin(image_fname, bin_fname):

    IMAGE = Image.open(image_fname)
    IMAGE = IMAGE.convert('RGB')
    PIXELS = IMAGE.load()
    # Convert 24-bit image to 16 bits 565:
    ba = bytearray()
    for y in range(IMAGE.size[1]):
        for x in range(0,IMAGE.size[0]):
            p = PIXELS[x, y] # Pixel data (tuple)
            # Convert 24-bit RGB to 16-bit value w/ 5/6/5-bit packing
            bits16 = (p[0] & 0b11111000) << 8 | \
                (p[1] & 0b11111100) << 3      | \
                (p[2] & 0b11111000) >> 3
            ba.append((bits16 >> 8) & 0xff) # msbyte first == big-endian
            ba.append(bits16 & 0xff)

    # write the binary file in big-endian
    fptr = open(bin_fname, "wb")
    fptr.write(ba)
    fptr.close()
    # end generate_565_bin()


#
# ============================================================================

class CircleSelector:

    def __init__(self, image, image_path):

        self.image = image
        self.image_path = image_path

        self.width, self.height = image.size

        self.cx = self.width // 2
        self.cy = self.height // 2

        self.radius = min(self.width, self.height) // INITIAL_RADIUS_DIVISOR

    def clamp_max(self):

        self.cx = self.width // 2
        self.cy = self.height // 2

        self.radius = min(self.width, self.height) // 2

    def clamp_radius(self):

        max_radius = min(
            self.cx,
            self.cy,
            self.width - 1 - self.cx,
            self.height - 1 - self.cy
        )

        self.radius = max(
            MIN_RADIUS,
            min(int(self.radius), int(max_radius))
        )

    def clamp_center(self):

        r = int(self.radius)

        self.cx = max(
            r,
            min(int(self.cx), self.width - 1 - r)
        )

        self.cy = max(
            r,
            min(int(self.cy), self.height - 1 - r)
        )

    def get_square(self):

        left = int(self.cx - self.radius)
        top = int(self.cy - self.radius)

        right = int(self.cx + self.radius)
        bottom = int(self.cy + self.radius)

        return left, top, right, bottom

    def save_square(self):

        left, top, right, bottom = self.get_square()

        crop = self.image.crop(
            (left, top, right, bottom)
        )

        crop = crop.resize(
            (OUTPUT_SIZE, OUTPUT_SIZE),
            Image.Resampling.LANCZOS
        )

        base = os.path.splitext(
            self.image_path
        )[0]

        png_file = base + OUTPUT_IMAGE_SUFFIX
        txt_file = base + OUTPUT_TEXT_SUFFIX
        bin_file = base + OUTPUT_BIN_SUFFIX

        crop.save(png_file)
        generate_565_bin(png_file, bin_file)

        with open(
            txt_file,
            "w",
            encoding="utf-8"
        ) as f:

            f.write(
                "%s Metadata\n" % WINDOW_TITLE
            )

            f.write(
                "========================\n\n"
            )

            f.write(
                f"Original File: "
                f"{os.path.basename(self.image_path)}\n\n"
            )

            f.write(
                f"Center X: {self.cx}\n"
            )

            f.write(
                f"Center Y: {self.cy}\n\n"
            )

            f.write(
                f"Radius: {self.radius}\n\n"
            )

            f.write(
                "Bounding Square\n"
            )

            f.write(
                "---------------\n"
            )

            left, top, right, bottom = self.get_square()

            f.write(
                f"Left:   {left}\n"
            )

            f.write(
                f"Top:    {top}\n"
            )

            f.write(
                f"Right:  {right}\n"
            )

            f.write(
                f"Bottom: {bottom}\n\n"
            )

            f.write(
                f"Square Side: "
                f"{2 * self.radius}\n"
            )

            f.write(
                f"Output Size: "
                f"{OUTPUT_SIZE} x {OUTPUT_SIZE}\n"
            )

        print()
        print("Saved:")
        print("   ", png_file)
        print("   ", txt_file)
        print("   ", bin_file)
        print()

class App:

    def __init__(self, root, image_path):

        self.root = root

        # Bind F1 globally across the main window
        root.bind("<F1>", self.show_help)

        self.original_image = Image.open(
            image_path
        ).convert("RGB")

        img_w, img_h = self.original_image.size

        screen_w = root.winfo_screenwidth()
        screen_h = root.winfo_screenheight()

        max_w = int(
            screen_w *
            PREVIEW_SCREEN_WIDTH_FRACTION
        )

        max_h = int(
            screen_h *
            PREVIEW_SCREEN_HEIGHT_FRACTION
        )

        self.scale = min(
            max_w / img_w,
            max_h / img_h,
            1.0
        )

        self.display_w = int(
            img_w * self.scale
        )

        self.display_h = int(
            img_h * self.scale
        )

        print("Resize params orig(w,h)=%d,%d resize(w,h)=%d,%d" % (img_w, img_h, self.display_w, self.display_h))
        self.display_image = (
            self.original_image.resize(
                (
                    self.display_w,
                    self.display_h
                ),
                Image.Resampling.LANCZOS
            )
        )

        self.photo = ImageTk.PhotoImage(
            self.display_image
        )

        self.selector = CircleSelector(
            self.original_image,
            image_path
        )

        self.dragging = False

        self.canvas = tk.Canvas(
            root,
            width=self.display_w,
            height=self.display_h,
            bg=CANVAS_BACKGROUND,
            highlightthickness=0
        )

        self.canvas.pack()

        self.canvas.create_image(
            0,
            0,
            anchor=tk.NW,
            image=self.photo
        )

        self.status = tk.Label(
            root,
            anchor="w",
            font=STATUS_FONT
        )

        self.status.pack(
            fill=tk.X
        )

        self.circle_item = None
        self.square_item = None
        self.center_h = None
        self.center_v = None

        self.canvas.bind(
            "<ButtonPress-1>",
            self.mouse_down
        )

        self.canvas.bind(
            "<ButtonRelease-1>",
            self.mouse_up
        )

        self.canvas.bind(
            "<B1-Motion>",
            self.mouse_drag
        )

        self.canvas.bind(
            "<MouseWheel>",
            self.mouse_wheel
        )

        self.canvas.bind(
            "<Button-4>",
            self.mouse_wheel
        )

        self.canvas.bind(
            "<Button-5>",
            self.mouse_wheel
        )

        root.bind(
            "<Left>",
            self.key_move
        )

        root.bind(
            "<Right>",
            self.key_move
        )

        root.bind(
            "<Up>",
            self.key_move
        )

        root.bind(
            "<Down>",
            self.key_move
        )

        """
        the_bind_keys = ( # this didn't work for some reason'
            "<KeyPress-plus>",
            "<KeyPress-equal>",
            "<KeyPress-KP_Add>",
            "<KeyPress-minus>",
            "<KeyPress-underscore>",
            "<KeyPress-KP_Subtract>",
        )
        for a_key in the_bind_keys:
            root.bind(a_key, self.radius_key)
        """
        # Inside App.__init__
        for ch in ("+", "=", "-", "_"):
            root.bind_all(ch, self.radius_key)


        root.bind(
            "<Control-s>",
            self.save
        )

        root.bind(
            "m",
            self.max_key
        )

        root.bind(
            "M",
            self.max_key
        )

        root.geometry(
            f"{self.display_w}x"
            f"{self.display_h + WINDOW_VERTICAL_MARGIN}"
        )

        self.redraw()

        root.after(100, self.show_help)

    def show_help(self, event=None):
        # Prevent opening multiple help windows if F1 is pressed repeatedly
        if hasattr(self.root, "help_window") and self.root.help_window.winfo_exists():
            self.root.help_window.lift()
            self.root.focus_force()
            return

        # Ensure main window dimensions and coordinates are up to date
        self.root.update_idletasks()

        help_w = 450
        help_h = 300
        gap = 16  # Accounts for Windows 10/11 window borders/shadows

        root_x = self.root.winfo_x()
        root_y = self.root.winfo_y()
        root_w = self.root.winfo_width()
        screen_w = self.root.winfo_screenwidth()

        # 1. Try placing to the right of the main window
        if root_x + root_w + gap + help_w <= screen_w:
            help_x = root_x + root_w + gap
        # 2. Otherwise, try placing to the left of the main window
        elif root_x - gap - help_w >= 0:
            help_x = root_x - gap - help_w
        # 3. If the image is very wide, shift the main window left if both can fit
        elif root_w + gap + help_w <= screen_w:
            new_root_x = max(0, (screen_w - (root_w + gap + help_w)) // 2)
            self.root.geometry(f"+{new_root_x}+{root_y}")
            help_x = new_root_x + root_w + gap
        # 4. Fallback: pin neatly to the right edge of the screen
        else:
            help_x = screen_w - help_w - gap

        help_y = max(0, root_y)

        # Create the popup window at the calculated position
        help_win = tk.Toplevel(self.root)
        help_win.title("Circuit Capture Help & Shortcuts")
        help_win.geometry(f"{help_w}x{help_h}+{help_x}+{help_y}")
        self.root.help_window = help_win
        # Configure the two-column Treeview (show="headings" hides the default empty tree column)
        columns = ("shortcut", "description")
        tree = ttk.Treeview(help_win, columns=columns, show="headings")
        # Define headings
        tree.heading("shortcut", text="Key / Action")
        tree.heading("description", text="Description")
        # Define column widths and alignment
        tree.column("shortcut", width=20, anchor="w")
        tree.column("description", width=80, anchor="w")

        # Data for the two-column list
        help_items = [
            ("F1", "Open this help window"),
            ("Mouse drag", "Move circle"),
            ("Mouse wheel", "Radius ±5 px"),
            ("Arrow", "Move 100 px"),
            ("Shift+Arrow", "Move 10 px"),
            ("Ctrl+Shift+Arrow", "Move 1 px"),
            ("+", "Radius +1 px"),
            ("Shift++", "Radius +10 px"),
            ("-", "Radius -1 px"),
            ("Shift+-", "Radius -10 px"),
            ("M or m", "Center circle of max size"),
            ("Ctrl+S", "Save PNG + BIN + TXT"),
        ]
        for item in help_items:
            tree.insert("", tk.END, values=item)

        # Add a vertical scrollbar
        scrollbar = ttk.Scrollbar(help_win, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        # Pack widgets into the popup
        scrollbar.pack(side="right", fill="y")
        tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)

        # Keep keyboard focus on the main image window
        self.root.focus_force()

    def redraw(self):
        s = self.selector
        left, top, right, bottom = (
            s.get_square()
        )

        disp_left = left * self.scale
        disp_top = top * self.scale

        disp_right = right * self.scale
        disp_bottom = bottom * self.scale

        disp_cx = s.cx * self.scale
        disp_cy = s.cy * self.scale

        disp_r = s.radius * self.scale

        for item in (
            self.circle_item,
            self.square_item,
            self.center_h,
            self.center_v
        ):
            if item:
                self.canvas.delete(item)

        self.circle_item = (
            self.canvas.create_oval(
                disp_cx - disp_r,
                disp_cy - disp_r,
                disp_cx + disp_r,
                disp_cy + disp_r,
                outline=CIRCLE_COLOR,
                width=CIRCLE_LINE_WIDTH
            )
        )

        self.square_item = (
            self.canvas.create_rectangle(
                disp_left,
                disp_top,
                disp_right,
                disp_bottom,
                outline=SQUARE_COLOR,
                width=SQUARE_LINE_WIDTH
            )
        )

        self.center_h = (
            self.canvas.create_line(
                disp_cx - CENTER_MARK_SIZE,
                disp_cy,
                disp_cx + CENTER_MARK_SIZE,
                disp_cy,
                fill=CENTER_COLOR,
                width=CENTER_LINE_WIDTH
            )
        )

        self.center_v = (
            self.canvas.create_line(
                disp_cx,
                disp_cy - CENTER_MARK_SIZE,
                disp_cx,
                disp_cy + CENTER_MARK_SIZE,
                fill=CENTER_COLOR,
                width=CENTER_LINE_WIDTH
            )
        )

        self.status.config(
            text=
            f"Center=({s.cx},{s.cy})   "
            f"Radius={s.radius}   "
            f"TL=({left},{top})   "
            f"BR=({right},{bottom})   "
            f"Side={2 * s.radius}px   "
            f"Output={OUTPUT_SIZE}x{OUTPUT_SIZE}"
        )

    def mouse_down(self, event):

        self.dragging = True

        self.selector.cx = int(
            event.x / self.scale
        )

        self.selector.cy = int(
            event.y / self.scale
        )

        self.selector.clamp_center()

        self.redraw()

    def mouse_up(self, event):

        self.dragging = False

    def mouse_drag(self, event):

        if not self.dragging:
            return

        self.selector.cx = int(
            event.x / self.scale
        )

        self.selector.cy = int(
            event.y / self.scale
        )

        self.selector.clamp_center()

        self.redraw()

    def mouse_wheel(self, event):

        if hasattr(event, "delta") and event.delta:

            if event.delta > 0:
                self.selector.radius += (
                    MOUSE_WHEEL_RADIUS_STEP
                )
            else:
                self.selector.radius -= (
                    MOUSE_WHEEL_RADIUS_STEP
                )

        elif hasattr(event, "num"):

            if event.num == 4:
                self.selector.radius += (
                    MOUSE_WHEEL_RADIUS_STEP
                )

            elif event.num == 5:
                self.selector.radius -= (
                    MOUSE_WHEEL_RADIUS_STEP
                )

        self.selector.clamp_radius()

        self.redraw()

    def max_key(self, event):

        self.selector.clamp_max()

        self.redraw()

    def radius_key(self, event):

        shift = (
            event.state & 0x0001
        ) != 0

        step = (
            KEYBOARD_RADIUS_SHIFT_STEP
            if shift
            else KEYBOARD_RADIUS_STEP
        )

        if event.char in ("+", "=") or event.keysym in ("plus", "equal", "KP_Add"):
            self.selector.radius += step

        elif event.char in ("-", "_") or event.keysym in ("minus", "underscore", "KP_Subtract"):
            self.selector.radius -= step

        self.selector.clamp_radius()

        self.redraw()

    def key_move(self, event):

        shift = (
            event.state & 0x0001
        ) != 0

        ctrl = (
            event.state & 0x0004
        ) != 0

        if shift and ctrl:
            step = MOVE_FINE

        elif shift:
            step = MOVE_MEDIUM

        else:
            step = MOVE_COARSE

        if event.keysym == "Left":
            self.selector.cx -= step

        elif event.keysym == "Right":
            self.selector.cx += step

        elif event.keysym == "Up":
            self.selector.cy -= step

        elif event.keysym == "Down":
            self.selector.cy += step

        self.selector.clamp_center()

        self.redraw()

    def save(self, event=None):

        self.selector.save_square()

        # Exits mainloop and destroys all widgets
        self.root.destroy()



def main(image_path, no_intro):

    root = tk.Tk()
    root.title(WINDOW_TITLE)
    # root.withdraw() # hide the main window

    if not no_intro:
        messagebox.showinfo(title="Intro", message="CircleCapture from https://github.com/Mark-MDO47/SnowGlobe-TFT-Gizmo\n\nLicense information in this directory under LICENSE and THIRD-PARTY-NOTICES.txt")


    need_image_file = True
    while need_image_file:
        need_image_file = False
        if not os.path.isfile(image_path):
            need_image_file = True
        if not need_image_file and (not os.path.splitext(image_path)[1].lower() in IMAGE_EXT_CHECK):
            need_image_file = True
        if need_image_file:
            image_path = select_image_file(DIR_HISTORY_FNAME)
        if image_path and (os.path.splitext(image_path)[1].lower() in IMAGE_EXT_CHECK):
            need_image_file = False
            break
        else:
            need_image_file = True
            keep_trying = messagebox.askretrycancel("Keep trying?", "Valid image file not selected. Keep trying?")
            if not keep_trying:
                break


    if (not need_image_file):
        print("image_path for App: |%s|" % image_path)
        App(root,image_path)

        root.mainloop()

    try:
        test = root.winfo_exists()
        if test:
            root.destroy()
    except:
        pass


if __name__ == "__main__":

    # for idx in range(len(sys.argv)):
    #     print("sys.argv[%d] = |%s|" % (idx, sys.argv[idx]))

    my_parser = argparse.ArgumentParser(prog='CircleCapture',
        formatter_class=argparse.RawTextHelpFormatter,
        description="capture a square/circle portion of one image into a *.bin file for display on the 2.1 or 2.8 inch round display",
        usage='%(prog)s {--no_intro} {filename.ext}',
        epilog="""Example:
python CircleCapture.py
  - will open file dialog to choose image file
python CircleCapture.py filename.ext
    will process image file without file dialog
python CircleCapture.py --no_intro filename.ext
....runs without introduction and pointer to license information

""")
    my_parser.add_argument("fname",nargs="?", default="NOT_SPECIFIED", help="Optional image filename")
    my_parser.add_argument('-no', '--no_intro',action='store_true', help='Do not show introduction and pointer to license information')
    args = my_parser.parse_args()

    image_path = "" if ("NOT_SPECIFIED" == args.fname) else args.fname
    print("args.fname=%s image_path=%s" % (args.fname, image_path))

    main(image_path, args.no_intro)
