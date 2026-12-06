import argparse
import os
import time
import concurrent.futures
from pathlib import Path
from PIL import Image, ImageOps

def compress_image(img_path, quality, method, overwrite):
    """
    Compresses a single image to WebP format.
    """
    try:
        # Define the output path in the same directory but with .webp extension
        out_path = img_path.with_suffix('.webp')
        
        # Skip if the target WebP file already exists and overwrite is False
        if out_path.exists() and not overwrite:
            return (img_path, False, "WebP already exists")

        with Image.open(img_path) as img:
            # Read EXIF orientation and rotate if needed to preserve it
            img = ImageOps.exif_transpose(img)
            
            # Ensure image is in RGB mode for JPEG, or keeps RGBA for PNG
            if img.mode in ('RGBA', 'P'):
                img = img.convert('RGBA')
            else:
                img = img.convert('RGB')
            
            # Save as WebP with optimal settings
            img.save(out_path, format='webp', optimize=True, quality=quality, method=method)
            
        # Size verification: If WebP is larger than original, discard it
        if out_path.exists() and out_path.stat().st_size > img_path.stat().st_size:
            out_path.unlink()
            return (img_path, False, "Original is smaller than WebP")

        return (img_path, True, "Success")
    except Exception as e:
        return (img_path, False, str(e))

def process_directory(directory, quality=80, method=6, parallel=True, overwrite=False):
    """
    Processes all JPEG and PNG images in a given directory (and its subdirectories).
    """
    directory_path = Path(directory)
    if not directory_path.is_dir():
        print(f"Error: '{directory}' is not a valid directory.\n")
        return

    # Find all jpeg, jpg, and png files (case-insensitive)
    extensions = {'.jpg', '.jpeg', '.png'}
    images_to_process = [p for p in directory_path.rglob('*') if p.suffix.lower() in extensions]

    if not images_to_process:
        print(f"No compatible images found in '{directory}'.\n")
        return

    print(f"Found {len(images_to_process)} images in '{directory}'. Starting conversion...")
    
    start_time = time.time()
    success_count = 0
    skip_count = 0
    fail_count = 0

    # Using ProcessPoolExecutor for CPU-bound tasks
    if parallel:
        with concurrent.futures.ProcessPoolExecutor() as executor:
            futures = {executor.submit(compress_image, img_path, quality, method, overwrite): img_path for img_path in images_to_process}
            
            for future in concurrent.futures.as_completed(futures):
                img_path, success, msg = future.result()
                if success:
                    success_count += 1
                    print(f"[OK] Converted: {img_path.name}")
                elif msg == "WebP already exists":
                    skip_count += 1
                elif msg == "Original is smaller than WebP":
                    skip_count += 1
                    # print(f"[-] Skipped (larger): {img_path.name}")
                else:
                    fail_count += 1
                    print(f"[ERROR] Failed: {img_path.name} - {msg}")
    else:
        for img_path in images_to_process:
            img_path, success, msg = compress_image(img_path, quality, method, overwrite)
            if success:
                success_count += 1
                print(f"[OK] Converted: {img_path.name}")
            else:
                if msg in ("WebP already exists", "Original is smaller than WebP"):
                    skip_count += 1
                else:
                    fail_count += 1
                    print(f"[ERROR] Failed: {img_path.name} - {msg}")

    # Print summary
    duration = time.time() - start_time
    print(f"\n--- Summary for '{directory}' ---")
    print(f"Time taken            : {duration:.2f} seconds")
    print(f"Successfully converted: {success_count}")
    print(f"Skipped/Optimized     : {skip_count}")
    print(f"Failed to convert     : {fail_count}")
    print("----------------------------------\n")

def main():
    parser = argparse.ArgumentParser(description="An extremely quick and capable tool to compress images into WebP format.")
    
    parser.add_argument("directories", nargs="+", help="Target directories.")
    parser.add_argument("-q", "--quality", type=int, default=80, help="WebP quality (0-100). Default is 80.")
    parser.add_argument("-m", "--method", type=int, default=6, help="Compression effort (0-6). Default is 6.")
    parser.add_argument("-f", "--force", action="store_true", help="Overwrite existing WebP files.")
    parser.add_argument("--no-parallel", action="store_true", help="Run sequentially.")

    args = parser.parse_args()

    for directory in args.directories:
        process_directory(directory, quality=args.quality, method=args.method, parallel=not args.no_parallel, overwrite=args.force)

if __name__ == "__main__":
    main()
