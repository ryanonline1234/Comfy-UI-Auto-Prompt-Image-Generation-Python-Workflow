#!/usr/bin/env python3
"""
Story generator with Ollama + ComfyUI (Qwen Image Model + Wan Video)
Generates images first, then creates videos from those images
OPTIMIZED FOR SPEED - Lower resolution
"""

import json
import time
import random
import requests
import shutil
from pathlib import Path

# Configuration
COMFY_HOST = "http://127.0.0.1:8188"
OLLAMA_HOST = "http://127.0.0.1:11434"
MODEL = "qwen3-coder:30b"
NUM_SCENES = 4
OUTPUT_DIR = "story_outputs"

# SPEED OPTIMIZATIONS
IMAGE_WIDTH = 480      # Reduced from 640
IMAGE_HEIGHT = 480     # Reduced from 640
DEFAULT_VIDEO_LENGTH = 33  # Default: 33 frames (~2 seconds at 16fps)
IMAGE_STEPS = 6        # Reduced from 8
VIDEO_STEPS = 3        # Reduced from 4 (using 3 steps total, 2+1)

# Image generation workflow (Qwen)
IMAGE_WORKFLOW = {
    "37": {
        "class_type": "UNETLoader",
        "inputs": {
            "unet_name": "qwen_image_fp8_e4m3fn.safetensors",
            "weight_dtype": "default"
        }
    },
    "38": {
        "class_type": "CLIPLoader",
        "inputs": {
            "clip_name": "qwen_2.5_vl_7b_fp8_scaled.safetensors",
            "type": "qwen_image",
            "device": "default"
        }
    },
    "39": {
        "class_type": "VAELoader",
        "inputs": {
            "vae_name": "qwen_image_vae.safetensors"
        }
    },
    "58": {
        "class_type": "EmptySD3LatentImage",
        "inputs": {
            "width": IMAGE_WIDTH,
            "height": IMAGE_HEIGHT,
            "batch_size": 1
        }
    },
    "6": {
        "class_type": "CLIPTextEncode",
        "inputs": {
            "clip": ["38", 0],
            "text": ""
        }
    },
    "7": {
        "class_type": "CLIPTextEncode",
        "inputs": {
            "clip": ["38", 0],
            "text": ""
        }
    },
    "73": {
        "class_type": "LoraLoaderModelOnly",
        "inputs": {
            "model": ["37", 0],
            "lora_name": "Qwen-Image-Lightning-8steps-V1.0.safetensors",
            "strength_model": 1.0
        }
    },
    "66": {
        "class_type": "ModelSamplingAuraFlow",
        "inputs": {
            "model": ["73", 0],
            "shift": 3.1
        }
    },
    "3": {
        "class_type": "KSampler",
        "inputs": {
            "model": ["66", 0],
            "positive": ["6", 0],
            "negative": ["7", 0],
            "latent_image": ["58", 0],
            "seed": 123456,
            "steps": IMAGE_STEPS,
            "cfg": 1.0,
            "sampler_name": "euler",
            "scheduler": "simple",
            "denoise": 1.0
        }
    },
    "8": {
        "class_type": "VAEDecode",
        "inputs": {
            "samples": ["3", 0],
            "vae": ["39", 0]
        }
    },
    "60": {
        "class_type": "SaveImage",
        "inputs": {
            "images": ["8", 0],
            "filename_prefix": "scene"
        }
    }
}

