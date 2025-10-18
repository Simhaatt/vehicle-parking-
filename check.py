# check.py

import warnings
warnings.filterwarnings("ignore", category=UserWarning)
import checksumdir 
import sys


if len(sys.argv) > 1:
    folder_name = sys.argv[1]
    # Replace "folder_name" with the actual folder path
    hash = checksumdir.dirhash(folder_name)
    print(f"Directory Checksum: {hash}, {folder_name}")
else:
    print("python check.py <folder_path>")
