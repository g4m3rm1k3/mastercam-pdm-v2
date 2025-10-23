from pydantic import BaseModel
import json
from datetime import datetime
from pathlib import Path
import os


# List files in a directory (returns a list of strings)
files = os.listdir("./data/files")
# Returns: ['file1.txt, 'file2.txt', 'folder1']
# Problem: You get names only, not full paths

# Get full path
for filename in os.listdir("./data/files"):
    full_path = os.path.join("./data/files", filename)
    print(full_path)

print()

# Check if it's a file vs directory
for filename in os.listdir("./data/files"):
    full_path = os.path.join("./data/files", filename)
    if os.path.isfile(full_path):
        print(f"{filename} is a file")
    elif os.path.isdir(full_path):
        print(f"{filename} is a directory")

# BAD - hardcoded separator (breaks on Windows)
path = "/users/g4m3r/OneDrive/Documents/mastercam-pdm/data/files"  # Works on Unix/Mac
# Workds on Windows only
path = "C:\\Users\\g4m3r\\OneDrive\\Documents\\mastercam-pdm\\data\files"

# Better - os.path.join (cross-platform)
path = os.path.join("C:\\", "Users", "g4m3r", "OneDrive",
                    "Documents", "mastercam-pdm", "data", "files")
# Unix/Mac: users/John/files/part.cam
# Windows: users\john\files\part.cam

for filename in os.listdir(path):
    full_path = os.path.join(path, filename)
    print(full_path)


# --- MODERN APPRAOCH---
# pathlib was inroduced in python 3.4 to provide an object-oriented interfacea to filesystem
# paths, It's superior to 'os.path' because:
# 1. Cross-patform by default
# 2. Object-oriented
# 3. Chainable operations
# 4. Type-safe


# Create a Path object
data_dir = Path("./data/files")

# List all items (files and directories)
for item in data_dir.iterdir():
    print(item)  # Prints Path objects
    print(item.name)  # Just the filename
    print(f"{item.name} is a file, {item.is_file()}")  # True if it's a file
    # True if its a directory
    print(f"{item.name} is a directory, {item.is_dir()}")

# Filter for only files
for file in data_dir.iterdir():
    if file.is_file():
        print(file.name)

# Get just files with a specific extension
cam_files = [f for f in data_dir.iterdir() if f.suffix == ".cam"]
print(f"Cam files", cam_files)

# Path operations
file_path = data_dir / "part.cam"  # Joins path with /
print(file_path.name)
print(file_path.stem)
print(file_path.suffix)
print(file_path.parent)
print(file_path.exists())

# ---TWO WAYS TO LIST FILES---
# Method 1: os.listdir() - Simple list of names
# USE WHEN: You only need filenames and nothing else
files = os.listdir("data/files")
print(files)
# Returns ["part001.cam", "part002.cam"]
# Limitation: just names, no way to distinguish files from fodlers without extra work

# Method 2: os.walk() - Recursive traversal
# USE WHEN: You need to traverse nested directories
for dirpath, dirnames, filenames in os.walk("data"):
    print(f"In directory: {dirpath}")
    print(f"Subdirectories: {dirnames}")
    print(f"Files: {filenames}")
# Returns: Tuples of (current_path, list_of_dirs, list_of_files)
# Great for: Walking entire directory trees

# Method 3: pathlib.Path.iterdir() - Modern object-oreinted
# USE WHEN: You need file metadata, want clean code, or need cross-platform compatibility
print("---Method 3---")
data_dir = Path("data")
for item in data_dir.iterdir():
    print(f"{item.name} - Size: {item.stat().st_size} bytes")
    if item.is_dir():
        for items in item.iterdir():
            print(f"{items.name} - Size: {items.stat().st_size} bytes")


# Returns: Path obejcts with build in methods
# Best for: Modern Pytohn code, especially when you need file info

# --- REAL WORLD COMPARISONS ---
# OLD WAY (os module):
directory = "data/files"
for filename in os.listdir(directory):
    full_path = os.path.join(directory, filename)
    if os.path.isfile(full_path) and filename.lower().endswith(".txt"):
        size = os.path.getsize(full_path)
        print(f"{filename}: {size} bytes")

# MODERN WAY
directory = Path("data/files")
for file_path in directory.iterdir():
    if file_path.is_file() and file_path.suffix.lower() == ".txt":
        size = file_path.stat().st_size
        print(f"{file_path.name}: {size} bytes")
