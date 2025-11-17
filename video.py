import time
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

def generate_video(prompt: str, filename: str = None):
    """
    Generate a video using Google Gemini Veo
    
    Args:
        prompt: The text prompt for video generation
        filename: Optional custom filename (without extension)
        
    Returns:
        str: Path to the generated video file
    """
    if filename is None:
        # Create a safe filename from the prompt
        safe_prompt = "".join(c for c in prompt if c.isalnum() or c in (' ', '-', '_')).rstrip()
        filename = safe_prompt.replace(' ', '_')[:50]  # Limit length
    
    operation = client.models.generate_videos(
        model="veo-3.1-fast-generate-preview",
        prompt=prompt,
        config=types.GenerateVideosConfig(
          negative_prompt="cartoon, anime, 3d, 2d, 2d anime, 3d anime, 3d cartoon, 2d cartoon",
          aspect_ratio="9:16",
          resolution="1080p",
        ),
    )

    print(f"🎬 Generating video: {prompt}")
    print("⏳ This may take several minutes...")
    
    while not operation.done:
        time.sleep(20)
        operation = client.operations.get(operation)
        print(f"⏳ Status: {operation.metadata}")

    generated_video = operation.response.generated_videos[0]
    client.files.download(file=generated_video.video)
    
    video_filename = f"{filename}.mp4"
    generated_video.video.save(video_filename)
    print(f"✅ Video saved: {video_filename}")
    
    return video_filename

if __name__ == "__main__":
    # Example usage
    test_prompt = "first person view of a hogrider in a chaotic clash royale game"
    generate_video(test_prompt, "clash_royale")