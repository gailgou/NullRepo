import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageEnhance, ImageOps
import os

def open_image():
    file_path = filedialog.askopenfilename(filetypes=[
        ("Image Files", "*.png *.jpg *.jpeg *.heic *.bmp *.tiff *.webp")
    ])
    if file_path:
        try:
            img = Image.open(file_path)
            img.thumbnail((600, 600), Image.Resampling.LANCZOS)
            global original_img, current_img, canvas_img
            original_img = img.copy()
            current_img = img.copy()
            canvas_img = ImageTk.PhotoImage(current_img)
            canvas.delete("all")
            canvas.create_image(0, 0, anchor=tk.NW, image=canvas_img)
            global current_file_path
            current_file_path = file_path
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open image: {str(e)}")

def update_image():
    if 'original_img' not in globals():
        return
    img = original_img.copy()
    
    # Apply adjustments
    contrast = contrast_slider.get()
    brightness = brightness_slider.get()
    saturation = saturation_slider.get()
    exposure = exposure_slider.get()
    color_temp = color_temp_slider.get()
    
    # Contrast
    if contrast != 1.0:
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(contrast)
    
    # Brightness
    if brightness != 1.0:
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(brightness)
    
    # Saturation
    if saturation != 1.0:
        enhancer = ImageEnhance.Color(img)
        img = enhancer.enhance(saturation)
    
    # Exposure
    if exposure != 1.0:
        enhancer = ImageEnhance.Brightness(img)
        img = enhancer.enhance(exposure)
    
    # Color Temperature
    if color_temp != 1.0:
        # Convert to RGB if needed
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        pixels = img.load()
        width, height = img.size
        
        for y in range(height):
            for x in range(width):
                r, g, b = pixels[x, y]
                
                if color_temp > 1.0:
                    # Warm color (more red, less blue)
                    r = min(int(r + (255 - r) * (color_temp - 1.0) * 0.5), 255)
                    b = max(int(b - b * (color_temp - 1.0) * 0.5), 0)
                else:
                    # Cool color (less red, more blue)
                    r = max(int(r - r * (1.0 - color_temp) * 0.5), 0)
                    b = min(int(b + (255 - b) * (1.0 - color_temp) * 0.5), 255)
                
                pixels[x, y] = (r, g, b)
    
    # Update canvas
    global current_img, canvas_img
    current_img = img.copy()
    canvas_img = ImageTk.PhotoImage(current_img)
    canvas.delete("all")
    canvas.create_image(0, 0, anchor=tk.NW, image=canvas_img)

def save_image():
    if 'current_img' not in globals():
        messagebox.showerror("Error", "No image to save")
        return
    
    if 'current_file_path' in globals():
        response = messagebox.askyesnocancel("Save Image", "Do you want to overwrite the original image?\nClick 'Yes' to overwrite, 'No' to save as new file.")
        if response is True:
            try:
                current_img.save(current_file_path, quality=95)
                messagebox.showinfo("Success", "Image saved successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save image: {str(e)}")
        elif response is False:
            save_as_image()
    else:
        save_as_image()

def save_as_image():
    if 'current_img' not in globals():
        messagebox.showerror("Error", "No image to save")
        return
    
    file_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[
        ("PNG Files", "*.png"),
        ("JPEG Files", "*.jpg"),
        ("All Files", "*.*")
    ])
    if file_path:
        try:
            current_img.save(file_path, quality=95)
            messagebox.showinfo("Success", "Image saved successfully!")
            global current_file_path
            current_file_path = file_path
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save image: {str(e)}")

def zoom(event):
    if 'current_img' not in globals():
        return
    
    scale = 1.1 if event.delta > 0 else 0.9
    
    # Get current canvas size
    current_width = current_img.width
    current_height = current_img.height
    
    # Calculate new size
    new_width = int(current_width * scale)
    new_height = int(current_height * scale)
    
    # Resize
    resized = current_img.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    # Update canvas
    global canvas_img
    canvas_img = ImageTk.PhotoImage(resized)
    canvas.delete("all")
    canvas.create_image(0, 0, anchor=tk.NW, image=canvas_img)
    
    # Update canvas scroll region
    canvas.config(scrollregion=canvas.bbox("all"))