# Notice: Cleaner, more readable, and Path objects are easier to work with

###################################
# 2 FILE EXTNSIONS AND FILTERING
###################################
# --- The Naive Approach(DON'T DO THIS):
# BAD - checking if extension appears anywhere in the filename


def is_cam_file(filename):
    return ".cam" in filename


# Problems
is_cam_file("part.cam")   # True -correct
is_cam_file("camera.txt")  # True - False positive!
is_cam_file("scam_alert.doc")   # True - False positive!
is_cam_file("Part.CAM")     # False - case sensitivity issue!
is_cam_file("part.cam.backup")  # True - but should it be?

# The Better Approach:
# BETTER - using endswith()


def is_cam_file(filename):
    return filename.endswith(".cam")


# Better results
is_cam_file("part.cam")         # True
is_cam_file("camera.txt")       # False - correct!
is_cam_file("scam_alert.doc")       # False - correct!
is_cam_file("part.CAM")        # False - stil case-sensative

# ---HANDLING CASE SESITIVITY ---
# BEST - case-insensitive checking


def is_cam_file(filename):
    return filename.lower().endswith(".cam")


# Now it works everywhere:
is_cam_file("part.cam")     # True
is_cam_file("part.CAM")     # True
is_cam_file("part.CaM")     # True
is_cam_file("camera.txt")   # True

# Checking for multiple extensions

# Methd 1: Multipe checks (verbose)


def is_allowed(filename):
    filename_lower = filename.lower()
    return (filename_lower.endswith(".cam") or
            filename_lower.endswith(".nc") or
            filename_lower.endswith(".proj"))

# Method 2: Using a list with any()


def is_allowed(filename):
    allowed = [".cam", ".nc", ".proj"]
    filename_lower = filename.lower()
    return any(filename_lower.endswith(ext) for ext in allowed)

# Method 3: Using tuple with endswith() (BEST)


def is_allowed(filename):
    allowed = (".cam", ".nc", ".proj")
    return filename.lower().endswith(allowed)
    # Note: endswith() accepts a tuple and checks all at once


# ---Using pathlib for Extension Checking:
# pathlib provides .suffix property
file_path = Path("data/files/part00.cam")
print(file_path.suffix)  # ".cam"

# Check extension with pathlib


def is_allowed(file_path):
    allowed = {".cam", ".nc", ".proj"}  # Using a set for O(1) lookup
    return file_path.suffix.lower() in allowed


# Usage:
path = Path("part001.CAM")
print(is_allowed(path))     # True


# Edge Cases to Consider:
# Files with multiple extensions
"archive.tar.gz"    # suffix is ".gz", not ".tar.gz"
"backup.cam.old"    # suffix is ".old" not ".cam"

# Files with not extension
"README"    # suffix is ""
"MakeFile"   # suffix is ""

# Hidden file (Unix/Mac)
".gitignore"    # suffix is ""
".cam"  # suffix is "" (it's a hidden file, not a .cam file!)

# Handling these:


def is_allowed(filename):
    allowed = (".cam", ".nc", ".proj")
    # Extract extension
    name_lower = filename.lower()
    # Check it's not a hidden file (starts with .)
    if name_lower.startswith(".") and name_lower.count(".") == 1:
        return False
    return name_lower.endswith(allowed)

# 3. File MetaData (Size, Modified Data)
# What is Metadata?
# - Size (in byes)
# - Created date/time
# - Modified date/time
# - Permissions (read/write/execute)
# - Owner (user who owns the file)


# Getting file Metadata with os.stat():

# Get file statistics
file_path = "data/files/part001.cam"
stats = os.stat(file_path)

# Available information:
print(f"Size: {stats.st_size} bytes")
print(f"Modified: {stats.st_mtime}")    # Timestamp (seconds since epoch)
print(f"Created: {stats.st_ctime}")     # On Unix, this is metadata change time
print(f"Accessed: {stats.st_atime}")    # Last access time

# Understanding timestamps:
# st_mtime: Last modification time (when content changed)
# st_ctime: Unix = metadata change, Windows = creation time
# st_atime: Last access time (when file was read)

# ---Timestamps Explained---
# Unix timestamps are the number of seconds since January 1, 1970, 00:00:00 UTC (the "Unix
# epoch"). This is a universal way to represent time that works across timezones.

# Example timestamp
timestamp = 1729432800.0  # This is a float representing seconds

