import gradio as gr
import requests
import base64
import io
from PIL import Image

STABILITY_API_KEY = "sk-1pqyKdoqG4CfATMMztMFXxyJRTJyDeY9qaumqhnUGs64XNx9"

def image_to_file_like(image: Image.Image) -> io.BytesIO:
    file_like = io.BytesIO()
    image.save(file_like, format="PNG")
    file_like.name = "input.png"
    file_like.seek(0)
    return file_like

def generate_image_with_stability(prompt, input_image):
    url = "https://api.stability.ai/v2beta/stable-image/generate/sd3"

    headers = {
        "authorization": f"Bearer {STABILITY_API_KEY}",
        "accept": "image/*"
    }

    files = {
        "image": image_to_file_like(input_image)
    }

    data = {
        "prompt": prompt,
        "output_format": "jpeg",
        "mode": "image-to-image",
        "strength": "0.35"
    }

    response = requests.post(url, headers=headers, files=files, data=data)

    if response.status_code == 200:
        image_data = io.BytesIO(response.content)
        image = Image.open(image_data)

        with open("generated_output.jpeg", "wb") as f:
            f.write(response.content)

        return image
    else:
        print(f"❌ Error {response.status_code}: {response.text}")
        return f"❌ Error {response.status_code}: {response.text}"

with gr.Blocks() as demo:
    gr.Markdown(" 📸 Image generator from webcam + Prompt")

    with gr.Row():
        input_image = gr.Image(label="🧑 Image", sources=["webcam", "upload"], type="pil")
        prompt = gr.Textbox(label="📝 Prompt", placeholder="")
    
    output_image = gr.Image(label="🎨 Result")
    btn = gr.Button("🚀 Generate")

    btn.click(fn=generate_image_with_stability, inputs=[prompt, input_image], outputs=output_image)

demo.launch()
