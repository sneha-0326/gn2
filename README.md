Gesture Utils CLI

A small command-line utility to organize and rename image files with a custom prefix and sequential numbering.  
Includes a dry-run mode to preview changes without modifying files.


 Folder Structure
gesturnetskill-2/
├── gesture_utils.py # main script
├── sample/ # folder with test images
└── README.md

 Features
- Rename/move images with a custom prefix and zero-padded index  
- Filter by file extensions (`jpg`, `png`, etc.)  
- Optional recursive renaming for subfolders  
- Copy files instead of moving (keep originals)  
- `--dry-run` mode to preview changes  
- Optional overwrite for existing files  
- Verbose mode for detailed logs  

Quick Start

1. Add some images into the `sample/` folder.  
2. Preview changes (dry-run):
python gesture_utils.py -f ./sample -p hand --dry-run
Output example:

csharp
Copy code
[DRY-RUN] img1.jpg -> hand_001.jpg
[DRY-RUN] img2.png -> hand_002.png
Apply changes (rename/move files):

python gesture_utils.py -f ./sample -p hand
Copy files instead of moving:
python gesture_utils.py -f ./sample -p hand --copy --dry-folder ./output
Process subfolders recursively:
python gesture_utils.py -f ./sample --recursive
Filter by extensions:
python gesture_utils.py -f ./sample -p rock -e jpg png --dry-run

Command-Line Options
Option	Description
--folder / -f	Folder containing images (required)
--prefix / -p	Prefix for renamed files (default: img)
--start / -s	Start index number (default: 1)
--pad / -z	Zero padding for numbering (default: 3)
--ext / -e	List of allowed extensions (default: jpg, png, jpeg, etc.)
--recursive / -r	Search subfolders recursively
--copy	Copy files instead of moving
--dry-run	Preview renaming without changing files
--overwrite	Overwrite existing target files
--dry-folder	Specify output folder for copy/dry-run
--verbose / -v	Enable verbose output

Notes
Always use --dry-run first to check renaming results.
When using --copy with --dry-folder, the original folder remains unchanged.
Files are renamed in sorted order for consistency.

📸 Example
Before:
img1.jpg, img2.png, img3.jpg
Dry-run Output:

csharp
[DRY-RUN] img1.jpg -> hand_001.jpg
[DRY-RUN] img2.png -> hand_002.png
[DRY-RUN] img3.jpg -> hand_003.jpg
After Running Script:

hand_001.jpg, hand_002.png, hand_003.jpg
-----