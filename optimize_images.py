import os
import sys
from PIL import Image

def optimize_images(directory, max_width=1920, quality=80):
    """
    Scans the given directory for PNG and JPEG images, resizes them to a maximum width,
    and converts them to optimized WebP format.
    """
    if not os.path.exists(directory):
        print(f"❌ Error: Directory '{directory}' does not exist.")
        return

    print(f"🚀 Starting Global Asset Optimization in: {directory}")
    print("-" * 50)

    total_saved = 0
    processed_count = 0
    
    # Walk through the directory tree
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.lower().endswith(('.png', '.jpg', '.jpeg')):
                full_path = os.path.join(root, file)
                
                try:
                    img = Image.open(full_path)
                    original_size = os.path.getsize(full_path)

                    # 1. Resize maintaining aspect ratio
                    if img.width > max_width:
                        ratio = max_width / float(img.width)
                        new_height = int(float(img.height) * float(ratio))
                        img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
                        print(f"📏 Resized: {file}")

                    # 2. Convert to WebP (Modern high-compression format)
                    target_file = os.path.splitext(full_path)[0] + ".webp"
                    
                    # SMART CHECK: Skip if WebP already exists to prevent quality loss
                    if os.path.exists(target_file):
                        print(f"⏩ Skipping: {file} (Already optimized)")
                        continue

                    # Ensure correct mode for WebP (RGBA for transparency support)
                    if img.mode in ("RGBA", "P"):
                         img = img.convert("RGBA")
                    else:
                         img = img.convert("RGB")
                    
                    # Save as WebP with lossy compression
                    img.save(target_file, "WEBP", quality=quality, method=6)
                    
                    new_size = os.path.getsize(target_file)
                    saved = original_size - new_size
                    total_saved += saved
                    processed_count += 1

                    print(f"✅ {file} -> {os.path.basename(target_file)}")
                    print(f"   Reduced: {saved/1024:.1f} KB ({(saved/original_size)*100:.1f}%)")

                    # Note: You can uncomment the line below to auto-delete original files
                    # os.remove(full_path) 

                except Exception as e:
                    print(f"❌ Failed to process {file}: {e}")

    print("-" * 50)
    print(f"🎉 Done! Processed {processed_count} images.")
    print(f"💰 Total space saved: {total_saved / (1024*1024):.2f} MB")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python optimize_images.py <assets_directory_path>")
    else:
        # Default optimization: Max width 1920px, Quality 80
        optimize_images(sys.argv[1])
