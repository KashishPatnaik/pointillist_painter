import turtle
import tkinter as tk
from tkinter import filedialog
import random
import time
from PIL import Image, ImageFilter

def select_image_file():
    """Opens a native system file-picker dialog."""
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    root.update()  # Ensures the dialog initializes cleanly on Windows
    
    file_path = filedialog.askopenfilename(
        parent=root,
        title="Select an Image to Paint",
        filetypes=[
            ("Image files", "*.jpg *.jpeg *.png *.webp *.bmp *.tiff"),
            ("All files", "*.*")
        ]
    )
    root.destroy()
    return file_path

def run_painter(image_path):
    if not image_path:
        print("No image selected. Exiting.")
        return

    # ----------------- Turtle Screen Setup -----------------
    screen = turtle.Screen()
    root = screen.cv._rootwindow
    root.attributes("-fullscreen", True)

    canvas_width = root.winfo_screenwidth()
    canvas_height = root.winfo_screenheight()

    screen.setup(width=canvas_width, height=canvas_height)
    screen.bgcolor("#081224")
    screen.colormode(255)
    screen.tracer(0)

    # Allow exiting with Esc key at any point
    screen.onkey(turtle.bye, "Escape")
    screen.listen()

    t = turtle.Turtle()
    t.hideturtle()
    t.speed(0)
    t.penup()

    # ----------------- Image Processing -----------------
    try:
        img = Image.open(image_path).convert("RGB")
    except Exception as e:
        print(f"Error opening image: {e}")
        turtle.bye()
        return

    img = img.resize((canvas_width, canvas_height), Image.Resampling.LANCZOS)
    pixels = img.load()

    gray = img.convert("L")
    edges = gray.filter(ImageFilter.FIND_EDGES)
    edge_pixels = edges.load()

    half_w = canvas_width / 2
    half_h = canvas_height / 2
    dot_counter = 0
    batch_refresh = 700

    def place_dot(x, y, diameter, color):
        nonlocal dot_counter
        t.goto(x - half_w, half_h - y)
        t.dot(diameter, color)

        dot_counter += 1
        if dot_counter % batch_refresh == 0:
            screen.update()

    # ----------------- Dynamic Multi-Pass Painting -----------------
    try:
        # Phase 1: Coarse undercoat base
        print("Phase 1: Broad color wash...")
        for _ in range(18000):
            px = random.randint(0, canvas_width - 1)
            py = random.randint(0, canvas_height - 1)
            place_dot(px, py, diameter=random.randint(14, 20), color=pixels[px, py])

        # Phase 2: Medium texture fill
        print("Phase 2: Mid-tone texture...")
        for _ in range(35000):
            px = random.randint(0, canvas_width - 1)
            py = random.randint(0, canvas_height - 1)
            place_dot(px, py, diameter=random.randint(7, 11), color=pixels[px, py])

        # Phase 3: Fine detail stippling on edges and high contrast areas
        print("Phase 3: Fine details & highlights...")
        for _ in range(45000):
            px = random.randint(0, canvas_width - 1)
            py = random.randint(0, canvas_height - 1)
            
            if edge_pixels[px, py] < 20 and random.random() > 0.12:
                continue
            place_dot(px, py, diameter=random.randint(2, 4), color=pixels[px, py])

        # ----------------- Completion -----------------
        screen.update()
        print("Complete! Closing in 3 seconds...")
        time.sleep(3)
        turtle.bye()

    except (turtle.Terminator, tk.TclError):
        print("Painting closed early by user.")

# ----------------- Entry Point -----------------
if __name__ == "__main__":
    print("Opening file picker...")
    selected_file = select_image_file()
    run_painter(selected_file)