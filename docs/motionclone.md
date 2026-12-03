# MotionClone (motion transfer)

MotionClone copies the motion of a reference video (camera moves or object motion) onto a new
AI-generated video, either from a text prompt (`t2v`) or from a starting image or sketch (`i2v`).
It is research code and does not need training (paper: arXiv 2406.05338).

- `LPengYang/MotionClone` and `Bujiazi/MotionClone` are the same code (same commit `8b3d937`).
  Use `Bujiazi/MotionClone`, which is the one its README links to.
- **It is not a Claude skill.** It needs an NVIDIA GPU (roughly 16 GB+ VRAM) and several GB of
  model weights, so it is not stored in this repo and does not run in the cloud session.
  Run it on a GPU machine.

## Setup (on a GPU machine)

```bash
git clone https://github.com/Bujiazi/MotionClone.git
cd MotionClone
conda env create -f environment.yaml
conda activate motionclone
git clone https://huggingface.co/runwayml/stable-diffusion-v1-5 models/StableDiffusion/
```

Download these by hand:
- RealisticVision V5.1 (`.safetensors`, from civitai) → `models/DreamBooth_LoRA/`
- AnimateDiff `v3_sd15_mm.ckpt` and `v3_sd15_adapter.ckpt` (huggingface `guoyww/animatediff`) → `models/Motion_Module/`
- `v3_sd15_sparsectrl_rgb.ckpt` and `v3_sd15_sparsectrl_scribble.ckpt` (same place) → `models/SparseCtrl/`

## Run

```bash
python t2v_video_sample.py --inference_config configs/t2v_camera.yaml --examples configs/t2v_camera.jsonl
python t2v_video_sample.py --inference_config configs/t2v_object.yaml --examples configs/t2v_object.jsonl
python i2v_video_sample.py --inference_config configs/i2v_rgb.yaml    --examples configs/i2v_rgb.jsonl
python i2v_video_sample.py --inference_config configs/i2v_sketch.yaml --examples configs/i2v_sketch.jsonl
```

To use your own reference clip, add a line to the `.jsonl` file that points to it and gives the
new prompt. The output is short (about 16 frames) and low resolution (512 px, SD 1.5). It works
best for B-roll motion ideas, not final footage.