# Convert to readable format
dt = datetime.fromtimestamp(timestamp)
print(dt)   # 2024-10-20 10:00:00

# Format as ISO 8601 (standard for APIs)
iso_string = dt.isoformat()
print(iso_string)   # "2024-10-20T10:00:00"

# Format as human-readable
human_string = dt.strftime("%Y-%m-%d %H:%M:%S")
print(human_string)     # "2024-10-20 10:00:00"

# Understanding mtime vs ctime:

# Create a file and write to it
with open("test.txt", "w") as f:
    f.write("Hello")  # File created and modified

stats = os.stat("test.txt")
print("Modified", datetime.fromtimestamp(stats.st_mtime))
print("Created/Changed:", datetime.fromtimestamp(stats.st_ctime))
# Both are the same (just created)

# Wait a momoment, then modify the file
with open("test.txt", "a") as f:
    f.write(" World")  # Context modified

stats = os.stat("test.txt")
print("Modified:", datetime.fromtimestamp(stats.st_mtime))  # Updated!
# Not updated on some systems
print("Created/Changed:", datetime.fromtimestamp((stats.st_ctime)))

# ---Using pathlib for Metadata:

file_path = Path("data/files/part001.cam")

# Get stats
stats = file_path.stat()
print(stats)

# Access metadata
size = stats.st_size
print(size)
modified_timestamp = stats.st_mtime
print(modified_timestamp)

# Convert timestamp
modified_dt = datetime.fromtimestamp(modified_timestamp)
print(modified_dt)
modified_iso = modified_dt.isoformat()
print(modified_iso)

# All-in-one: Get file info for API response
file_info = {
    "name": file_path.name,
    "size": file_path.stat().st_size,
    "modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
}

print("file_info:", file_info)

# ---Formatting File Sizes for Humans ---


def format_file_size(bytes):
    """Convert bytes to human-readable format"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes < 1024.0:
            return f"{bytes:.2f} {unit}"
        bytes /= 1024.0


# Examples:
print(format_file_size(512))    # "512.00 B"
print(format_file_size(2048))   # "2.00 KB"
print(format_file_size(5242880))    # "5.00 MB"
print(format_file_size(1073741824))     # "1.00 GB"

#########################
# 4. JOSN Serialization
#########################

"""The HTTP/JSON Constraint:
When your FastAPI application sends to a data client (browser, mobile app), it can't send Python
objects directly over the network. Data must be convered to a text format that both sides understand.
That format is JSON (JavaScript Object Notation).
"""

# What is serialization?
# Serialization is converting a programming lanauage's data structures into a format that can be
# stored or transmitted and then reconstructed later.

# --- Manual JSON Serialization:

# Python dict to JSON string
data = {"name": "part001.cam", "size": 1024}
json_string = json.dumps(data)
print(json_string)  # '{"name": "part001.cam", "size": 1024}'
print(type(json_string))  # <class 'str'>

# JSON string to Python dict
parsed = json.loads(json_string)
print(parsed)  # {'name': 'part001.cam', 'size': 1024}
print(type(parsed))  # <class 'dict'>

# Handling datetimes manually
data = {
    "name": "part001.cam",
    "modified": datetime.now()  # Can't serialize directly
}

# Option 1: Convert before serialization
data["modified"] = data["modified"].isoformat()
json_string = json.dumps(data)

print(json_string)

# Option 2: Custom serializer


def json_serializer(obj):
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Type {type(obj)} not serializable")


json_string = json.dumps(data, default=json_serializer)


###################################
# Pydantic's Role in Serializaiton
###################################


class FileInfo(BaseModel):
    name: str
    size: int
    modified: datetime  # Pydantic handles datetime serialization!
    path: Path  # Pydantic handles Path serialization


# Create instance
info = FileInfo(
    name="part001.cam",
    size=1024,
    modified=datetime.now(),
    path=Path("data/files/part001.cam")
)

# Serialize to dict (datetime -> ISO string, Path -> string)
print(info.dict())
# {'name': 'part001.cam', 'size': 1024, 'modified': datetime(...), 'path': PosizPath(...)}

# Serialize to JSON string
print(info.json())
# {"name": "part001.cam", "size":1024, "modified":"2024-10-20T10:00:00", "path":"data/file/part001.cam"}

# FastAPI uses this automatically!
"""
@app.get("/file", response_model=FileInfo)
def get_file():
    return FileInfo(...) #FastAPI handles all serialization
"""
