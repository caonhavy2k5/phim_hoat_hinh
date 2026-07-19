import asyncio
import edge_tts
import json
import os
import textwrap
from PIL import Image, ImageDraw, ImageFont

# VOICE = {
    #    en-US-AnaNeural: trẻ em
#     "Jenny": "en-US-JennyNeural",      # nữ tự nhiên
#     "Aria": "en-US-AriaNeural",        # rất truyền cảm
#     "Emma": "en-US-EmmaNeural",        # nhẹ nhàng
#     "Michelle": "en-US-MichelleNeural",# podcast
#     "Guy": "en-US-GuyNeural",          # nam
#     "Davis": "en-US-DavisNeural"       # nam trầm
# }
VOICE = {
    "emily": {
        "voice": "en-US-AriaNeural",
        "rate": "-15%",
        "pitch": "-2Hz"
    },
    "mom": {
        "voice": "en-US-EmmaNeural",
        "rate": "-10%",
        "pitch": "+0Hz"
    },
    # "narrator": {
    #     "voice": "en-US-JennyNeural",
    #     "rate": "-8%",
    #     "pitch": "+6%"
    # }
}

import re

def make_story_text(text):
    # Chuẩn hóa khoảng trắng
    text = re.sub(r"\s+", " ", text).strip()

    # Dấu chấm nghỉ dài
    text = text.replace(".", "... ")

    # Dấu phẩy nghỉ ngắn
    text = text.replace(",", ", ")

    # Giữ cảm xúc
    text = text.replace("!", "! ")
    text = text.replace("?", "? ")

    return text

# 1. Hàm tạo âm thanh (đã có cơ chế bỏ qua lỗi)
async def generate_voice(text, output_path, scene):
    text = text.strip() or "."
    cfg = VOICE["emily"] if scene.get("char") == "emily" else VOICE["mom"]
    try:
        communicate = edge_tts.Communicate(make_story_text(text),
                                           voice=cfg["voice"],
                                           rate=cfg["rate"],
                                           pitch=cfg["pitch"])
        await communicate.save(output_path)
        print(f"Đã tạo âm thanh: {output_path}")
        return True
    except Exception as e:
        print(f"!!! Lỗi tại {output_path}: {e}")
        return False
    
base_dir = f"MyAnimationProject/Episodes"

async def create_all_voices(script_file, ep):
    with open(script_file, "r", encoding="utf-8") as f:
        script = json.load(f)
        
    if not os.path.exists(f"{base_dir}/assets/audios"):
        os.makedirs(f"{base_dir}/assets/audios")
        
    for i, scene in enumerate(script):
        output_path = f"{base_dir}/Ep{ep}/assets/audios/scene_{i+1}.mp3"
        # Gọi hàm và cho phép nó chạy tiếp dù có lỗi
        await generate_voice(scene.get('text_en', '.'), output_path, scene)
    print("--- Đã xong bước lồng tiếng! ---")

