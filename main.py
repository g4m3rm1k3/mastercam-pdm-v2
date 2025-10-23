# main.py

# Import the FastAPI class from the fastapi package
# FastAPI is hte main class we'll use to create our application
from fastapi import FastAPI, Body
from pathlib import Path
from datetime import datetime

# ==============================================================================
# CONFIGURATION
# ==============================================================================

# Define which file extensions our PDM system will manage
# This make it easy to add new types later without changing code
ALLOWED_EXTENSIONS = [".cam", ".nc", ".proj"]

# Why use a constant instead of hardcoding?
# 1. Single source of truth - change once, affects everywhere
# 2. Self-documenting - clear what extensions are allowed
# 3. Easy to modify - just update the list
# 4. Cab be moved to config file later (e.g., .env, config.json)

# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================


def is_allowed_file(filename: str) -> bool:
    """
    Check if filename has allowed extension.

    Args:
        filename: The name of the file to check (e.g., "part001.cam")

    Returns:
        bool: True if the file extension is in ALLOWED_EXTENSIONS, False otherwise

    Example:
        is_allowed_file("part001.cam")  # True
        is_allowed_file("part001.CAM")  # True
        is_allowed_file("readme.txt")   # Fasle
        is_allowed_file("camera.jpg")   # False
        """
    # Convert filename to lowercase for case-insensitive comparison
    # This ensures "part.CAM", "part.cam", and "part.Cam" all work
    filename_lower = filename.lower()

    # endswith() can accept a tuple of strings
    # It returns True if the string ends with ANY of the items in the tuple
    # We convert our list to a tuple because endswith() requires it
    return filename_lower.endswith(tuple(ALLOWED_EXTENSIONS))

    # Why tuple(ALLOWED_EXTENSIONS)?
    # endswith() accepts:
    #   - A single string: "test.cam".endswith(".cam")
    #   - A tuple of strings: "test.cam".endswith((".cam", ".nc"))
    #   - But NOT a list: "test.cam" .endswith([".cam", ".nc"])
    #
    # So we convert the list to a tuple


# Test it directly (we'll remove this list later)
print("Testing is_allowed_file():")
print(f"    part001.cam: {is_allowed_file('part001.cam')}")  # Should be True
print(f"    part001.CAM: {is_allowed_file('part001.CAM')}")  # SHould be True
print(f"    readme.txt: {is_allowed_file('readme.txt')}")  # Should be False
print(f"    camera.jpg: {is_allowed_file('camera.jpg')}")  # Should be False


def list_managed_files(directory: str) -> list:
    """List all files with allowed extensions in a directory and thier metadata

    Args:
        directory (str): Path to the directory to scan (e.g., "data/files")

    Returns:
        - list: List of filenames (strings) that have allowed extensions
        - size: file size in bytes (int)
        - modified: last modification time (ISO 8601 string)

    Example:
        files = list_managed_files("data/files")
        # Returns: [
        #   {
        #       "name": "part001.cam",
        #       "size": 1234,
        #       "modified":"2024-10-20T10:30:45
        #   },
        # ...
        # ]
    """
    # Create a Path object for the directory
    # Path is from pathlib - provides cross-platform file operations
    dir_path = Path(directory)

    # Check if directory exists
    # If it doesn't exists, return empty list instead of crashing
    if not dir_path.exists():
        return []

    # Check if it's actually a directory (not a file)
    if not dir_path.is_dir():
        return []

    # List of dicts to store results
    allowed_files = []

    # Iterate through all items in the directory
    # iterdir() returns an iterator for Path objects
    for item in dir_path.iterdir():
        # Check if it's a file (not a subdirectory)
        if item.is_file():
            # Check if it has an allowed extension
            if is_allowed_file(item.name):
                # Ad just the filename (not full path)
                # item.name gives us "part001.cam" instead of "data/files/part001.cam"
                allowed_files.append(item.name)

    # Return the list (might be an empty list if no matching files)
    return allowed_files

    # Why use Path instad of os.listdir()?
    # 1. Path objects have .is_file() method - cleaner than os.path.isfile()
    # 2. Path.iterdir() gives us Path objects with metadata access
    # 3. Cross-platform - automatically handles / vs \ on different OS
    # 4. More readable - item.name vs os.path.basename(path)