# Video generation workflow (Wan 2.2 with 4-step LoRA)
VIDEO_WORKFLOW = {
    "84": {
        "class_type": "CLIPLoader",
        "inputs": {
            "clip_name": "umt5_xxl_fp8_e4m3fn_scaled.safetensors",
            "type": "wan",
            "device": "default"
        }
    },
    "90": {
        "class_type": "VAELoader",
        "inputs": {
            "vae_name": "wan_2.1_vae.safetensors"
        }
    },
    "95": {
        "class_type": "UNETLoader",
        "inputs": {
            "unet_name": "wan2.2_i2v_high_noise_14B_fp8_scaled.safetensors",
            "weight_dtype": "default"
        }
    },
    "96": {
        "class_type": "UNETLoader",
        "inputs": {
            "unet_name": "wan2.2_i2v_low_noise_14B_fp8_scaled.safetensors",
            "weight_dtype": "default"
        }
    },
    "101": {
        "class_type": "LoraLoaderModelOnly",
        "inputs": {
            "model": ["95", 0],
            "lora_name": "wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise.safetensors",
            "strength_model": 1.0
        }
    },
    "102": {
        "class_type": "LoraLoaderModelOnly",
        "inputs": {
            "model": ["96", 0],
            "lora_name": "wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise.safetensors",
            "strength_model": 1.0
        }
    },
    "104": {
        "class_type": "ModelSamplingSD3",
        "inputs": {
            "model": ["101", 0],
            "shift": 5.0
        }
    },
    "103": {
        "class_type": "ModelSamplingSD3",
        "inputs": {
            "model": ["102", 0],
            "shift": 5.0
        }
    },
    "93": {
        "class_type": "CLIPTextEncode",
        "inputs": {
            "clip": ["84", 0],
            "text": ""
        }
    },
    "89": {
        "class_type": "CLIPTextEncode",
        "inputs": {
            "clip": ["84", 0],
            "text": "色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走"
        }
    },
    "97": {
        "class_type": "LoadImage",
        "inputs": {
            "image": "",
            "upload": "image"
        }
    },
    "98": {
        "class_type": "WanImageToVideo",
        "inputs": {
            "positive": ["93", 0],
            "negative": ["89", 0],
            "vae": ["90", 0],
            "start_image": ["97", 0],
            "width": IMAGE_WIDTH,
            "height": IMAGE_HEIGHT,
            "length": 33,  # Will be set dynamically
            "batch_size": 1
        }
    },
    "86": {
        "class_type": "KSamplerAdvanced",
        "inputs": {
            "model": ["104", 0],
            "positive": ["98", 0],
            "negative": ["98", 1],
            "latent_image": ["98", 2],
            "add_noise": "enable",
            "noise_seed": 123456,
            "steps": VIDEO_STEPS,
            "cfg": 1.0,
            "sampler_name": "euler",
            "scheduler": "simple",
            "start_at_step": 0,
            "end_at_step": 1,
            "return_with_leftover_noise": "enable"
        }
    },
    "85": {
        "class_type": "KSamplerAdvanced",
        "inputs": {
            "model": ["103", 0],
            "positive": ["98", 0],
            "negative": ["98", 1],
            "latent_image": ["86", 0],
            "add_noise": "disable",
            "noise_seed": 0,
            "steps": VIDEO_STEPS,
            "cfg": 1.0,
            "sampler_name": "euler",
            "scheduler": "simple",
            "start_at_step": 1,
            "end_at_step": 3,
            "return_with_leftover_noise": "disable"
        }
    },
    "87": {
        "class_type": "VAEDecode",
        "inputs": {
            "samples": ["85", 0],
            "vae": ["90", 0]
        }
    },
    "94": {
        "class_type": "CreateVideo",
        "inputs": {
            "images": ["87", 0],
            "fps": 16
        }
    },
    "108": {
        "class_type": "SaveVideo",
        "inputs": {
            "video": ["94", 0],
            "filename_prefix": "scene_video",
            "format": "auto",
            "codec": "auto"
        }
    }
}

def generate_story_outline(topic, num_scenes):
    """Generate complete story outline first"""
    url = f"{OLLAMA_HOST}/v1/chat/completions"
    
    prompt_text = (
        f"Create a {num_scenes}-scene story outline for: {topic}\n\n"
        f"For each scene, write ONE sentence describing what happens.\n"
        f"Follow this structure:\n"
        f"Scene 1: Introduction/Normal life\n"
        f"Scene 2: Problem/Challenge appears\n"
        f"Scene 3: Climax/Peak action moment\n"
        f"Scene 4: Resolution/Victory or aftermath\n\n"
        f"Output format:\n"
        f"Scene 1: [one sentence]\n"
        f"Scene 2: [one sentence]\n"
        f"Scene 3: [one sentence]\n"
        f"Scene 4: [one sentence]\n\n"
        f"Keep each sentence under 20 words. Be specific about actions and events."
    )
    
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt_text}],
        "max_tokens": 1000,
        "temperature": 0.7,
        "stream": False
    }
    
    print(f"📖 Generating story outline...\n")
    
    try:
        r = requests.post(url, json=payload, timeout=120)
        r.raise_for_status()
        response = r.json()
        outline = response.get("choices", [{}])[0].get("message", {}).get("content", "")
        
        scenes = {}
        for line in outline.split('\n'):
            line = line.strip()
            if line.startswith('Scene'):
                try:
                    scene_num = int(line.split(':')[0].replace('Scene', '').strip())
                    scene_desc = ':'.join(line.split(':')[1:]).strip()
                    scenes[scene_num] = scene_desc
                except:
                    continue
        
        print(f"Story outline:")
        for num, desc in sorted(scenes.items()):
            print(f"  Scene {num}: {desc}")
        print()
        
        return scenes
        
    except Exception as e:
        print(f"❌ Error generating outline: {e}")
        return {}

