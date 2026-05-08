import os
import argparse
import json
from PIL import Image

def slice_grid(image_path, cols, rows):
    """Slices a grid (sheet) into rows of individual frames. Uses Smart Slicing (transparent gaps) if possible."""
    img = Image.open(image_path).convert("RGBA")
    w, h = img.size
    pixels = img.load()

    # 1. Try Smart Slicing (Find transparent gaps)
    rows_bounds = []
    in_row = False
    start_y = 0
    for y in range(h):
        has_pixel = any(pixels[x, y][3] > 0 for x in range(w))
        if has_pixel and not in_row:
            in_row = True
            start_y = y
        elif not has_pixel and in_row:
            in_row = False
            rows_bounds.append((start_y, y))
    if in_row:
        rows_bounds.append((start_y, h))

    # Check if smart rows match expected
    if len(rows_bounds) == rows:
        all_rows = []
        smart_success = True
        for ry1, ry2 in rows_bounds:
            cols_bounds = []
            in_col = False
            start_x = 0
            for x in range(w):
                has_pixel = any(pixels[x, y][3] > 0 for y in range(ry1, ry2))
                if has_pixel and not in_col:
                    in_col = True
                    start_x = x
                elif not has_pixel and in_col:
                    in_col = False
                    cols_bounds.append((start_x, x))
            if in_col:
                cols_bounds.append((start_x, w))
            
            if len(cols_bounds) != cols:
                smart_success = False
                break
                
            row_frames = []
            for cx1, cx2 in cols_bounds:
                row_frames.append(img.crop((cx1, ry1, cx2, ry2)))
            all_rows.append(row_frames)
            
        if smart_success:
            print(f"  -> Smart Slicing applied to {os.path.basename(image_path)}")
            return all_rows

    # 2. Fallback to Naive Grid Slicing if Smart Slicing fails or detects floating particles
    print(f"  -> Fallback to Naive Slicing for {os.path.basename(image_path)}")
    frame_width = w // cols
    frame_height = h // rows
    all_rows = []
    for r in range(rows):
        row_frames = []
        for c in range(cols):
            left = c * frame_width
            top = r * frame_height
            right = left + frame_width
            bottom = top + frame_height
            row_frames.append(img.crop((left, top, right, bottom)))
        all_rows.append(row_frames)
    return all_rows

def create_sprite_sheet(inputs, tile_size=128, anchor='bottom-center', output_path='sprite_sheet.png'):
    final_rows = []
    max_cols = 0

    for item in inputs:
        path = item['path']
        cols = item.get('cols', None)
        rows_count = item.get('rows', 1)

        if os.path.isdir(path):
            frame_files = sorted([f for f in os.listdir(path) if f.lower().endswith('.png')])
            if not frame_files:
                continue
            row_images = [Image.open(os.path.join(path, f)).convert("RGBA") for f in frame_files]
            final_rows.append(row_images)
            max_cols = max(max_cols, len(row_images))

        elif os.path.isfile(path):
            if cols is None:
                print(f"Error: {path} is a file but no dimensions (e.g. :8x5) were provided.")
                continue
            grid_rows = slice_grid(path, cols, rows_count)
            for row in grid_rows:
                final_rows.append(row)
                max_cols = max(max_cols, len(row))
        else:
            print(f"Warning: {path} not found.")

    if not final_rows:
        print("Error: No animations to process.")
        return

    total_width = max_cols * tile_size
    total_height = len(final_rows) * tile_size
    master_canvas = Image.new("RGBA", (total_width, total_height), (0, 0, 0, 0))

    for row_idx, row_images in enumerate(final_rows):
        for col_idx, img in enumerate(row_images):
            # Optional: Allow vertical offset from the anchor (useful for heads)
            y_shift = inputs[0].get('y_offset', 0) if inputs else 0
            
            # Store original dimensions before cropping to maintain relative anchor
            orig_w, orig_h = img.size
            
            bbox = img.getbbox()
            if bbox:
                img = img.crop(bbox)
            else:
                continue
            
            sprite_w, sprite_h = img.size
            
            # MATH: To keep the character's "center line" consistent, 
            # we align the center-bottom of the ORIGINAL frame to the center-bottom of the TILE.
            if anchor == 'bottom-center':
                # Position relative to original frame's center
                paste_x = (col_idx * tile_size) + (tile_size // 2) - (orig_w // 2) + bbox[0]
                paste_y = (row_idx * tile_size) + tile_size - orig_h + bbox[1] - y_shift
            elif anchor == 'center':
                paste_x = (col_idx * tile_size) + (tile_size // 2) - (orig_w // 2) + bbox[0]
                paste_y = (row_idx * tile_size) + (tile_size // 2) - (orig_h // 2) + bbox[1] - y_shift
            else:
                paste_x = (col_idx * tile_size) + bbox[0]
                paste_y = (row_idx * tile_size) + bbox[1]

            master_canvas.paste(img, (paste_x, paste_y), img)

    out_dir = os.path.dirname(os.path.abspath(output_path))
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)

    master_canvas.save(output_path)
    print(f"Success! Final sheet: {output_path} ({total_width}x{total_height})")

def parse_input_string(inp):
    y_offset = 0
    if "@" in inp:
        inp, offset_str = inp.rsplit("@", 1)
        y_offset = int(offset_str)

    if ":" in inp:
        path, dim = inp.rsplit(":", 1)
        if "x" in dim:
            c, r = dim.split("x")
            return {'path': path, 'cols': int(c), 'rows': int(r), 'y_offset': y_offset}
        else:
            return {'path': path, 'cols': int(dim), 'rows': 1, 'y_offset': y_offset}
    else:
        return {'path': inp, 'y_offset': y_offset}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="FarmHaven Sprite Sheet Composer")
    parser.add_argument("--input", action="append", help="Input path syntax: folder OR file.png:COLS OR file.png:COLSxROWS")
    parser.add_argument("--config", help="Path to a JSON config file")
    parser.add_argument("--tile-size", type=int, default=128)
    parser.add_argument("--anchor", choices=['bottom-center', 'center', 'top-left'], default='bottom-center')
    parser.add_argument("--output", default="sprite_sheet.png")

    args = parser.parse_args()

    if args.config:
        with open(args.config, 'r') as f:
            data = json.load(f)
            config_dir = os.path.dirname(os.path.abspath(args.config))
            
            inputs = []
            for i in data.get('inputs', []):
                parsed = parse_input_string(i)
                # Resolve relative paths relative to the config file's location
                if not os.path.isabs(parsed['path']):
                    parsed['path'] = os.path.join(config_dir, parsed['path'])
                inputs.append(parsed)
            
            out_path = data.get('output', 'sprite_sheet.png')
            if not os.path.isabs(out_path):
                out_path = os.path.join(config_dir, out_path)

            create_sprite_sheet(
                inputs=inputs,
                tile_size=data.get('tile_size', 128),
                anchor=data.get('anchor', 'bottom-center'),
                output_path=out_path
            )
    elif args.input:
        inputs = [parse_input_string(i) for i in args.input]
        create_sprite_sheet(inputs, args.tile_size, args.anchor, args.output)
    else:
        parser.print_help()
