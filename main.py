import asyncio
import json
import os
from processors import create_all_voices, auto_generate_all_scenes

Ep = 3
async def main():
    # Lấy đường dẫn của thư mục chứa file main.py hiện tại
    
    base_dir = "MyAnimationProject"
    
    episodes_path = (f"{base_dir}/Episodes/Ep{Ep}")
    os.makedirs(episodes_path, exist_ok=True)
    
    # Thiết lập đường dẫn đầy đủ cho tất cả
    script_path = os.path.join(episodes_path, "script.json")
    audio_dir = os.path.join(episodes_path, "assets", "audios")
    output_dir = os.path.join(episodes_path, "output_scenes")
    assets_dir = os.path.join(episodes_path, "assets", "characters")
    origin_image_Ep_path = f"{episodes_path}/assets/characters/origin_images"
    video_Ep_path = f"{episodes_path}/videos"
    
    dirs = [audio_dir, output_dir, assets_dir, video_Ep_path, origin_image_Ep_path]
    for f in dirs:
        os.makedirs(f, exist_ok=True)
    
    print(f"--- Đang làm việc tại thư mục: {base_dir} ---")
    
    # Đường dẫn file
    
    # Nếu chưa có thì tạo file rỗng
    if not os.path.exists(script_path):
        open(script_path, "w", encoding="utf-8").close()

    print("Đã tạo file rỗng nếu chưa tồn tại.")
    
    # Tao cac folder ten nhan vat:
    
    with open(script_path, "r", encoding="utf-8") as f:
        script = json.load(f)
        for i, scene in enumerate(script):
            os.makedirs(f"{episodes_path}/assets/characters/{scene.get("char")}", exist_ok=True)
            if i>3:
                break

    
    print("--- BƯỚC 1: Đang lồng tiếng cho phim... ---")
    await create_all_voices(script_path, Ep)
    
    print("\n--- BƯỚC 2: Đang vẽ phụ đề lên ảnh... ---")
    auto_generate_all_scenes(
        script_file=script_path,
        assets_dir=assets_dir,
        output_dir=output_dir
    )
    
    print("\n--- HOÀN TẤT! ---")

if __name__ == "__main__":
    asyncio.run(main())