def generate_image_prompt(scene_num, total_scenes, topic, story_outline, previous_prompt):
    """Generate image prompt based on previous scene"""
    url = f"{OLLAMA_HOST}/v1/chat/completions"
    
    scene_context = story_outline.get(scene_num, "")
    
    if scene_num == 1:
        prompt_text = (
            f"Create a Stable Diffusion image prompt for scene 1 of a {topic} story.\n\n"
            f"Scene 1 description: {scene_context}\n\n"
            f"Create an image prompt that:\n"
            f"- Shows the main character(s) clearly with distinct visual features\n"
            f"- Includes specific action/pose from the scene description\n"
            f"- Has clear setting/environment details\n"
            f"- Uses comma-separated format\n"
            f"- Includes art style (anime, detailed, vibrant colors, etc.)\n"
            f"- Keep under 70 words\n\n"
            f"Output ONLY the image prompt."
        )
    else:
        prompt_text = (
            f"Create a Stable Diffusion image prompt for scene {scene_num} that continues from scene {scene_num-1}.\n\n"
            f"Previous scene prompt:\n{previous_prompt}\n\n"
            f"Scene {scene_num} description: {scene_context}\n\n"
            f"Create an image prompt that:\n"
            f"- Uses the SAME character(s) from previous scene (keep appearance consistent)\n"
            f"- Shows the new action/event from scene {scene_num} description\n"
            f"- Progresses the story naturally\n"
            f"- Uses comma-separated format\n"
            f"- Keep under 70 words\n\n"
            f"Output ONLY the image prompt."
        )
    
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt_text}],
        "max_tokens": 400,
        "temperature": 0.4,
        "stream": True
    }
    
    print(f"🧠 Generating image prompt...\n   ", end="")
    
    try:
        with requests.post(url, json=payload, stream=True, timeout=120) as r:
            r.raise_for_status()
            full_text = ""
            
            for line in r.iter_lines(decode_unicode=True):
                if not line or line.strip() == "[DONE]":
                    continue
                    
                content = line[6:] if line.startswith("data: ") else line
                
                try:
                    chunk = json.loads(content)
                    delta = chunk.get("choices", [{}])[0].get("delta", {}).get("content", "")
                    if delta:
                        print(delta, end="", flush=True)
                        full_text += delta
                except:
                    continue
            
            print("\n")
            
            full_text = full_text.strip()
            for prefix in ["Here's an image prompt:", "Image prompt:", "Scene description:", 
                          "Here is", "Scene", "Image:"]:
                if full_text.lower().startswith(prefix.lower()):
                    full_text = full_text[len(prefix):].strip()
                    if full_text.startswith(':'):
                        full_text = full_text[1:].strip()
            
            return full_text if full_text else "anime style, beautiful scene, high quality, detailed"
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return "anime style, beautiful scene, high quality, detailed"

