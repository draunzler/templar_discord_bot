import os
from io import BytesIO
from PIL import Image
from google import genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

def generate_image(prompt: str):
    """
    Generate an image using Google Gemini
    
    Args:
        prompt: The text prompt for image generation
        
    Returns:
        None (saves image to generated_images directory)
    """

    response = client.models.generate_content(
        model="gemini-2.5-flash-image",
        contents=[prompt]
    )

    output_dir = "generated_images"
    os.makedirs(output_dir, exist_ok=True)

    image_count = 0
    for candidate in response.candidates:
        for part in candidate.content.parts:
            if hasattr(part, "text") and part.text:
                print(part.text)
            elif hasattr(part, "inline_data") and part.inline_data:
                image_count += 1
                image_data = part.inline_data.data
                image = Image.open(BytesIO(image_data))
                save_path = os.path.join(output_dir, f"generated_image_{image_count}.png")
                image.save(save_path)
                print(f"✅ Saved: {save_path}")

    if image_count == 0:
        print("No image found in the response.")
        raise Exception("No image was generated from the prompt")

if __name__ == "__main__":
    # Example usage
    test_prompt = "A man in a black hoodie sitting at a dimly lit ramen bar, carefully lifting golden chains out of a steaming noodle bowl using chopsticks, cinematic lighting, lens flare, smoke rising dramatically, 8k ultra-detailed, hyperrealistic, moody atmosphere, masterpiece photography, absurd seriousness"
    generate_image(test_prompt)