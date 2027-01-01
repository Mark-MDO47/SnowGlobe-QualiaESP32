# SnowGlobe-QualiaESP32

I decided to make a bigger version of the Circuit Playground TFT Gizmo Snow Globe by Carter Nelson
- https://learn.adafruit.com/circuit-playground-tft-gizmo-snow-globe/
- My version https://github.com/Mark-MDO47/SnowGlobe-TFT-Gizmo

This bigger version of the SnowGlobe uses the Adafruit Qualia ESP32-S3 and comes in two sizes
- **GO BIG** uses the round 2.1" 480x480 TFT display. I used the touchscreen version since that was what I had in the spare parts bin.
- **GO BIGGER** uses the round 2.8" 480x480 TFT display. This one is not a touchscreen version since in this application we cannot touch the screen. Also it uses a different display controller than the 2.1" so requires a slightly different program.

Current Software versions for the round 2.1" and 2.8" display
- V2.0.0
- ToolsV0.9.2

| 2.1 display on the table | 2.8 display on table | 2.1 display on the tree |
| --- | --- | --- |
| <img src="https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/blob/master/resources/images/GoBig_OnTable_smudged.jpg" width="300" alt="Go Big Snowglobe on table - smudged to protect the guilty"> | <img src="https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/blob/master/resources/images/GoBigger_OnTable.jpg" width="300" alt="Go Bigger 2.8 Snowglobe display on table"> | <img src="https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/blob/master/resources/images/GoBig_BarefootFormal_1020x768_smudge.png" width="300" alt="Go Big Snowglobe - smudged to protect the guilty"> |

| Screen Comparison #1 | Screen Comparison #2  |
| --- | --- |
| <img src="https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/blob/master/resources/images/ThreeDisplays2.jpg" width="400" alt="All three displays fireplace scene"> | <img src="https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/blob/master/resources/images/ThreeDisplays3.jpg" width="400" alt="All 3 displays Popular Electronics"> |

| 2.8" ornament mount #1 | 2.8" ornament mount #2  | 2.8" ornament mount #3 |
| --- | --- | --- |
| <img src="https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/blob/master/resources/images/OrnamentStand_2.8_03.jpg" width="400" alt="3D printed stand"> | <img src="https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/blob/master/resources/images/OrnamentStand_2.8_04.jpg" width="400" alt="3D printed mount"> | <img src="https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/blob/master/resources/images/OrnamentStand_2.8_05.jpg" width="400" alt="3D printed mount"> |