# Explanation:
# This import gives us access to the FastAPI framework
# We're importing the FastAPI class, which we'll instantiate next

# Create an instance of the FastAPI application
# This 'app' object is out entire web application
# It will handle all incoming HTTP requests
app = FastAPI()

# Explanation:
# app = FastAPI()
#
# We're creating and instance of FastAPI and storing it in a vairable called 'app'
# By convention, we always name this variable 'app' (but you could name it anything)
# This instance wil manage all our routes, validation, docs, etc.

# ==============================================================================
# ROUTES
# ==============================================================================

# Define a route handler for the root path "/"
# @app.get("/") is a decorateor taht tells FastAPI:
# "When someone makes a GET request to /, call this function"


@app.get("/")
def read_root():
    """
    Root endpoint - returns a simple greeting message.

    This funciton will be called whenever someone visits https://127.0.0.1:8000/
    """
    # Return a Python dictionary
    # FastAPI automatically converts this to JSON format
    # The response will be: {"message": "Hello World"}
    return {"message": "Hello World"}

# Explanation of the decorator:
# @app.get("/")
#
# @ <- Decorator syntax in Python (modified the function below)
# app <- Our FastAPI application instance
# .get <- HTTP method (GET is for retreieving data)
# ("/") <- The URL path (/ means the root, like http://example.com/)
#
# When a GET request come to "/", FastAPI calls read_root()

# Why return a dict?
# FastAPI automatically serializes Python dicts to JSON
# Python: {"message":"Hello World"}
# JSON: {"message": "Hello World"} <- Sent over HTTP


# Start the Uvicorn server
"""uvicorn main:app --reload"""
# Explanation of each part
# uvicorn <- The  ASGI server program
# main <- The filename (main.py) without the .py extension
# :app <- The variable name inside main.py (we called it 'app')
# --reload <- Auto-restart wehn code changes (development only!)


@app.get("/files")
def get_files():
    """List all managed files in the data directory.

    Returns:
        JSON: JSON array of filenames

    Example reponse:
        {
        "files": ["part001.cam", "part001.nc", "part002.cam"],
        "count" 3
        }
    """
    # Get list of files from the data/files directory
    file_list = list_managed_files("data/files")

    # Return as JSON
    # FastAPI automatically converts this dict to JSON
    return {
        "files": file_list,  # The list of filenames
        "count": len(file_list)  # how many files (convenient for clients)
    }

    # Why return a dict instad of just the list?
    # return file_list <- this would work, but...
    # return {"files": file_list} <- This is better because:
    # 1. Extensible - easy to add more fields later (count, pagination, etc. )
    # 2. Self-documenting - {"files": [...]} is clearer than just [...]
    # 3. Standard practice - most API's wrap lists in objects

# --- STEP 9 ---

# New route with a path parameter
# The {name} part is a variable - it can be anything
# We capture it as a function parameter


@app.get("/hello/{name}")
def greet_user(name: str):
    """Greet a user by name.

    Args:
        name (str): The name from the URL path

    Example:
        GET / hello/Alice -> {"message": "Hello Alice"}
        GET / hello/Bob -> {"message": "Hello Bob"}

    """
    # Use an f-string to interpolate the name into the message
    # f"Hello {name}" takes the value of name and puts it in the string
    return {"message": f"Hello {name}"}

# Explanation:
# @app.get("/hello/{name}")
#           ^^^^^^^^^^^^^
#           {name} is a path parameter - a placeholder for any value
#
# def greet_user(name: str):
#                ^^^^
#                The parameter name must match the {name} in the path
#
#                :str
#                ^^^^
#                Type hint - tells FastAPI this should be a string

# --- STEP 10 ---
# New route that squares a number
# Notice we must use 'int' instead of 'str' for the type hint


@app.get("/square/{number}")
def square_number(number: int):
    """Calculate the square of a number.

    Args:
        number (int): An integer to square

    Returns:
        The input number and its square

    Example:
        GET / square/5 -> {"input": 5, "result": 25}
    """
    # Calcuate the sqaure
    result = number * number

    # Return both the input and the result
    return {
        "input": number,    # The number that was provided
        "result": result,   # The squared result
    }

