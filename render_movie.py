import json
import os
from moviepy import ImageClip, AudioFileClip, concatenate_videoclips

def render_final_movie(script_file, project_folder="MyAnimationProject"):
    # Đảm bảo đường dẫn tới file kịch bản là chính xác
    full_script_path = os.path.join(project_folder, script_file)
    
    with open(full_script_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    # Kiểm tra xem dữ liệu là list hay dict để lấy đúng danh sách các cảnh
    if isinstance(data, dict):
        scenes = data.get("scenes", data)
    else:
        scenes = data # Trường hợp file là một list các cảnh
    video_clips = []
    
    for i, scene in enumerate(scenes):
        # Đường dẫn đầy đủ tới file âm thanh và hình ảnh
        audio_path = os.path.join(project_folder, "assets", "audio", f"scene_{i+1}.mp3")
        # Sửa dòng 22 trong render_movie.py thành:
        img_path = os.path.join(project_folder, "output_scenes", f"scene_{i+1}.jpg")
        
        print(f"Đang kiểm tra: {audio_path}")
        
        if not os.path.exists(audio_path):
            print(f"LỖI: Không tìm thấy file âm thanh tại: {audio_path}")
            continue
            
        # 2. Tạo clip
        audio = AudioFileClip(audio_path)
        fade_duration = 0.3
        clip = ImageClip(img_path).with_duration(audio.duration)
        clip = clip.with_audio(audio)

        video_clips.append(clip)
        print(f"Đã thêm cảnh {i+1} thành công.")

    # 3. Nối tất cả lại
    final_video = concatenate_videoclips(video_clips, method="compose")
    # final_video.write_videofile(os.path.join(project_folder, "final_movie.mp4"), fps=24)
    # 3. Nối tất cả lại với khoảng đệm âm (padding) là số âm để tạo hiệu ứng chồng mờ
    # final_video = concatenate_videoclips(video_clips, method="compose", padding=-fade_duration)
    
    # Trong render_movie.py
    final_video.write_videofile(
        os.path.join(project_folder, "final_movie.mp4"), 
        fps=24, 
        codec="libx264", 
        audio_codec="aac"
    )
    print("--- PHIM CỦA BẠN ĐÃ XONG! ---")

if __name__ == "__main__":
    # Thay vì để mặc định là "MyAnimationProject", ta chỉ định project_folder=""
    # để nó hiểu là tìm file ngay tại thư mục chứa script.json
    render_final_movie("script.json", project_folder="MyAnimationProject")