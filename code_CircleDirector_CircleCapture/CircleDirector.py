"""
CircleDirector.py - step CircleCapture.exe through a directory of images
https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32
"""

import os
import sys
import copy
import subprocess
import argparse

from tkinter import filedialog
from tkinter import messagebox
from pathlib import Path

CIRC_CAPT_EXECUTABLES = "CircleCapture.exe" # "CircleCapture.exe CircleCapture.py"
IMAGE_EXTENSIONS = ("*.heic *.heif *.jpg *.jpeg *.png *.bmp *.webp *.tif *.tiff")
CIRC_IMAGES_DIR = "circle_images"

###################################################################################
# main() routine
#
def main(argv_0):
    # take a first guess at where things are
    #    if argv_0 ends with .py then the path is probably join(CWD,argv_0) without the named .py
    #    if the argv_0 ends with .exe then the path is probably just argv_0 without the named .exe
    cwd_dir = Path(os.getcwd())

    # first we will get the path to our .py or .exe
    argv_0_dir, argv_0_fname = os.path.split(argv_0)
    if -1 != argv_0_fname.lower().find(".py"):
        exe_dir = os.path.join(cwd_dir,argv_0_dir)
    elif -1 != argv_0_fname.lower().find(".exe"):
        exe_dir = argv_0_dir
    else: # not sure about this, let's take a guess
        exe_dir = os.path.join(cwd_dir,CIRC_IMAGES_DIR)
    # now look for ourselves in that directory as a check
    if not os.path.isfile(os.path.join(exe_dir,argv_0_fname)):
        exe_dir = cwd_dir # best I can think of

    # look for CircleCapture in that same directory
    for fname in CIRC_CAPT_EXECUTABLES.split(" "):
        circ_capt_exe = os.path.join(cwd_dir,fname)
        if os.path.isfile(circ_capt_exe):
            break
        else:
            circ_capt_exe = ""

    # things that will help us tell if we found what we need
    IMAGE_EXT_CHECK = IMAGE_EXTENSIONS.replace("*", "").split(" ")
    CIRC_CAPT_EXE_CHECK = CIRC_CAPT_EXECUTABLES.replace("*", "").split(" ") # replace there if base changed without looking at code
    list_images = [] # we will use length to determine if images in selected directory
    keep_trying = True

    # subprocess.CREATE_NO_WINDOW is Windows only; causes exception for Linux/Mac
    cflags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0

    # calculate my_filetypes and my_title for the file dialog box
    my_filetypes = []
    my_title = ""
    for a_fname in CIRC_CAPT_EXE_CHECK:
        my_title += a_fname if (0 == len(my_title)) else " or " + a_fname
        a_ext = os.path.splitext(a_fname)[1].lower()
        my_filetypes.append(((a_fname, "*" + a_ext)))
    my_filetypes.append(("All files", "*.*"))

    # loop until we find (CircleCapture.exe or CircleCapture.py) or user chooses to not keep_trying
    ret_file_name = CIRC_CAPT_EXE_CHECK[0]
    while keep_trying and ((not os.path.isfile(circ_capt_exe)) or (ret_file_name not in CIRC_CAPT_EXE_CHECK)):
        circ_capt_exe = filedialog.askopenfilename(initialdir=cwd_dir,
                title="Select %s" % my_title,
                filetypes=my_filetypes)
        ret_file_name = ""
        if circ_capt_exe and (0 != len(circ_capt_exe)):
            ret_file_name = os.path.split(circ_capt_exe)[1]
        if ret_file_name not in CIRC_CAPT_EXE_CHECK:
            keep_trying = messagebox.askretrycancel("Keep trying?", "%s not selected. Keep trying?" % my_title)

    """
    # Too many oddities if we have python script - maybe they don't have the right libraries, etc.'
    # if circ_capt_exe is a python file script (not an executable), see if the user has a python environment to try it in
    if os.path.splitext(circ_capt_exe)[1].lower() in (".py"):
        a_split = os.path.split(circ_capt_exe)
        xbase_path = a_split[0]
        fname = a_split[1]
        run_string_list = ("python", "--version")
        result = subprocess.run(run_string_list, creationflags=cflags,
                    capture_output=True, cwd=xbase_path)
        text = result.stdout.decode("utf-8", errors="replace")
        if -1 == text.lower().find("python"):
            messagebox.showerror(
                title="ERROR: No Python in Path",
                message="You selected %s but there is no python interpretter in your PATH.\nPlease search for above message in\nhttps://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/blob/master/README.md\nto see alternatives." % fname
            )
            keep_trying = False
    """


    # loop until we find a directory with images or user chooses to not keep_trying
    circle_images_dir = os.path.join(exe_dir,CIRC_IMAGES_DIR)
    while keep_trying and (0 == len(list_images)):
        if not os.path.isdir(circle_images_dir):
            circle_images_dir = filedialog.askdirectory(initialdir=cwd_dir,
                title="Select directory with Images to process")
            if not circle_images_dir:
                keep_trying = messagebox.askretrycancel("Keep trying?", "Directory with Images not selected. Keep trying?")
                circle_images_dir  = ""
                continue

        list_images = os.listdir(circle_images_dir)
        for idx in range(len(list_images)-1,-1,-1):
            ext_lc = os.path.splitext(list_images[idx])[1].lower()
            # generated image files are *_circle.png so don't keep those
            if (0 == len(ext_lc)) or (ext_lc not in IMAGE_EXT_CHECK) or (-1 != list_images[idx].find("_circle.")):
                list_images.pop(idx) # remove this one from the list

        if 0 == len(list_images):
            keep_trying = messagebox.askretrycancel("Keep trying?", "Selected directory had no Images. Keep trying?")
            circle_images_dir  = ""

    # we either have our *.exe/*.py file and the image directory or we don't
    if not keep_trying:
        return

    # we will start in the current working directory of the *.exe/*.py
    a_split = os.path.split(circ_capt_exe)
    xbase_path = a_split[0]

    # Our run string either starts with python or it doesn't (NOTE - it doesn't, I gave up)
    #   we use a list to avoid issues with blank spaces in paths
    tmp_string_list = []
    if -1 != a_split[1].lower().find(".py"):
        tmp_string_list.append("python")
    tmp_string_list.append(circ_capt_exe)

    # step through the image files one at a time
    my_flags_list = [] # the first time through we display the info/license screen
    for name in list_images:
        full_name_list = [os.path.join(circle_images_dir,name)]
        run_string_list = copy.deepcopy(tmp_string_list)
        if 0 != len(my_flags_list):
            run_string_list += my_flags_list
        run_string_list += full_name_list
        my_flags_list = ["--no_intro"] # all but first time don't display
        result = subprocess.run(run_string_list, creationflags=cflags,
                    capture_output=True, cwd=xbase_path)
        text = result.stdout.decode("utf-8", errors="replace")
        print("Output for %s:\n%s" % (name, text))
        print("")

    # end main()

###################################################################################
# "__main__" processing for CircleDirector
#
# use argparse to process command line arguments
# python CircleDirector.py -h to see what the calling sequence is
#
if __name__ == "__main__":
    # messagebox.showinfo(title="CWD Info", message="%s\n%s" % (sys.argv[0], os.getcwd()))

    my_parser = argparse.ArgumentParser(prog='CircleDirector',
        formatter_class=argparse.RawTextHelpFormatter,
        description="step %s through a directory of images" % CIRC_CAPT_EXECUTABLES,
        epilog="""Example:
python CircleDirector.py
   easiest when CircleDirector is run from the same directory as %s
   and optionally with a subdirectory named %s
python CircleDirector.py
   if no %s found, open dialog to find it
   if no %s found, open dialog to find it
""" % (CIRC_CAPT_EXECUTABLES, CIRC_IMAGES_DIR, CIRC_CAPT_EXECUTABLES, CIRC_IMAGES_DIR),
        usage='%(prog)s')
    args = my_parser.parse_args()

    # all the real work is done here
    main(sys.argv[0])

    # end of "__main__"
