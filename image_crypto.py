#!/usr/bin/env python3

from __future__ import annotations
import argparse
from pathlib import Path
from PIL import Image
import numpy as np

LOSSY_EXTS = {".jpg", ".jpeg", ".webp", ".jfif"}


def _warn_if_lossy(path: Path) -> None:
    """Warn user if using a lossy format like JPEG."""
    if path.suffix.lower() in LOSSY_EXTS:
        print(f"⚠️ Warning: {path.name} is a lossy format. Use PNG for perfect encryption/decryption.")


def encrypt_image(input_path: Path, output_path: Path, key: int) -> None:
    """Encrypt image by swapping channels and adding key."""
    _warn_if_lossy(output_path)

    img = Image.open(input_path).convert("RGB")
    arr = np.array(img, dtype=np.int16)  # signed to avoid overflow issues

    # Step 1: Swap RGB channels (R,G,B → B,G,R)
    arr = arr[:, :, ::-1]

    # Step 2: Add key mod 256
    arr = (arr + int(key)) % 256

    encrypted_img = Image.fromarray(arr.astype(np.uint8))
    encrypted_img.save(output_path)
    print(f"✅ Encrypted image saved as {output_path}")


def decrypt_image(input_path: Path, output_path: Path, key: int) -> None:
    """Decrypt image by reversing operations."""
    _warn_if_lossy(input_path)

    img = Image.open(input_path).convert("RGB")
    arr = np.array(img, dtype=np.int16)

    # Step 1: Subtract key mod 256
    arr = (arr - int(key)) % 256

    # Step 2: Swap channels back
    arr = arr[:, :, ::-1]

    decrypted_img = Image.fromarray(arr.astype(np.uint8))
    decrypted_img.save(output_path)
    print(f"🔓 Decrypted image saved as {output_path}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Simple Image Encryption Tool")
    parser.add_argument("mode", nargs="?", choices=["encrypt", "decrypt"],
                        help="Operation mode (encrypt | decrypt). If omitted, interactive mode is used.")
    parser.add_argument("input", nargs="?", help="Path to input image")
    parser.add_argument("output", nargs="?", help="Path to output image")
    parser.add_argument("-k", "--key", type=int, default=50, help="Encryption key (integer)")
    return parser.parse_args()


def interactive_mode() -> None:
    """Interactive prompts for VS Code Run button."""
    print("=== Image Encryption Tool ===")
    mode = input("Choose mode (encrypt / decrypt): ").strip().lower()
    input_file = input("Enter input image filename (e.g., input.png): ").strip()
    output_file = input("Enter output image filename (e.g., encrypted.png): ").strip()

    try:
        key = int(input("Enter numeric key (1–255): ").strip())
    except ValueError:
        print("❌ Invalid key: must be an integer.")
        return

    if mode == "encrypt":
        encrypt_image(Path(input_file), Path(output_file), key)
    elif mode == "decrypt":
        decrypt_image(Path(input_file), Path(output_file), key)
    else:
        print("❌ Invalid mode selected.")


def main() -> None:
    args = parse_args()

    if not args.mode:  # no CLI args → interactive mode
        interactive_mode()
        return

    if not args.input or not args.output:
        print("❌ Missing input or output file.")
        return

    input_path = Path(args.input)
    output_path = Path(args.output)

    if args.mode == "encrypt":
        encrypt_image(input_path, output_path, args.key)
    else:
        decrypt_image(input_path, output_path, args.key)


if __name__ == "__main__":
    main()