# What happens with type validation:
#
# GET / sqauare/5
#
# FastAPI extracts "5" (string) from URL
#
# FastAPI sees type hint: number: int
#
# FastAPI converts "5" -> 5 (integer)
#
# Calls square_number(5)
#
# Returns {"input": 5, "result": 25}
#
# GET /square/abc
#
# FastAPI extracts "abc" (string) from URL
#
# FastAPI tries to convert "abc" -> int
#
# Conversion fails!
#
# FastAPI returns 422 error automatically (you wrote no validation code!)


# --- STEP 11 ---
# Modified endpoint with an optional query parameter
# Path parameter: {name} - required, part of URL structure
# Query parameter: age - optional, comes after?
@app.get("/hi/{name}")
def greet(name: str, age: int = None):
    """Greet a user by name, optionally including thier age.

    Args:
        name (str): The name from the URL path (required)
        age (int, optional): The user's age from query string. Defaults to None.

    Examples:
        GET /hi/John -> {"message": "Hi John"}
        GET /hi/John?age=25 -> {"message": "Hi John", "age": 25}
    """
    # Start with the basic message
    response = {"message": f"Hi {name}"}

    # If age was provided in the query string, add it to the repsonse
    # age: int = None means "age is optional, defaults to None if not provided"
    if age is not None:
        response["age"] = age
        # Add a personalized message based on age
        response["note"] = f"You are {age} years old"
    return response

# Explanation of parameters:
#
# def greet(name: str, age: int = None):
#           ^^^^  ^^^
#           |     |
#           |     Type hint (must be string)
#           Path parameter - comes from /hi/{name}
#
#                   ^^^^    ^^^^^^^^^^
#                   |       |
#                   |       Default value (makes it optional)
#                   Type hint (must be int if provided)
#
# URL sructure
# http://127.0.0.1:8000/hi/john?age=25
#                       ^^ ^^^^ ^^^^^^
#                       |   |   |
#                      Path Path query parameter
#                          param (optional)

# ---STEP 12---

# New POST endpoint - receives dasta in the request body
# POST is used when you're sending data to the server (creating/updating resources)


@app.post("/data")
def recieve_data(data: dict = Body(...)):
    """Recieve and echo back JSON data

    Args:
        data (dict: A dictionary of any data sent in the request body

    Returns:
        The recieved data with a confirmation message

    Example request body:
        {"name": "Alice", "occupation": "Engineer"}

    Example resopnse:
        {"recieved": {"name": "Alice", "occupation": "Engineer"},
        "message": "Data received successfully"
        }
    """
    # Echo back the data we recieved
    return {
        "received": data,
        "message": "Data received successfully",
        "data_type": type(data).__name__  # Show it's a dict
    }

# Explanation:
# @app.post("/data")
#           ^^^^^^
#           POST method - used for sending data to the server
#           (vs GET which retrieves data)
#
# data: dict = Body(...)
#       ^^^    ^^^^^^^^^
#       |      |
#       |      Body(...) tells FastAPI to expect data in request body
#       |      The ... means it's required (no default value)
#       Type hint - expects a dictionary
#
# When to use POST vs GET:
# GET - Retrieve data (like reading a book)
# POST - Send data (like submitting a form)


# ==============================================================================
# DIRECT TESTING (for development only)
# ==============================================================================

# This code only runs when you exectute the script directly: python main.py
# It does NOT run when uvicorn imports the file: uvicorn main:app
if __name__ == "__main__":
    # Test the list_managed_files function
    print("\n" + "=" * 60)
    print("Testing list_managed_files():")
    print("="*60)

    # List files in our data/files_directory
    files = list_managed_files("data/files")

    print(f"\nFound {len(files)} managed files:")
    for filename in files:
        print(f" - {filename}")

    print("\n" + "=" * 60)

    # Explanation:
    # if __name__ == "__main__" is a Python idiom
    # - When you run python main.py
    # -> __name__ is "__main__" , so this code runs
    # - When you run: uvicorn main:app
    # -> __name__ is "main", so this code is skipped
    # This lets us test functions without starting the webserver