def generate_video_prompt(scene_num, image_prompt, story_outline):
    """Generate video motion prompt based on image and story context"""
    url = f"{OLLAMA_HOST}/v1/chat/completions"
    
    scene_context = story_outline.get(scene_num, "")
    
    prompt_text = (
        f"Create a SHORT video motion description for this scene.\n\n"
        f"Scene description: {scene_context}\n"
        f"Image content: {image_prompt}\n\n"
        f"Describe the camera movement and character actions in ONE sentence.\n"
        f"Focus on: camera motion (zoom, pan, track), character movement, dynamic action.\n"
        f"Keep it under 20 words.\n"
        f"Examples:\n"
        f"- 'Camera slowly zooms in as character raises fist, energy glowing bright'\n"
        f"- 'Character leaps forward, camera follows, background blurs with speed'\n"
        f"- 'Camera circles around character as they charge attack, hair flowing'\n\n"
        f"Output ONLY the motion description."
    )
    
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt_text}],
        "max_tokens": 200,
        "temperature": 0.5,
        "stream": False
    }
    
    print(f"🎬 Generating video motion prompt...\n   ", end="")
    
    try:
        r = requests.post(url, json=payload, timeout=60)
        r.raise_for_status()
        response = r.json()
        motion = response.get("choices", [{}])[0].get("message", {}).get("content", "")
        
        motion = motion.strip()
        for prefix in ["Motion:", "Video:", "Here is", "Description:"]:
            if motion.lower().startswith(prefix.lower()):
                motion = motion[len(prefix):].strip()
                if motion.startswith(':'):
                    motion = motion[1:].strip()
        
        print(f"{motion}\n")
        return motion if motion else "camera slowly moves, character in action"
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return "camera slowly moves, character in action"

def submit_to_comfy(workflow):
    """Submit workflow to ComfyUI"""
    try:
        payload = {"prompt": workflow}
        r = requests.post(f"{COMFY_HOST}/prompt", json=payload, timeout=60)
        r.raise_for_status()
        prompt_id = r.json().get("prompt_id", "N/A")
        print(f"✅ Submitted to ComfyUI (ID: {prompt_id})")
        return prompt_id
    except requests.exceptions.HTTPError as e:
        print(f"❌ Failed to submit: {e}")
        # Try to get error details from response
        try:
            error_details = e.response.json()
            print(f"   Error details: {json.dumps(error_details, indent=2)}")
        except:
            print(f"   Response: {e.response.text[:500]}")
        return None
    except Exception as e:
        print(f"❌ Failed to submit: {e}")
        return None

def wait_for_completion(prompt_id, timeout=600):
    """Wait for ComfyUI to complete processing"""
    print(f"⏳ Waiting for completion...", end="", flush=True)
    start = time.time()
    
    while time.time() - start < timeout:
        try:
            r = requests.get(f"{COMFY_HOST}/history/{prompt_id}", timeout=10)
            if r.status_code == 200:
                history = r.json()
                if prompt_id in history:
                    print(" ✅ Done!")
                    return True
        except:
            pass
        
        print(".", end="", flush=True)
        time.sleep(5)
    
    print(" ⏱️ Timeout!")
    return False

def find_comfyui_output():
    """Try to locate ComfyUI's output directory"""
    possible_paths = [
        Path("output"),
        Path("../output"),
        Path("../../output"),
        Path.home() / "ComfyUI" / "output",
        Path("/home") / "ComfyUI" / "output",
        Path.cwd() / "output",
        Path.cwd().parent / "output",
        Path.cwd().parent.parent / "output",
    ]
    
    for p in possible_paths:
        if p.exists() and p.is_dir():
            # Check if it has PNG files (likely ComfyUI output)
            if list(p.glob("*.png")):
                return p.resolve()
    
    return None

def find_comfyui_input():
    """Try to locate ComfyUI's input directory"""
    output_dir = find_comfyui_output()
    if output_dir:
        # Input is typically sibling to output
        input_dir = output_dir.parent / "input"
        if input_dir.exists():
            return input_dir.resolve()
    
    possible_paths = [
        Path("input"),
        Path("../input"),
        Path("../../input"),
        Path.home() / "ComfyUI" / "input",
        Path("/home") / "ComfyUI" / "input",
        Path.cwd() / "input",
        Path.cwd().parent / "input",
        Path.cwd().parent.parent / "input",
    ]
    
    for p in possible_paths:
        if p.exists() and p.is_dir():
            return p.resolve()
    
    return None

