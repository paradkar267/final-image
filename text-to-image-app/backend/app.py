import io
import torch

# --- PyTorch 2.6.0 + Transformers compat fix for Python 3.13 ---
if not hasattr(torch, "float8_e8m0fnu"):
    torch.float8_e8m0fnu = None
# ---------------------------------------------------------------

import os
from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from diffusers import AutoPipelineForText2Image

app = FastAPI(title="Text to Image Generator")

# Enable CORS for frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variable to hold the pipeline
pipe = None
device = "cuda" if torch.cuda.is_available() else "cpu"

@app.on_event("startup")
def load_model():
    global pipe
    print(f"Loading model on {device}...")
    model_id = "SG161222/RealVisXL_V4.0"
    
    try:
        if device == "cuda":
            pipe = AutoPipelineForText2Image.from_pretrained(model_id, torch_dtype=torch.float16, variant="fp16")
            # This is critical for 6GB VRAM GPUs like RTX 3050
            pipe.enable_model_cpu_offload()
        else:
            # Using float32 for CPU
            pipe = AutoPipelineForText2Image.from_pretrained(model_id)
            pipe = pipe.to(device)
        
        # Optional: enable safety checker if needed, but we can leave it as default.
        print("Model loaded successfully!")
    except Exception as e:
        print(f"Error loading model: {e}")

@app.post("/generate")
async def generate_image(prompt: str = Form(...)):
    if not pipe:
        raise HTTPException(status_code=503, detail="Model is still loading or failed to load.")
    
    # Enhance the prompt for extreme realism
    enhanced_prompt = f"breathtaking photography, ultra-realistic, {prompt}, completely unique individuals, distinct facial features, different faces, diverse appearances, 8k resolution, highly detailed, photorealistic, professional photoshoot, cinematic lighting, DSLR, sharp focus, masterpiece"
    negative_prompt = "cloned faces, identical faces, twin faces, same face syndrome, multiple identical people, illustration, 3d render, painting, cartoon, anime, artificial, fake, worst quality, low quality, bad anatomy, bad lighting, distorted, blurry, watermarked, signature"
    
    print(f"Generating image for prompt: '{enhanced_prompt}'")
    
    try:
        # High steps for ultra-realism (AWS Deployment)
        num_inference_steps = 35 if device == "cuda" else 20 
        guidance_scale = 7.0  # Higher CFG scale for strictly following the photorealistic prompt
        
        image = pipe(
            prompt=enhanced_prompt, 
            negative_prompt=negative_prompt,
            num_inference_steps=num_inference_steps,
            guidance_scale=guidance_scale
        ).images[0]
        
        # Save image to a bytes buffer
        buf = io.BytesIO()
        image.save(buf, format="PNG")
        buf.seek(0)
        
        return StreamingResponse(buf, media_type="image/png")
    except Exception as e:
        print(f"Error during generation: {e}")
        raise HTTPException(status_code=500, detail=str(e))
# Serve the React frontend from the 'public' directory
static_dir = os.path.join(os.path.dirname(__file__), "public")
if os.path.isdir(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")
else:
    print(f"Warning: Static directory '{static_dir}' not found. Frontend will not be served.")

if __name__ == "__main__":
    import uvicorn
    # In Docker (HF Spaces/RunPod), we use port 7860
    port = int(os.environ.get("PORT", 8001))
    uvicorn.run(app, host="0.0.0.0", port=port)