def get_layout_config(target_size, vi_lines, en_lines, LINE_SPACING, GROUP_SPACING, size):
    width, height = target_size
    
    # Tính tổng chiều cao của khối text
    total_text_height = (len(vi_lines) * LINE_SPACING) + (len(en_lines) * LINE_SPACING) + GROUP_SPACING - LINE_SPACING
    
    if size == "9:16":
        # Căn giữa màn hình (giữ nguyên logic cũ)
        overlay_height = int(height * 0.25)
        y_center = height / 2
        overlay_coords = [0, y_center - (overlay_height / 2), width, y_center + (overlay_height / 2)]
        text_y_start = y_center - (total_text_height / 2)
    else:
        # 16:9 - Căn đáy
        overlay_height = 200 
        y_overlay_start = height - overlay_height - 50
        y_overlay_end = height - 0
        overlay_coords = [0, y_overlay_start, width, y_overlay_end]
        
        # Tọa độ giữa của overlay
        overlay_center = y_overlay_start + (overlay_height / 2)
        
        # Căn giữa khối text vào overlay_center
        text_y_start = overlay_center - (total_text_height / 2)
        
    return {
        "overlay_coords": overlay_coords,
        "text_y_start": text_y_start
    }
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def auto_generate_all_scenes(script_file=f"{base_dir}/script.json",
                             assets_dir=f"{base_dir}/assets/characters",
                             output_dir=f"{base_dir}/output_scenes",
                             size = "9:16"):
    with open(script_file, "r", encoding="utf-8") as f:
        script_data = json.load(f)
    
    if not os.path.exists(output_dir): os.makedirs(output_dir)
    font_en = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 50)
    font_vi = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 30)
    
    width = 45 if size == "16:9" else 30
    wrapper = textwrap.TextWrapper(width)
    
    # Kích thước khung hình dọc cho Short (1080x1920)
    target_size = (1080, 1920) if size == "9:16" else (1280, 720)

    for i, scene in enumerate(script_data):
        char = scene['char'].lower()
        
        img_type = scene['img_type']

        if char == "narrator":
            img_path = os.path.join(assets_dir, "narrator", "background.jpg")
        else:
            img_path = os.path.join(assets_dir, char, f"{img_type}.jpg")
            
        if not os.path.exists(img_path):
            print(f"LỖI: Không tìm thấy ảnh tại: {img_path}")
            continue

        # Xử lý ảnh...
        # img = Image.open(img_path).convert("RGBA").resize((1080, 1920))
        # Sửa đoạn này:

        # Thành đoạn này (dùng biến target_size đã được tính toán):
        img = Image.open(img_path).convert("RGBA").resize(target_size)
        
        #  Vẽ text căn giữa 
        vi_lines = wrapper.wrap(text=scene['text_vi'])
        en_lines = wrapper.wrap(text=scene['text_en'])
        
        # # Cấu hình khoảng cách
        LINE_SPACING = 60      # Khoảng cách giữa các dòng trong cùng 1 ngôn ngữ
        GROUP_SPACING = 20     # Khoảng cách thêm giữa nhóm tiếng Việt và tiếng Anh
        
        cfg = get_layout_config(target_size, vi_lines, en_lines, LINE_SPACING, GROUP_SPACING, size)
        
        # 1. Tạo Overlay cùng kích thước với img
        overlay = Image.new('RGBA', target_size, (0, 0, 0, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        overlay_draw.rectangle(cfg["overlay_coords"], fill=(0, 0, 0, 30))
        
        # Composite khớp hoàn hảo vì cùng kích thước
        img = Image.alpha_composite(img, overlay)
        draw = ImageDraw.Draw(img)

        # 2. Vẽ Text
        current_y = cfg["text_y_start"]
        
        current_y = cfg["text_y_start"]
        
        # 3. Lựa chọn thứ tự hiển thị dựa trên size
        # 16:9 -> Tiếng Anh (Yellow) trên, Tiếng Việt (White) dưới
        # 9:16 -> Có thể để Tiếng Việt trên, Tiếng Anh dưới (hoặc tùy ý bạn)
        # if size == "16:9":
        first_lang, second_lang = en_lines, vi_lines
        first_font, second_font = font_en, font_vi
        first_color, second_color = "yellow", "white"

        # Vẽ nhóm thứ nhất
        for line in first_lang:
            w = draw.textlength(line, font=first_font)
            draw.text(((target_size[0] - w) / 2, current_y), line, font=first_font, fill=first_color, stroke_width=2, stroke_fill="black")
            current_y += LINE_SPACING
        
        # Khoảng cách giữa 2 nhóm ngôn ngữ
        current_y += GROUP_SPACING 
        
        # Vẽ nhóm thứ hai
        for line in second_lang:
            w = draw.textlength(line, font=second_font)
            draw.text(((target_size[0] - w) / 2, current_y), line, font=second_font, fill=second_color, stroke_width=2, stroke_fill="black")
            current_y += LINE_SPACING
            
        img.convert("RGB").save(f"{output_dir}/scene_{i+1}.jpg")
        print(f"Đã tạo ảnh Short: scene_{i+1}.jpg")