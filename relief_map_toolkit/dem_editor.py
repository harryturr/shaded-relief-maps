import tkinter as tk
from tkinter import filedialog, messagebox, Scale
from PIL import Image, ImageTk, ImageDraw
import rasterio
import numpy as np
import os

class DEMEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("Relief Map DEM Editor")
        self.root.geometry("1200x800")
        
        # Data State
        self.dem_path = None
        self.map_path = None
        self.dem_data = None # Numpy array (Full Res)
        self.dem_profile = None
        self.map_image = None # PIL Image (Full Res)
        
        # Preview State
        self.preview_scale = 1.0
        self.preview_image = None # PIL Image (Combined)
        self.tk_image = None
        
        # Tool State
        self.current_tool = None # 'rectangle', 'polygon', 'brush'
        self.selection_points = []
        self.brush_size = 50
        self.is_drawing = False
        
        self.setup_ui()
        
    def setup_ui(self):
        # --- Toolbar ---
        toolbar = tk.Frame(self.root, bd=1, relief=tk.RAISED)
        toolbar.pack(side=tk.TOP, fill=tk.X)
        
        tk.Button(toolbar, text="Load DEM", command=self.load_dem).pack(side=tk.LEFT, padx=2, pady=2)
        tk.Button(toolbar, text="Load Map", command=self.load_map).pack(side=tk.LEFT, padx=2, pady=2)
        tk.Button(toolbar, text="Save DEM", command=self.save_dem).pack(side=tk.LEFT, padx=20, pady=2)
        
        tk.Label(toolbar, text=" | ").pack(side=tk.LEFT)
        
        self.tool_var = tk.StringVar(value="none")
        tk.Radiobutton(toolbar, text="Rectangle Select", variable=self.tool_var, value="rectangle", indicatoron=0, command=self.set_tool).pack(side=tk.LEFT, padx=2)
        tk.Radiobutton(toolbar, text="Polygon Select", variable=self.tool_var, value="polygon", indicatoron=0, command=self.set_tool).pack(side=tk.LEFT, padx=2)
        tk.Radiobutton(toolbar, text="Brush Eraser", variable=self.tool_var, value="brush", indicatoron=0, command=self.set_tool).pack(side=tk.LEFT, padx=2)
        
        tk.Label(toolbar, text="Brush Size:").pack(side=tk.LEFT, padx=5)
        self.brush_scale = tk.Scale(toolbar, from_=10, to=500, orient=tk.HORIZONTAL)
        self.brush_scale.set(50)
        self.brush_scale.pack(side=tk.LEFT)
        
        tk.Label(toolbar, text=" | ").pack(side=tk.LEFT)
        
        tk.Button(toolbar, text="Crop to Selection", command=self.crop_selection).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="Erase Selection", command=self.erase_selection).pack(side=tk.LEFT, padx=2)
        tk.Button(toolbar, text="Reset", command=self.reset_dem).pack(side=tk.LEFT, padx=10)

        # --- Canvas ---
        self.canvas_frame = tk.Frame(self.root)
        self.canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        self.canvas = tk.Canvas(self.canvas_frame, bg="gray")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Events
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        
        # --- Status ---
        self.status_var = tk.StringVar()
        self.status_var.set("Ready. Load a DEM to start.")
        tk.Label(self.root, textvariable=self.status_var, bd=1, relief=tk.SUNKEN, anchor=tk.W).pack(side=tk.BOTTOM, fill=tk.X)

    def set_tool(self):
        self.current_tool = self.tool_var.get()
        self.selection_points = []
        self.update_preview()
        self.status_var.set(f"Tool: {self.current_tool}")

    def load_dem(self):
        path = filedialog.askopenfilename(filetypes=[("TIFF Files", "*.tif"), ("All Files", "*.*")])
        if not path: return
        
        try:
            with rasterio.open(path) as src:
                self.dem_data = src.read(1)
                self.dem_profile = src.profile
                self.dem_path = path
                
            # Normalize for display (min-max scaling to 0-255)
            self.original_dem_data = self.dem_data.copy() # Backup for reset
            self.update_preview()
            self.status_var.set(f"Loaded DEM: {os.path.basename(path)}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load DEM: {e}")

    def load_map(self):
        path = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.tif"), ("All Files", "*.*")])
        if not path: return
        
        try:
            self.map_image = Image.open(path).convert("RGBA")
            self.map_path = path
            self.update_preview()
            self.status_var.set(f"Loaded Map: {os.path.basename(path)}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load Map: {e}")

    def update_preview(self):
        if self.dem_data is None: return
        
        # 1. Create DEM Image
        # Normalize to 0-255
        min_val = np.nanmin(self.dem_data)
        max_val = np.nanmax(self.dem_data)
        
        if max_val == min_val:
            norm_data = np.zeros_like(self.dem_data, dtype=np.uint8)
        else:
            norm_data = ((self.dem_data - min_val) / (max_val - min_val) * 255).astype(np.uint8)
            
        dem_img = Image.fromarray(norm_data, mode='L').convert("RGBA")
        
        # 2. Resize to fit Canvas
        cw = self.canvas.winfo_width()
        ch = self.canvas.winfo_height()
        if cw < 10 or ch < 10: cw, ch = 800, 600 # Default if not mapped yet
        
        w, h = dem_img.size
        scale_w = cw / w
        scale_h = ch / h
        self.preview_scale = min(scale_w, scale_h) * 0.9 # 90% fit
        
        new_w = int(w * self.preview_scale)
        new_h = int(h * self.preview_scale)
        
        dem_preview = dem_img.resize((new_w, new_h), Image.Resampling.NEAREST)
        
        # 3. Overlay Map if exists
        final_preview = dem_preview
        if self.map_image:
            map_preview = self.map_image.resize((new_w, new_h), Image.Resampling.LANCZOS)
            # Blend: Map 50% + DEM 50%
            final_preview = Image.blend(map_preview, dem_preview, 0.5)
            
        # 4. Draw Selection
        draw = ImageDraw.Draw(final_preview)
        if self.current_tool == 'rectangle' and len(self.selection_points) == 2:
            draw.rectangle(self.selection_points, outline="red", width=2)
        elif self.current_tool == 'polygon' and len(self.selection_points) > 1:
            draw.polygon(self.selection_points, outline="red")
            # Draw lines for partial polygon
            draw.line(self.selection_points + [self.selection_points[0]], fill="red", width=2)

        self.tk_image = ImageTk.PhotoImage(final_preview)
        self.canvas.delete("all")
        # Center image
        x_center = cw // 2
        y_center = ch // 2
        self.canvas.create_image(x_center, y_center, image=self.tk_image, anchor=tk.CENTER)
        
        # Store offset for coordinate mapping
        self.img_x_offset = x_center - (new_w // 2)
        self.img_y_offset = y_center - (new_h // 2)

    def canvas_to_data_coords(self, cx, cy):
        # Convert canvas (screen) coords to data (numpy array) coords
        if self.preview_scale == 0: return 0, 0
        
        rel_x = cx - self.img_x_offset
        rel_y = cy - self.img_y_offset
        
        data_x = int(rel_x / self.preview_scale)
        data_y = int(rel_y / self.preview_scale)
        
        return data_x, data_y
        
    def data_to_preview_coords(self, dx, dy):
        px = int(dx * self.preview_scale)
        py = int(dy * self.preview_scale)
        return px, py

    def on_click(self, event):
        if not self.dem_data is None:
            self.is_drawing = True
            
            if self.current_tool == 'rectangle':
                # Start point (preview coords)
                px = event.x - self.img_x_offset
                py = event.y - self.img_y_offset
                self.selection_points = [(px, py), (px, py)]
                self.update_preview()
                
            elif self.current_tool == 'polygon':
                px = event.x - self.img_x_offset
                py = event.y - self.img_y_offset
                self.selection_points.append((px, py))
                self.update_preview()
                
            elif self.current_tool == 'brush':
                self.apply_brush(event.x, event.y)

    def on_drag(self, event):
        if not self.is_drawing: return
        
        if self.current_tool == 'rectangle':
            px = event.x - self.img_x_offset
            py = event.y - self.img_y_offset
            self.selection_points[1] = (px, py)
            self.update_preview()
            
        elif self.current_tool == 'brush':
            self.apply_brush(event.x, event.y)

    def on_release(self, event):
        if self.current_tool == 'rectangle':
            self.is_drawing = False
        elif self.current_tool == 'brush':
            self.is_drawing = False
            self.update_preview() # Final refresh

    def apply_brush(self, cx, cy):
        # Brush erases directly on the data
        dx, dy = self.canvas_to_data_coords(cx, cy)
        radius = int(self.brush_scale.get() / self.preview_scale / 2) # Scale brush to data
        
        h, w = self.dem_data.shape
        
        # Create a circular mask
        y, x = np.ogrid[-radius:radius, -radius:radius]
        mask = x*x + y*y <= radius*radius
        
        # Bounds check
        y_min = max(0, dy - radius)
        y_max = min(h, dy + radius)
        x_min = max(0, dx - radius)
        x_max = min(w, dx + radius)
        
        # Adjust mask for boundaries
        mask_y_min = max(0, -(dy - radius))
        mask_y_max = mask.shape[0] - max(0, (dy + radius) - h)
        mask_x_min = max(0, -(dx - radius))
        mask_x_max = mask.shape[1] - max(0, (dx + radius) - w)
        
        valid_mask = mask[mask_y_min:mask_y_max, mask_x_min:mask_x_max]
        
        # Apply 0 to masked area
        self.dem_data[y_min:y_max, x_min:x_max][valid_mask] = 0
        
        # Only update preview periodically or on release for performance? 
        # For now, let's try updating every time (might be slow for large DEMs)
        # Optimization: Draw on the preview image directly instead of regenerating everything?
        # For MVP, let's just regenerate. If slow, we optimize.
        # Actually, regenerating the whole preview for every brush move is too slow.
        # Let's just draw on the canvas for feedback, and update preview on release.
        
        # Draw feedback on canvas
        r = self.brush_scale.get() / 2
        self.canvas.create_oval(cx-r, cy-r, cx+r, cy+r, fill="red", outline="")

    def crop_selection(self):
        if not self.selection_points: return
        
        mask = np.zeros_like(self.dem_data, dtype=bool)
        h, w = self.dem_data.shape
        
        if self.current_tool == 'rectangle':
            p1, p2 = self.selection_points
            x1, y1 = self.canvas_to_data_coords(p1[0] + self.img_x_offset, p1[1] + self.img_y_offset)
            x2, y2 = self.canvas_to_data_coords(p2[0] + self.img_x_offset, p2[1] + self.img_y_offset)
            
            x_min, x_max = sorted([x1, x2])
            y_min, y_max = sorted([y1, y2])
            
            mask[y_min:y_max, x_min:x_max] = True
            
        elif self.current_tool == 'polygon':
            # Use PIL to draw polygon mask
            poly_pts = []
            for px, py in self.selection_points:
                dx, dy = self.canvas_to_data_coords(px + self.img_x_offset, py + self.img_y_offset)
                poly_pts.append((dx, dy))
                
            img = Image.new('L', (w, h), 0)
            ImageDraw.Draw(img).polygon(poly_pts, outline=1, fill=1)
            mask = np.array(img, dtype=bool)
            
        # Apply Crop (Keep inside, zero outside)
        self.dem_data[~mask] = 0
        self.selection_points = [] # Clear selection
        self.update_preview()
        self.status_var.set("Cropped to selection.")

    def erase_selection(self):
        if not self.selection_points: return
        
        mask = np.zeros_like(self.dem_data, dtype=bool)
        h, w = self.dem_data.shape
        
        if self.current_tool == 'rectangle':
            p1, p2 = self.selection_points
            x1, y1 = self.canvas_to_data_coords(p1[0] + self.img_x_offset, p1[1] + self.img_y_offset)
            x2, y2 = self.canvas_to_data_coords(p2[0] + self.img_x_offset, p2[1] + self.img_y_offset)
            
            x_min, x_max = sorted([x1, x2])
            y_min, y_max = sorted([y1, y2])
            
            mask[y_min:y_max, x_min:x_max] = True
            
        elif self.current_tool == 'polygon':
            poly_pts = []
            for px, py in self.selection_points:
                dx, dy = self.canvas_to_data_coords(px + self.img_x_offset, py + self.img_y_offset)
                poly_pts.append((dx, dy))
                
            img = Image.new('L', (w, h), 0)
            ImageDraw.Draw(img).polygon(poly_pts, outline=1, fill=1)
            mask = np.array(img, dtype=bool)
            
        # Apply Erase (Zero inside)
        self.dem_data[mask] = 0
        self.selection_points = []
        self.update_preview()
        self.status_var.set("Erased selection.")

    def reset_dem(self):
        if self.original_dem_data is not None:
            self.dem_data = self.original_dem_data.copy()
            self.update_preview()
            self.status_var.set("Reset to original.")

    def save_dem(self):
        if self.dem_data is None: return
        path = filedialog.asksaveasfilename(defaultextension=".tif", filetypes=[("TIFF Files", "*.tif")])
        if not path: return
        
        try:
            with rasterio.open(path, 'w', **self.dem_profile) as dst:
                dst.write(self.dem_data, 1)
            messagebox.showinfo("Success", f"Saved DEM to {path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = DEMEditor(root)
    root.mainloop()