def get_latest_image(scene_num):
    """Find the most recently generated image for a scene in ComfyUI's output folder"""
    
    print(f"   Searching for image files...")
    print(f"   Current directory: {Path.cwd()}")
    
    # Find ComfyUI output directory
    output_dir = find_comfyui_output()
    
    if output_dir:
        print(f"   ComfyUI output found: {output_dir}")
        
        # List ALL recent PNG files
        all_pngs = sorted(output_dir.glob("*.png"), key=lambda p: p.stat().st_mtime, reverse=True)[:10]
        if all_pngs:
            print(f"   Recent PNG files:")
            for png in all_pngs:
                age = time.time() - png.stat().st_mtime
                print(f"     - {png.name} ({age:.0f}s ago)")
        
        # Try to find our specific scene image
        patterns = [
            f"scene_{scene_num:02d}_image_*.png",
            f"scene_{scene_num:02d}_*.png",
            f"*scene*{scene_num}*.png",
        ]
        
        for pattern in patterns:
            images = list(output_dir.glob(pattern))
            if images:
                latest = max(images, key=lambda p: p.stat().st_mtime)
                print(f"   ✓ Found: {latest.name}")
                return latest.name, output_dir / latest.name
        
        # If no match, return the most recent PNG (might be our image)
        if all_pngs:
            latest = all_pngs[0]
            age = time.time() - latest.stat().st_mtime
            if age < 30:  # If created in last 30 seconds, probably ours
                print(f"   Using recent file: {latest.name} (created {age:.0f}s ago)")
                return latest.name, output_dir / latest.name
    else:
        print(f"   ❌ Could not find ComfyUI output directory!")
        print(f"   Please check where ComfyUI saves images and update COMFY_HOST or add the path")
    
    return None, None

def copy_image_to_input(image_path, image_filename):
    """Copy image from output to input directory for LoadImage node"""
    input_dir = find_comfyui_input()
    
    if not input_dir:
        print(f"   ❌ Could not find ComfyUI input directory!")
        return None
    
    try:
        dest_path = input_dir / image_filename
        shutil.copy2(image_path, dest_path)
        print(f"   ✓ Copied to input: {dest_path}")
        return image_filename
    except Exception as e:
        print(f"   ❌ Failed to copy image: {e}")
        return None

def get_video_length():
    """Ask user for video length preference"""
    print("📹 Video length options:")
    print("   1. Short (33 frames / ~2 seconds) - FASTEST [Default]")
    print("   2. Medium (49 frames / ~3 seconds)")
    print("   3. Long (81 frames / ~5 seconds)")
    print("   4. Custom (enter frame count)")
    
    choice = input("\nChoose video length (1-4, or press Enter for default): ").strip()
    
    if not choice or choice == "1":
        length = 33
        print(f"   ✓ Using short videos: {length} frames (~2 sec)\n")
    elif choice == "2":
        length = 49
        print(f"   ✓ Using medium videos: {length} frames (~3 sec)\n")
    elif choice == "3":
        length = 81
        print(f"   ✓ Using long videos: {length} frames (~5 sec)\n")
    elif choice == "4":
        try:
            length = int(input("Enter frame count (e.g., 33, 49, 81): ").strip())
            if length < 17 or length > 161:
                print(f"   ⚠️  Warning: unusual length. Typical range is 17-161 frames")
            print(f"   ✓ Using custom length: {length} frames (~{length/16:.1f} sec)\n")
        except:
            length = DEFAULT_VIDEO_LENGTH
            print(f"   ⚠️  Invalid input, using default: {length} frames\n")
    else:
        length = DEFAULT_VIDEO_LENGTH
        print(f"   ⚠️  Invalid choice, using default: {length} frames\n")
    
    return length

