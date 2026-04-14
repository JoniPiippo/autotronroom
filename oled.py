from luma.core.interface.serial import i2c
from luma.oled.device import ssd1306
from luma.core.render import canvas
from PIL import Image, ImageOps, ImageFont
import os

font_path = "/usr/share/fonts/truetype/noto/NotoMono-Regular.ttf"
big_font = ImageFont.truetype(font_path, 16)   # 16 is a good 'big' size
bigger_font = ImageFont.truetype(font_path, 20)

serial = i2c(port=1, address=0x3C)
device = ssd1306(serial)

def logo():
    # 1. Load the logo with Alpha
    img_path = os.path.abspath(os.path.join(os.path.dirname(__file__), 'logo.png'))
    raw_image = Image.open(img_path).convert("RGBA")

    # 2. Create a black background specifically the size of your OLED (128x64)
    # SSD1306 is usually 128x64, but 'device.size' grabs it automatically
    bg_color = (0, 0, 0, 255)
    final_bg = Image.new("RGBA", device.size, bg_color)

    # 3. Resize the logo so it FITS inside 128x64 without stretching
    # ImageOps.contain keeps the aspect ratio perfect
    logo_resized = ImageOps.contain(raw_image, device.size)

    # 4. Calculate position to center the logo on the black background
    bg_w, bg_h = device.size
    logo_w, logo_h = logo_resized.size
    offset = ((bg_w - logo_w) // 2, (bg_h - logo_h) // 2)

    # 5. Paste the logo onto the center of the background
    final_bg.paste(logo_resized, offset, logo_resized)

    # 6. Final conversion to 1-bit for the OLED
    image = final_bg.convert("L").convert("1")

    # 7. Display
    device.display(image)

def clear():
    device.clear()

def spotify_vol(vol):
    with canvas(device) as draw:
        # The strings we want to display
        line1 = "Spotify"
        line2 = f"Volume {vol}%"
        
        # 2. Calculate text dimensions for Line 1
        # anchor="mt" means "Middle-Top" alignment
        # 64 is the center of a 128-pixel wide screen
        draw.text((64, 5), line1, font=big_font, fill="white", anchor="mt")
        
        # 3. Calculate text dimensions for Line 2
        draw.text((64, 25), line2, font=big_font, fill="white", anchor="mt")
        
        # 4. The Volume Bar (Bottom)
        # Outline box
        draw.rectangle([0, 52, 126, 62], outline="white", fill="black")
        
        # Calculate fill (Width is 122 pixels inside)
        fill_width = int((vol / 100) * 122)
        
        # Fill the box
        if fill_width > 0:
            # We draw a smaller rectangle inside the outline
            draw.rectangle([2, 54, 2 + fill_width, 60], outline="white", fill="white")

def firefox_vol(vol):
    with canvas(device) as draw:
        draw.text((5, 10), "Firefox Volume", fill="white")
        
        draw.text((95, 22), f"{vol}%", fill="white")
        
        draw.rectangle([0, 52, 126, 62], outline="white", fill="black")
        
        fill_width = int((vol / 100) * 122)
        
        if fill_width > 0:
            draw.rectangle([2, 54, 2 + fill_width, 60], outline="white", fill="white")

def play_change(action):
    with canvas(device) as draw:
        # 1. Draw what Text (Centered)
        draw.text((64, 0), action.upper(), font=bigger_font, fill="white", anchor="mt")
        
# 2. Draw Visual Icons based on action
        if action == "pause/play":
            # Two vertical bars
            draw.rectangle([44, 25, 50, 45], fill="white")
            draw.rectangle([58, 25, 64, 45], fill="white")
            draw.polygon([(69, 25), (69, 45), (83, 35)], fill="white")

        elif action == "next":
            # Triangle + Bar
            draw.polygon([(50, 25), (50, 45), (70, 35)], fill="white")
            draw.rectangle([72, 25, 76, 45], fill="white")
            
        elif action == "prev":
            # Bar + Triangle
            draw.rectangle([50, 25, 54, 45], fill="white")
            draw.polygon([(76, 25), (76, 45), (56, 35)], fill="white")

def prog_switch(prog):
    with canvas(device) as draw:
        # 1. Top Label
        draw.text((64, 0), "SWITCHED TO:", font=big_font, fill="white", anchor="mt")
        
        # 2. Main Program Name (Big)
        draw.text((64, 24), prog.upper(), font=bigger_font, fill="white", anchor="mt")
        
        # 3. Decorative Icon (A small diamond under the text)
        # Center is 64. Diamond points: Top, Right, Bottom, Left
        draw.polygon([(64, 50), (70, 57), (64, 64), (58, 57)], outline="white", fill="white")
        
        # 4. Horizontal lines for style
        draw.line([10, 57, 50, 57], fill="white")
        draw.line([78, 57, 118, 57], fill="white")