**Table Of Contents**
* [Top](#snowglobe\-qualiaesp32 "Top")
* [The Plan](#the-plan "The Plan")
  * [Hardware for GO BIG and GO BIGGER](#hardware-for-go-big-and-go-bigger "Hardware for GO BIG and GO BIGGER")
    * [3D Printed Mount for GO BIG and GO BIGGER](#3d-printed-mount-for-go-big-and-go-bigger "3D Printed Mount for GO BIG and GO BIGGER")
    * [Entrance for USB Cable in Plastic Globe](#entrance-for-usb-cable-in-plastic-globe "Entrance for USB Cable in Plastic Globe")
      * [FIRST APPROACH DID NOT WORK](#first-approach-did-not-work "FIRST APPROACH DID NOT WORK")
* [Software Parts List](#software-parts-list "Software Parts List")
* [Software Starting Point - qualia_paint.py and tablegen.py](#software-starting-point-\--qualia_paintpy-and-tablegenpy "Software Starting Point - qualia_paint.py and tablegen.py")
* [Software Changes](#software-changes "Software Changes")
  * [New Approach Needed for CircuitPython 11](#new-approach-needed-for-circuitpython-11 "New Approach Needed for CircuitPython 11")
  * [Image File Format](#image-file-format "Image File Format")
  * [Overall Organization](#overall-organization "Overall Organization")
  * [Performance](#performance "Performance")
  * [Memory](#memory "Memory")
* [Tools - CircleCapture.py and CircleDirector.py](#tools-\--circlecapturepy-and-circledirectorpy "Tools - CircleCapture.py and CircleDirector.py")
* [Hardware Parts List Go Big 2.1](#hardware-parts-list-go-big-21 "Hardware Parts List Go Big 2.1")
* [Hardware Parts List Go Bigger 2.8](#hardware-parts-list-go-bigger-28 "Hardware Parts List Go Bigger 2.8")
* [Build First Steps - Factory Reset and Install Circuit Python](#build-first-steps-\--factory-reset-and-install-circuit-python "Build First Steps - Factory Reset and Install Circuit Python")
  * [Things to Know](#things-to-know "Things to Know")
  * [CircUp tool for libraries](#circup-tool-for-libraries "CircUp tool for libraries")
  * [Settings toml File](#settings-toml-file "Settings toml File")
  * [2.8 inch Display](#28-inch-display "2.8 inch Display")

## The Plan
[Top](#snowglobe\-qualiaesp32 "Top")<br>

### Hardware for GO BIG and GO BIGGER
[Top](#snowglobe\-qualiaesp32 "Top")<br>
The display for the 2.1" is found at https://www.adafruit.com/product/5792.

The display for the 2.8" is found at https://www.adafruit.com/product/5852.

It seems probable that I won't have to modify the program at all to switch between these two displays.
- Ha Ha Ha! ... and a mirthless chuckle! That was incorrect. The two displays use a different controller chip with different initialization etc.
- When all is said and done, just one line needed changing because Adafruit added the 2.8 to their list of supported displays.
- See [2.8 inch Display](#28-inch-display "2.8 inch Display")

#### 3D Printed Mount for GO BIG and GO BIGGER
[Top](#snowglobe\-qualiaesp32 "Top")<br>
My good buddy Jim created a 3D printed mount to hold the Qualia ESP32 board on the 2.1 inch or 2.8 inch display. Images are shown near the top of this page and below. Pay special attention to the rounded bump around one of the screw mounts; this is to provide extra grip area and strength near the USB port.

The Qualia board supports four #2.5 screws; it is designed for a screw length of 5mm or maybe 6mm inserted through the Qualia board. The mount is attached to the back of the display with super glue.

| 2.8" ornament mount orientation | 2.8" ornament mount strenghtening  | 2.8" ornament mount close-up |
| --- | --- | --- |
| <img src="https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/blob/master/resources/images/OrnamentMount_Orientation_small.jpg" width="400" alt="3D printed mount orientation"> | <img src="https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/blob/master/resources/images/OrnamentMount_Strengthening_small.jpg" width="400" alt="3D printed mount strengthening"> | <img src="https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/blob/master/resources/images/OrnamentMount_small.jpg" width="400" alt="3D printed mount close-up"> |

#### Entrance for USB Cable in Plastic Globe
[Top](#snowglobe\-qualiaesp32 "Top")<br>
Since I am using external power (USB-C), I need an entrance hole into the clear plastic globe. 

##### FIRST APPROACH DID NOT WORK
[Top](#snowglobe\-qualiaesp32 "Top")<br>
**UPDATE** - This first approach did not turn out well. Several attempts to add strain relief for the USB cable failed because it is so close to the globe there is no room to put it in.

**UPDATE** - Also I came to the conclusion that I didn't want the picture to point horizontally out, I wanted it to face up a little bit so it could be placed lower and be visible to folks of different heights. Current plan is to have the cut right on the edge of a half-globe. This will require some touch up after melting it, and will affect how well the globe holds together. We will see...

Using the 3-D printed mount and an 90 mm globe, I wanted to place the hole to the side far enough that it straightens out the image to avoid doing fractional rotations of the image.

I put together some scrap wood and made a jig to hold the globe in position when melting the hole using a plastic repair tool. After some experimentation, I placed a mark where the center line of the hole would touch and another which would be directly below the hole in the tab of the plastic globe when positioned correctly.

| Top View | Side View  |
| --- | --- |
| <img src="https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/blob/master/resources/images/SnowGlobeJig_Top.jpg" width="400" alt="Plastic Globe Jig Top View"> | <img src="https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/blob/master/resources/images/SnowGlobeJig_Side.jpg" width="400" alt="Plastic Globe Jig Side View"> |

## Software Parts List
[Top](#snowglobe\-qualiaesp32 "Top")<br>
Here is a list of the software, both used in the 2.1 and 2.8 ornaments and used in preparation of hardware or image files for the ornaments. If there are multiple links in the **Where** column, the last one leads to the code or instructions and the previous ones lead to description or explanations.

| Name | Description | Where |
| --- | --- | --- |
| Factory Reset & Config | how to configure the Qualia ESP32-S3 for Circuit Python | [Build First Steps - Factory Reset and Install Circuit Python](#build-first-steps-\--factory-reset-and-install-circuit-python "Build First Steps - Factory Reset and Install Circuit Python") |
| code.py | the code that runs in the ornament for 2.1 and 2.8 displays | - https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/blob/master/GO_BIG.md#software-starting-point---qualia_paintpy-and-tablegenpy<br> - https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/blob/master/GO_BIG.md#overall-organization<br> - https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/tree/master/code_GO_BIG_2.1<br> - https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/tree/master/code_GO_BIG_2.8 |
| CircleCapture | utility to select and capture a square portion of an image for the round display | - [Tools - CircleCapture.py and CircleDirector.py](#tools-\--circlecapturepy-and-circledirectorpy "Tools - CircleCapture.py and CircleDirector.py")<br>- https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/tree/master/code_CircleDirector_CircleCapture |
| CircleDirector | utility to step CircleCapture through a directory of images | - [Tools - CircleCapture.py and CircleDirector.py](#tools-\--circlecapturepy-and-circledirectorpy "Tools - CircleCapture.py and CircleDirector.py")<br>- https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/tree/master/code_CircleDirector_CircleCapture |
| mdo_tablegen | utility to read square image and converts to binary format - **NO LONGER NEEDED FOR the 2.1 inch and 2.8 inch displays - see CircleCapture and CircleDirector** |  [Software Starting Point - qualia_paint.py and tablegen.py](#software-starting-point-\--qualia_paintpy-and-tablegenpy "Software Starting Point - qualia_paint.py and tablegen.py")<br>https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/tree/master/code_qualia_paint/mdo_qualia_paint<br>https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/tree/master/code_qualia_paint/mdo_tablegen_and_hextable |

## Software Starting Point - qualia_paint.py and tablegen.py
[Top](#snowglobe\-qualiaesp32 "Top")<br>

**UPDATE - tablegen NO LONGER NEEDED FOR the 2.1 inch and 2.8 inch displays - see CircleCapture.py**

The origin for **mdo_tablegen.py** (second stage of image processing after **CircleCapture.py**) is an Adafruit example called **tablegen.py**.<br>
The origin for **mdo_2.1_round_ornament.py** and **mdo_2.8_round_ornament.py** (the code running in the 2.1 inch and 2.8 inch ornaments) is an Adafruit example call **qualia_paint.py**.

The original Adafruit **tablegen.py** and **hextable.py** can be found here:
- https://github.com/adafruit/Uncanny_Eyes commit d2103e84aa33da9f6924885ebc06d880af8deeff
- https://github.com/Mark-MDO47/expt_AdaFruit_TTL666_display/blob/master/mdo_qualia_paint/fromAdafruit_Uncanny_Eyes/tablegen.py and hextable.py

The original Adafruit **qualia_paint.py** can be found here:
- https://docs.circuitpython.org/projects/qualia/en/latest/examples.html
- https://github.com/Mark-MDO47/expt_AdaFruit_TTL666_display/blob/master/mdo_qualia_paint/fromAdafruit_examples/qualia_paint__latest_2025-12-19.py

The beginnings of my modifications and experiments from this code base is described here
- https://github.com/Mark-MDO47/expt_AdaFruit_TTL666_display/blob/master/README.md#mdo_qualia_paint

I made **mdo_** versions of the Adafruit examples **qualia_paint.py** and **tablegen.py**.
- https://github.com/Mark-MDO47/expt_AdaFruit_TTL666_display/tree/master/mdo_qualia_paint
- **mdo_tablegen.py** creates a .bin file from any of .jpg, .png or .bmp. The .bin is in exactly the correct format for use on these circular TFT displays.
- **mdo_qualia_paint.py** reads these .bin files and can swap between them (plus other functionality not used for the SnowGlobe).

As we shall see, **mdo_qualia_paint.py** was then changed to operate as **mdo_2.1_round_ornament.py** and **mdo_2.8_round_ornament.py**.

Also, **mdo_tablegen.py** was incorporated into the tool **CircleCapture.py**.

## Software Changes
[Top](#snowglobe\-qualiaesp32 "Top")<br>
Following is a description of the modifications from **mdo_qualia_paint.py** to **mdo_2.1_round_ornament.py** and **mdo_2.8_round_ornament.py**.
- It also has a short description of the modifications from **tablegen.py** to **mdo)_tablegen.py**

### New Approach Needed for CircuitPython 11
[Top](#snowglobe\-qualiaesp32 "Top")<br>
I had been using an older version of CircuitPython and just (2026-12-31) tried to setup a Qualia ESP32-S3 with CircuitPython 11.0.1 and there is not enough room for very many pictures. It used to hold 20.

I need  to cut down on the libraries that get copied onto the board. Two options:
- Prune unnecessary lib files (which will need re-examination each new CircuitPython version).
- Make a dramatic change to the code. This method might allow copying ZERO libraries to the llb folder.

With the help of my good friend the AI/SI Gemini, the code changes were not as severe as I thought.<br>
The new version copies NO ibraries to the llb folder, and allows storing 26 images with CircuitPython version 11.0.1.<br>
As before, there is a one-line difference between the 2.1 inch and 2.8 inch version.

This new version of the SnowGlobe-QualiaESP32 will be V2.0.0.
- The 2.1 inch version of the code will probably not get updated after V2.0.0. My plan is to implement PWN control of display brightness, and this will require some hardware mods to the QualiaESP32 board that could allow damage to the 2.1 inch display since that display cannot handle as much current to the LCD light.
- 

### Image File Format
[Top](#snowglobe\-qualiaesp32 "Top")<br>
When I started on **mdo_qualia_paint.py** I used **mdo_tablegen.py** to read an image file (.bmp, .png, .jpg) and create the C-language ***.h** file for the 16-bit RBG 565 format, then read that *.h file in **mdo_qualia_paint.py** and convert it at runtime to binary on the board. This took about 2.5 minutes to boot **mdo_qualia_paint.py** even after cropping the left 1/3 of the picture that is used for its controls.

I modified **mdo_tablegen.py** to also create a **.bin** file that is a big-endian version of the data in raw binary. It now takes about 15 seconds to boot **mdo_qualia_paint.py** reading this **.bin** file.

This **mdo_tablegen.py** will work for the Snow Globe project too. Maybe some minor changes...
- Ha! Minor changes! see https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/tree/master/code_CircleDirector_CircleCapture

### Overall Organization
[Top](#snowglobe\-qualiaesp32 "Top")<br>
The **mdo_2.1_round_ornament.py** or **mdo_2.8_round_ornament.py** programs (derived originally from **qualia_paint.py**) start running the **main()** routine.<br>
```python
if __name__ == "__main__":
    main()
```

**main()** gets the display hardware initialized and holds several key structures
- **img_565** - a preallocated buffer for RGB 565 pixels, arranged per .bin file which is width-first
  - this will hold the unmodified background image
- **bitmap** - this is the image as displayed. If pixels are filled in here and auto_refresh set to True, it will show on the screen.
- **list_of_bin** - list of .bin files in **pix** directory, sorted alphabetically 
- **G_FLAKE_REGIONS** - list of [x_bgn, x_end, y_bgn, y_end] regions for snowflakes. Size and position are somewhat random.

The primary actions of **main()** are
- load_bitmap() - loads the first background image
- start_snow() - puts "random-sized" snowflakes on "random-locations" in entire range of background image
- while True:
  - if time for this background image has expired, pick next image and do load_bitmap() and start_snow()
  - else do move_snow() - if snowflake hits the bottom, it will refresh the snowflake into the top region of the display. Snowflakes move proportional to linear size (eat your heart out Isaac Newton!).

### Performance
[Top](#snowglobe\-qualiaesp32 "Top")<br>
It still takes 15 seconds to load the **.bin**; I expected longer since we aren't cropping off 1/3 of the picture like mdo_qualia_paint. It takes 25 seconds from power-on but 15 seconds from storing program on USB drive. When looping with a 5 second delay for snow movement it takes 12 seconds, so it seems to take about 7 seconds to actually read .bin, display it, and start snow once the program is initialized.
- This process shows as the snow holding still while reading .bin followed by a sweep across the screen replacing the background image, then appearance of snowflakes.

On the other hand, the snow movement is definitely jerky compared to the TFT-Gizmo version.

### Memory
[Top](#snowglobe\-qualiaesp32 "Top")<br>
One of the issues with the TFT-Gizmo version that I have not resolved is that if it tries to load background images one after another it will eventually crash from not being able to allocate the memory. This was something I wanted to absolutely not have happen in this Qualia round display version.

I create the python list (type []) for img_565 early on and keep it in scope so we don't fragment RAM by allocating/deallocating it over and over.
- This retains the 16-bit pixel information of the current background image. That will be a handy thing to have around as we move the snow sprites around.
- This seems to be working - no RAM crashes - see robustness test below.

## Tools - CircleCapture.py and CircleDirector.py
[Top](#snowglobe\-qualiaesp32 "Top")<br>
**CircleCapture.py** is a utility to capture a square/circle portion of one image into a *.bin file for display on the 2.1 or 2.8 inch round display.

**CircleDirector.py** is a utility that steps CircleCapture through an entire directory of image files.

Both of these can be compiled into *.exe files that can be run by double-clicking. I have done this for Windows files.

You can read details about the installation, compilation, and usage of these tools (and also see the source code of the tools) here:
- https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/tree/master/code_CircleDirector_CircleCapture

Here is an image of **CircleCapture.py** in action<br>
<img src="https://github.com/Mark-MDO47/SnowGlobe-QualiaESP32/blob/master/resources/images/circle_capture_robots.jpg" width="400" alt="Circle Selector window">


## Hardware Parts List Go Big 2.1
[Top](#snowglobe\-qualiaesp32 "Top")<br>
| GO BIG 2.1 Hardware | Description | URL |
| --- | --- | --- |
| Qualia ESP32-S3 RBG-666 40p TFT | Special TFT ESP32-S3 board | https://www.adafruit.com/product/5800 |
| 2.1 inch 480x480 Cap Display | TFT round display 2.1" | https://www.adafruit.com/product/5792<br>Do NOT remove plastic cover on display connector |
| Clear Fillable Ornaments Balls 80mm/3.15" | Clear Plastic DIY Ornament 3.15 inch | https://www.amazon.com/dp/B0CF2GXVSN |
| USB C Charger Block, Dual Port Type C Wall Charger Fast Charging 20W Power Adapter Cube (note: also has USB-A output) | USB charger | https://www.amazon.com/dp/B0CPSBD68W?th=1 |
| Itramax Micro USB Extension Cable 20FT (note: flat cable USB-A to USB-C) | USB cable | https://www.amazon.com/dp/B0DFPPSPTW&th=1 |

Note: even though the **GO BIG** display itself is 2.1 inch there is some device space surrounding the display edge so this ornament ball fits nicely on top of the display. To use the back part of the ornament ball I will have to make a cut and leave the rest of the electronics on the outside. I have ordered some 4 inch ornament balls but they won't be here before Christmas.
- For now I just folded the display and ESP32-S3 over into one-half of the globe with bubble-wrap to maintain electrical isolation, then used foam and tape to hold it in. I thought I had destroyed it but it still worked. Had to pay attention so that the USB connection could be made but it looks surprisingly good!

## Hardware Parts List Go Bigger 2.8
[Top](#snowglobe\-qualiaesp32 "Top")<br>
| GO BIGGER 2.8 Hardware | Description | URL |
| --- | --- | --- |
| Qualia ESP32-S3 RBG-666 40p TFT | Special TFT ESP32-S3 board | https://www.adafruit.com/product/5800 |
| 2.8 inch 480x480 Cap Display | TFT round display 2.8" | https://www.adafruit.com/product/5852<br>Do NOT remove plastic cover on display connector |
| Clear Fillable Ornaments Balls 90mm | 90,80,70mm plastic DIY ornament 24Pack | https://www.amazon.com/dp/B0FQJL6NLH |
| USB C Charger Block, Dual Port Type C Wall Charger Fast Charging 20W Power Adapter Cube (note: also has USB-A output) | USB charger | https://www.amazon.com/dp/B0CPSBD68W?th=1 |
| Option-A: Itramax Micro USB Extension Cable 20FT 2Pack (note: flat cable USB-A to USB-C) | USB cable | https://www.amazon.com/dp/B0DFPPSPTW |
| Option-B: Itramax USB Extension Cable White Flat 10FT 2Pack | USB-A extender cable | https://www.amazon.com/Itramax-Extension-USB-Compatible-Weatherproof/dp/B0DCNJCSS3/?th=1 |
| Option-B: Smays Short 1ft USB C Cable USB A to Type C 20-Pack white | Short USB-A to USB-C cable | https://www.amazon.com/dp/B0DMSPR6XF |

Note: having the SnowGlobe hardware directly attached to the USB cable causes the hardware to shift around when the cable is inserted and removed. Using a USB extension cable with an always-attached short USB cable on the SnowGlobe is my latest attempt to solve this. I plan to try some moldable plastic on the hole in the SnowGlobe to fix the short USB cable in place. Since the hole will be in the back of the SnowGlobe, this should not be visible from the front.

I looked at doing a similar thing with a USB adapter but this looked tricky. One issue is that connecting and disconnecting would still be applying pressure on the SnowGlobe, even if the adapter was embedded in moldable plastic. Also that forces the ESP32-S3 board to be in a particular place in the SnowGlobe.

With a short USB cable, the physical affects of connecting and disconnecting are buffered by the short cable bending.

## Build First Steps - Factory Reset and Install Circuit Python
[Top](#snowglobe\-qualiaesp32 "Top")<br>
Here is how to configure the Qualia ESP32-S3 for Circuit Python<br>

**NOTE: CHANGES COMING TO STEP 4**<BR>
The number and size of libraries for CircuitPython keep growing. As of CircuitPython version 11 I changed the SnowGlobe-QualiaESP32 code to make more space for the data files; it now runs with an empty lib directory and can hold 26 images with CircuitPython version 11.0.1.

| Step | Description | URL |
| --- | --- | --- |
| 1 | Factory Reset [1] [2] | https://learn.adafruit.com/adafruit-qualia-esp32-s3-for-rgb666-displays/factory-reset<br>https://github.com/adafruit/Adafruit-Qualia-S3-RGB666-PCB/tree/main/factory-reset<br><br>Most general way is WebSerial using the *.bin |
| 2 | FW Update [2]<br> A.K.A Tiny UF2 reload | https://learn.adafruit.com/adafruit-qualia-esp32-s3-for-rgb666-displays/factory-reset<br>&nbsp;&nbsp;&nbsp;&nbsp;Search for OPEN INSTALLER Method for UF2 Bootloader Installation<br><br> Again WebSerial is your friend using the *.bin |
| 3 | Install CircuitPython | https://learn.adafruit.com/adafruit-qualia-esp32-s3-for-rgb666-displays/circuitpython-display-setup<br>https://circuitpython.org/board/adafruit_qualia_s3_rgb666/<br><br>You should be able to copy the *.uf2 onto the "TFT_S3BOOT" disk |
| NO LONGER NEEDED | NO LONGER NEEDED | NO LONGER NEEDED |
| NO STEP 4 | Install Library Bundle [3] | https://docs.circuitpython.org/projects/qualia/en/latest/<br>https://learn.adafruit.com/adafruit-qualia-esp32-s3-for-rgb666-displays/circuitpython-libraries<br>https://circuitpython.org/libraries<br><br>Copy the contents of the lib directory to the lib directory on the "CIRCUITPY" disk |

Note [1]
- Be aware that the "learn" for factory reset says "The Qualia ESP32-S3 microcontroller ships running a circular rainbow gradient example for the round 480x480 display". They are talking about a display such as the 2.1 inch round using the TL021WVC02CT-B1323 controller, not the 2.8 inch round using the TL028WVC01-B1621A controller.

Note [2]
- May need to use the Adafruit WebSerial ESPTool to do Factory Reset and Tiny UF2 reload.
  - https://adafruit.github.io/Adafruit_WebSerial_ESPTool/

Note [3]
- After Version 2.0.0 of the SnowGlobe code, we don't copy anything into /lib and there is room for 26 image 480x480 *.bin files in the pix directory.
- If there are 26 *.bin files there and you try to over-write one of the files, it will say not enough room. In that case you must delete the file you are going to over-write first, then copy.

### Things to Know
| To Know | Where |
| --- | --- |
| UF2 Bootloader details | https://learn.adafruit.com/adafruit-hallowing/uf2-bootloader-details |
| settings.toml file | [settings toml file](#settings-toml-file "settings toml file") |
| USB drive CIRCUITPY is read-only | Linux: (A) eject CIRCUITPY (B) unplug, delay 5 sec, plug-in Qualia |

I am following instructions here
- https://learn.adafruit.com/adafruit-qualia-esp32-s3-for-rgb666-displays/overview
- https://learn.adafruit.com/adafruit-qualia-esp32-s3-for-rgb666-displays/factory-reset 

I am using the latest *.uf2 from https://circuitpython.org/board/adafruit_qualia_s3_rgb666/
- Choose your board from https://circuitpython.org/downloads to get latest download
- I no longer need to copy any library files to the ESP32-S3 /lib directory

Somehow my ESP32-S3 did not respond to a double-tap on reset, so I did a factory reset and reloaded the UF2 bootloader. I followed the instructions here and it worked the first time.
- https://learn.adafruit.com/adafruit-qualia-esp32-s3-for-rgb666-displays/install-uf2-bootloader

I downloaded the **MU** editor as per instructions. It connected up to the ESP32-S3 board and its serial port. No red LED though.<BR>
Looks like sometimes I need to reset after saving new code MU.

### CircUp tool for libraries
[Top](#snowglobe\-qualiaesp32 "Top")<br>

**NO LONGER NEEDED SINCE V2.0.0** but still may be of interest.

https://learn.adafruit.com/adafruit-qualia-esp32-s3-for-rgb666-displays/circuitpython-libraries

Use the CircUp tool to update the libraries, or else copy the entire new Adafruit library.
- https://learn.adafruit.com/keep-your-circuitpython-libraries-on-devices-up-to-date-with-circup/usage

### Settings toml File
[Top](#snowglobe\-qualiaesp32 "Top")<br>

Should probably set the following in **settings.toml** file; enclose strings within double-quotes ""
- https://docs.circuitpython.org/en/latest/docs/environment.html

| Parameter | Description | Comments |
| --- | --- | ---  |
| CIRCUITPY_WEB_API_PASSWORD | Password required to make modifications to the board from the Web Workflow | I just set this to nonsense so it won't connect |
| CIRCUITPY_WIFI_PASSWORD | Wi-Fi password used to auto connect to CIRCUITPY_WIFI_SSID | None |
| CIRCUITPY_WIFI_SSID | Wi-Fi SSID to auto-connect to even if user code is not running | None |
| CIRCUITPY_HEAP_START_SIZE | size of heap at startup | for qualia 3072000 seems good, but usually not needed |
| CIRCUITPY_PYSTACK_SIZE | size of stack at startup | for qualia 4000 seems good, but usually not needed |

### 2.8 inch Display
[Top](#snowglobe\-qualiaesp32 "Top")<br>
**THE EASY WAY**<br>
As usual, there is a downside to every easy path. If you use this method (as I did before version V2.0.0) then the libraries copied to the /lib directory limit the number of images that can be stored.

Still this method might be useful for projects that don't need the space for data files.

There is an example pointed to below that shows that ROUND28 is now an available option to Qualia (search for **ROUND28** or **Wed Nov 06, 2024 10:06 am** by adafruit_support_carter
- https://forums.adafruit.com/viewtopic.php?p=1034614&hilit=tl028wvc01+2.8+480x480#p1034614

This means I can use the 2.8 inch display by changing one line. All the initialization and usage of a new controller chip are taken care of automagically.

```python
<<<2.1 inch display>>>
    G_GRAPHICS = Graphics(Displays.ROUND21, default_bg=None, auto_refresh=False)
<<<2.8 inch display>>>
    G_GRAPHICS = Graphics(Displays.ROUND28, default_bg=None, auto_refresh=False)
```

**THE HARD WAY**<BR>
As of version V2.0.0, the initialization sequences for the 2.1 and 2.8 inch round displays are copied into the code and no library files are needed in the /lib directory. This allows storage for 26 images.

See the source code comments in the code_GO_BIG_2.1 and code_GO_BIG_2.8 directories for details of how this was done.