# Create main window
root = tk.Tk()
root.title("图片编辑器")
root.geometry("1000x700")

# Create main frame
main_frame = ttk.Frame(root, padding="10")
main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

# Create image canvas
canvas_frame = ttk.Frame(main_frame, borderwidth=2, relief=tk.SUNKEN)
canvas_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))

canvas = tk.Canvas(canvas_frame, bg="white")
canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

# Add scrollbars
v_scroll = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL, command=canvas.yview)
v_scroll.grid(row=0, column=1, sticky=(tk.N, tk.S))

h_scroll = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL, command=canvas.xview)
h_scroll.grid(row=1, column=0, sticky=(tk.W, tk.E))

canvas.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

# Enable zoom
canvas.bind("<MouseWheel>", zoom)

# Create controls panel
controls_panel = ttk.LabelFrame(main_frame, text="图片调节", padding="10")
controls_panel.grid(row=0, column=1, sticky=(tk.N, tk.S), padx=(10, 0))

# Create adjustment sliders
sliders = []

# Contrast
ttk.Label(controls_panel, text="对比度").pack(anchor=tk.W, pady=(0, 5))
contrast_slider = ttk.Scale(controls_panel, from_=0, to=2, value=1, command=lambda v: update_image())
contrast_slider.pack(fill=tk.X, pady=(0, 10))
sliders.append(contrast_slider)

# Brightness
ttk.Label(controls_panel, text="亮度").pack(anchor=tk.W, pady=(0, 5))
brightness_slider = ttk.Scale(controls_panel, from_=0, to=2, value=1, command=lambda v: update_image())
brightness_slider.pack(fill=tk.X, pady=(0, 10))
sliders.append(brightness_slider)

# Saturation
ttk.Label(controls_panel, text="饱和度").pack(anchor=tk.W, pady=(0, 5))
saturation_slider = ttk.Scale(controls_panel, from_=0, to=2, value=1, command=lambda v: update_image())
saturation_slider.pack(fill=tk.X, pady=(0, 10))
sliders.append(saturation_slider)

# Exposure
ttk.Label(controls_panel, text="曝光").pack(anchor=tk.W, pady=(0, 5))
exposure_slider = ttk.Scale(controls_panel, from_=0, to=2, value=1, command=lambda v: update_image())
exposure_slider.pack(fill=tk.X, pady=(0, 10))
sliders.append(exposure_slider)

# Color Temperature
ttk.Label(controls_panel, text="色温").pack(anchor=tk.W, pady=(0, 5))
color_temp_slider = ttk.Scale(controls_panel, from_=0, to=2, value=1, command=lambda v: update_image())
color_temp_slider.pack(fill=tk.X, pady=(0, 10))
sliders.append(color_temp_slider)

# Create button panel
button_panel = ttk.LabelFrame(main_frame, text="操作", padding="10")
button_panel.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))

# Open button
open_btn = ttk.Button(button_panel, text="打开图片", command=open_image)
open_btn.pack(side=tk.LEFT, padx=(0, 10))

# Save button
save_btn = ttk.Button(button_panel, text="保存图片", command=save_image)
save_btn.pack(side=tk.LEFT, padx=(0, 10))

# Save As button
save_as_btn = ttk.Button(button_panel, text="另存为", command=save_as_image)
save_as_btn.pack(side=tk.LEFT)

# Configure resizing
root.columnconfigure(0, weight=1)
root.rowconfigure(0, weight=1)

main_frame.columnconfigure(0, weight=1)
main_frame.rowconfigure(0, weight=1)

canvas_frame.columnconfigure(0, weight=1)
canvas_frame.rowconfigure(0, weight=1)

controls_panel.columnconfigure(0, weight=1)
button_panel.columnconfigure(0, weight=1)

root.mainloop()