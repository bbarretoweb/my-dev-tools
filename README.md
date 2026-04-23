# My Dev Tools

A centralized repository for development utilities and automation scripts.

## 🛠️ Tools

### 1. Image Optimizer (`optimize_images.py`)

A high-performance Python script to batch-process project assets. It automatically resizes images to a standard web-friendly resolution and converts them to the **WebP** format for maximum performance.

#### Features
- **Auto-Resize:** Limits image width to 1920px (maintaining aspect ratio).
- **WebP Conversion:** Converts PNG/JPG to WebP with 80% lossy quality.
- **Deep Scan:** Recursively searches for images in all subdirectories.
- **Reporting:** Displays per-file savings and total space saved.

#### Prerequisites
- Python 3.x
- [Pillow](https://python-pillow.org/) library

```bash
pip install Pillow
```

#### Usage
Run the script providing the path to your project's assets directory:

```bash
python optimize_images.py /path/to/your/project/assets/images
```