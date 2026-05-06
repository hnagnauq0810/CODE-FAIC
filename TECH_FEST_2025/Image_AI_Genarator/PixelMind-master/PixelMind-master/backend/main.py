from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
import io
import requests

app = FastAPI()

# Cho phép CORS nếu frontend chạy ở domain khác
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Thay bằng domain frontend nếu cần
    allow_methods=["*"],
    allow_headers=["*"],
)

STABILITY_API_KEY = "sk-1pqyKdoqG4CfATMMztMFXxyJRTJyDeY9qaumqhnUGs64XNx9"  # Đặt key thật vào đây

def image_to_file_like(image_bytes) -> io.BytesIO:
    image = Image.open(io.BytesIO(image_bytes))
    file_like = io.BytesIO()
    image.save(file_like, format="PNG")
    file_like.name = "input.png"
    file_like.seek(0)
    return file_like

@app.post("/generate")
async def generate_image(prompt: str = Form(...), image: UploadFile = File(...)):
    url = "https://api.stability.ai/v2beta/stable-image/generate/sd3"
    
    headers = {
        "authorization": f"Bearer {STABILITY_API_KEY}",
        "accept": "image/*"
    }

    image_bytes = await image.read()
    files = {
        "image": image_to_file_like(image_bytes)
    }

    data = {
        "prompt": prompt,
        "output_format": "jpeg",
        "mode": "image-to-image",
        "strength": "0.35"
    }

    response = requests.post(url, headers=headers, files=files, data=data)

    if response.status_code == 200:
        return StreamingResponse(io.BytesIO(response.content), media_type="image/jpeg")
    else:
        return JSONResponse(content={"error": response.text}, status_code=response.status_code)
