# Detailed Setup Guide

This guide provides step-by-step instructions for setting up the ComfyUI AI Story Generator.

## Table of Contents
- [Prerequisites](#prerequisites)
- [Installation Steps](#installation-steps)
- [Model Setup](#model-setup)
- [Configuration](#configuration)
- [First Run](#first-run)
- [Common Issues](#common-issues)

## Prerequisites

### Hardware Requirements
- **GPU**: NVIDIA GPU with at least 16GB VRAM (recommended: RTX 4090, A100)
- **RAM**: 32GB or more recommended
- **Storage**: At least 100GB free space for models and outputs

### Software Requirements
- **OS**: Linux, macOS, or Windows with WSL2
- **Python**: 3.8 or higher
- **CUDA**: 11.8 or higher (for NVIDIA GPUs)
- **Git**: For cloning repositories

## Installation Steps

### 1. Install ComfyUI

```bash
# Clone ComfyUI repository
git clone https://github.com/comfyanonymous/ComfyUI.git
cd ComfyUI

# Install dependencies
pip install -r requirements.txt

# Optional: Install for better performance
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### 2. Install Ollama

**Linux/macOS:**
```bash
curl https://ollama.ai/install.sh | sh
```

**Windows:**
Download from https://ollama.ai/download

### 3. Install This Project

```bash
# Clone this repository
git clone <your-repo-url>
cd comfyui-story-generator

# Install Python dependencies
pip install -r requirements.txt
```

## Model Setup

### ComfyUI Models

Create the following directory structure in your ComfyUI folder:
```
ComfyUI/
├── models/
│   ├── checkpoints/
│   ├── clip/
│   ├── vae/
│   └── loras/
```

### Download Models

#### Image Generation Models

1. **Qwen Image Models** (Place in `models/checkpoints/` and `models/clip/` and `models/vae/`)
   - Download from Hugging Face: [Qwen/Qwen-Image](https://huggingface.co/Qwen/Qwen-Image)
   - Required files:
     - `qwen_image_fp8_e4m3fn.safetensors` → checkpoints/
     - `qwen_2.5_vl_7b_fp8_scaled.safetensors` → clip/
     - `qwen_image_vae.safetensors` → vae/

2. **Qwen Lightning LoRA** (Place in `models/loras/`)
   - `Qwen-Image-Lightning-8steps-V1.0.safetensors`

#### Video Generation Models

1. **Wan 2.2 Models** (Place in `models/checkpoints/`)
   - Download from respective sources
   - Required files:
     - `wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors`
     - `wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors`

2. **Wan VAE** (Place in `models/vae/`)
   - `wan_2.1_vae.safetensors`

3. **Wan LoRAs** (Place in `models/loras/`)
   - `wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors`
   - `wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors`

4. **UMT5 CLIP** (Place in `models/clip/`)
   - `umt5_xxl_fp8_e4m3fn_scaled.safetensors`

### Ollama Model

```bash
# Pull the Qwen3-Coder model
ollama pull qwen3-coder:30b

# Verify installation
ollama list
```

## Configuration

### 1. Start ComfyUI Server

```bash
cd ComfyUI
python main.py --listen 127.0.0.1 --port 8188
```

Keep this terminal open while using the generator.

### 2. Start Ollama Server

```bash
ollama serve
```

Keep this terminal open as well.

### 3. Configure Script

Edit `gpt_comfy_launcher_2.py` if needed:

```python
# Update these if your servers run on different ports
COMFY_HOST = "http://127.0.0.1:8188"
OLLAMA_HOST = "http://127.0.0.1:11434"

# Adjust for your hardware
IMAGE_WIDTH = 480   # Increase for higher quality (e.g., 640, 1024)
IMAGE_HEIGHT = 480  # Increase for higher quality (e.g., 640, 1024)
IMAGE_STEPS = 6     # More steps = better quality, slower generation
VIDEO_STEPS = 3     # More steps = better quality, slower generation
```

## First Run

1. **Test ComfyUI Connection**
   ```bash
   curl http://127.0.0.1:8188/system_stats
   ```
   Should return JSON with system stats.

2. **Test Ollama Connection**
   ```bash
   curl http://127.0.0.1:11434/api/tags
   ```
   Should list installed models.

3. **Run the Generator**
   ```bash
   python gpt_comfy_launcher_2.py
   ```

4. **Follow the prompts:**
   - Choose video length (press Enter for default)
   - Enter a story topic (press Enter for "Dragon Ball")
   - Wait for generation to complete!

## Common Issues

### Issue: "Could not find ComfyUI output directory"

**Solution:**
1. Make sure ComfyUI is running
2. Generate one image manually in ComfyUI to create the output folder
3. Or manually create: `mkdir -p ComfyUI/output`

### Issue: "Model not found" errors in ComfyUI

**Solution:**
1. Verify all model files are in correct directories
2. Check filenames match exactly (case-sensitive)
3. Restart ComfyUI server after adding models

### Issue: CUDA out of memory

**Solution:**
1. Reduce `IMAGE_WIDTH` and `IMAGE_HEIGHT` to 320x320
2. Reduce `IMAGE_STEPS` and `VIDEO_STEPS` to minimum (4 and 2)
3. Close other GPU applications
4. Use shorter video lengths (33 frames)

### Issue: Ollama connection refused

**Solution:**
1. Check if Ollama is running: `ps aux | grep ollama`
2. Restart Ollama: `ollama serve`
3. Verify model is installed: `ollama list`

### Issue: Videos not generating

**Solution:**
1. Check ComfyUI console for errors
2. Verify image was created successfully first
3. Ensure `input/` folder exists in ComfyUI directory
4. Check VRAM usage (videos need more VRAM than images)

## Performance Tuning

### For Faster Generation:
- Use 320x320 or 480x480 resolution
- Reduce steps (IMAGE_STEPS=4, VIDEO_STEPS=2)
- Use shorter videos (33 frames)
- Generate fewer scenes (NUM_SCENES=2)

### For Better Quality:
- Use 640x640 or 1024x1024 resolution
- Increase steps (IMAGE_STEPS=12, VIDEO_STEPS=6)
- Use longer videos (81 frames)
- Increase NUM_SCENES for longer stories

## Next Steps

Once setup is complete:
1. Try different story topics
2. Experiment with video lengths
3. Adjust quality settings for your hardware
4. Check the `story_outputs/` folder for logs

For more information, see the main [README.md](README.md).