def main():
    print("\n" + "="*60)
    print("🎨 Story Image & Video Generator (FAST MODE)")
    print("="*60)
    print(f"⚡ Speed optimizations:")
    print(f"   - Image resolution: {IMAGE_WIDTH}x{IMAGE_HEIGHT} (was 640x640)")
    print(f"   - Image steps: {IMAGE_STEPS} (was 8)")
    print(f"   - Video steps: {VIDEO_STEPS} total (was 4)")
    print("="*60 + "\n")
    
    # Get video length preference
    video_length = get_video_length()
    
    topic = input("📖 Enter story topic (or press Enter for Dragon Ball): ").strip()
    
    if not topic:
        topic = "Dragon Ball"
        print(f"   Using default: {topic}\n")
    
    output_dir = Path(OUTPUT_DIR)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate story outline
    story_outline = generate_story_outline(topic, NUM_SCENES)
    
    if not story_outline:
        print("❌ Failed to generate story outline. Exiting.")
        return
    
    story_log = []
    previous_image_prompt = None
    
    for i in range(1, NUM_SCENES + 1):
        print(f"\n{'='*60}")
        print(f"🎬 Scene {i}/{NUM_SCENES}")
        print(f"{'='*60}\n")
        
        # 1. Generate image prompt
        image_prompt = generate_image_prompt(i, NUM_SCENES, topic, story_outline, previous_image_prompt)
        previous_image_prompt = image_prompt
        
        # 2. Generate image
        print(f"🖼️  Generating image...")
        img_workflow = json.loads(json.dumps(IMAGE_WORKFLOW))
        img_workflow["6"]["inputs"]["text"] = image_prompt
        img_workflow["7"]["inputs"]["text"] = "bad quality, blurry, low resolution, distorted"
        img_workflow["3"]["inputs"]["seed"] = random.randint(1, 999999)
        img_workflow["60"]["inputs"]["filename_prefix"] = f"scene_{i:02d}_image"
        
        img_prompt_id = submit_to_comfy(img_workflow)
        if not img_prompt_id:
            continue
        
        # Wait for image generation
        if not wait_for_completion(img_prompt_id, timeout=180):
            print("⚠️  Image generation timeout, skipping video...")
            continue
        
        time.sleep(3)  # Small delay for file system
        
        # Find the generated image
        image_filename, image_path = get_latest_image(i)
        if not image_filename or not image_path:
            print(f"⚠️  Could not find generated image, skipping video...")
            print(f"   Searched patterns: scene_{i:02d}_image_*.png")
            print(f"   Check ComfyUI/output/ directory for saved files")
            continue
        
        print(f"📸 Found image: {image_filename}")
        
        # Copy image to input directory for LoadImage node
        input_filename = copy_image_to_input(image_path, image_filename)
        if not input_filename:
            print(f"⚠️  Could not copy image to input directory, skipping video...")
            continue
        
        # 3. Generate video motion prompt
        video_prompt = generate_video_prompt(i, image_prompt, story_outline)
        
        # 4. Generate video from image
        print(f"🎥 Generating video...")
        vid_workflow = json.loads(json.dumps(VIDEO_WORKFLOW))
        
        # Set video length
        vid_workflow["98"]["inputs"]["length"] = video_length
        
        # Set the generated image as input (now in input directory)
        vid_workflow["97"]["inputs"]["image"] = input_filename
        vid_workflow["93"]["inputs"]["text"] = video_prompt
        vid_workflow["86"]["inputs"]["noise_seed"] = random.randint(1, 999999)
        vid_workflow["108"]["inputs"]["filename_prefix"] = f"scene_{i:02d}_video"
        
        vid_prompt_id = submit_to_comfy(vid_workflow)
        if vid_prompt_id:
            wait_for_completion(vid_prompt_id, timeout=600)
        
        # Log
        story_log.append({
            "scene": i,
            "story_description": story_outline.get(i, ""),
            "image_prompt": image_prompt,
            "video_prompt": video_prompt,
            "image_seed": img_workflow["3"]["inputs"]["seed"],
            "video_seed": vid_workflow["86"]["inputs"]["noise_seed"],
            "image_file": image_filename,
            "settings": {
                "image_resolution": f"{IMAGE_WIDTH}x{IMAGE_HEIGHT}",
                "video_length": video_length,
                "video_duration_sec": round(video_length / 16, 1),
                "image_steps": IMAGE_STEPS,
                "video_steps": VIDEO_STEPS
            }
        })
        
        if i < NUM_SCENES:
            print(f"\n⏳ Waiting 5 seconds before next scene...\n")
            time.sleep(5)
    
    # Save log
    log_file = output_dir / "story_log.json"
    with open(log_file, "w") as f:
        json.dump(story_log, f, indent=2)
    
    print(f"\n{'='*60}")
    print(f"✨ Complete! Check '{output_dir}' folder for images & videos")
    print(f"📄 Story log saved: {log_file}")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    main()