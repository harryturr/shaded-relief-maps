import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource
import rasterio
from rasterio.enums import Resampling
from PIL import Image

def generate_preview(dem_path, map_path, output_path="preview.png", z_factor=1.0):
    """
    Generates a 2D shaded relief preview.
    
    Args:
        dem_path (str): Path to the DEM file (GeoTIFF recommended).
        map_path (str): Path to the vintage map image.
        output_path (str): Path to save the output image.
        z_factor (float): Vertical exaggeration factor.
    """
    print(f"Loading Map: {map_path}")
    try:
        # Open map image
        map_img = Image.open(map_path)
        map_img = map_img.convert("RGBA")
        map_width, map_height = map_img.size
        
        map_array = np.array(map_img)
        # Normalize map array to 0-1 for matplotlib
        map_array = map_array / 255.0
    except Exception as e:
        print(f"Error loading Map: {e}")
        return

    print(f"Loading DEM: {dem_path}")
    try:
        with rasterio.open(dem_path) as src:
            # Read DEM and resize to match Map dimensions
            elevation = src.read(
                1,
                out_shape=(map_height, map_width),
                resampling=Resampling.bilinear
            )
    except Exception as e:
        print(f"Error loading DEM: {e}")
        return


    print("Generating Hillshade...")
    ls = LightSource(azdeg=315, altdeg=45)
    
    # Calculate hillshade
    # vert_exag controls how steep the terrain looks
    rgb = ls.shade(elevation, cmap=plt.cm.gray, blend_mode='overlay', vert_exag=z_factor)
    
    # Blend the map with the hillshade
    # We can use the hillshade as an intensity layer to modulate the map colors
    # Or use matplotlib's blend_hsv or similar, but let's do a simple multiply/overlay simulation
    
    # Create the shaded map
    # shade_rgb() allows overlaying the data (elevation) with a colormap, 
    # but we want to overlay an EXISTING image (the map).
    
    # Custom blending: Multiply hillshade intensity with map
    hillshade_intensity = ls.hillshade(elevation, vert_exag=z_factor)
    
    # Expand dimensions for broadcasting
    hillshade_intensity = np.expand_dims(hillshade_intensity, axis=2)
    
    # Simple Multiply Blend (Darkens the map based on shadows)
    # You might want 'Soft Light' or 'Overlay' for better results, but Multiply is safe.
    blended = map_array[..., :3] * hillshade_intensity
    
    # Add alpha channel back if it existed
    if map_array.shape[2] == 4:
        alpha = map_array[..., 3:]
        blended = np.dstack((blended, alpha))

    print(f"Saving preview to: {output_path}")
    plt.imsave(output_path, blended)
    print("Done!")

import argparse
import os

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate a 2D shaded relief preview.")
    parser.add_argument("dem_path", help="Path to the DEM file (GeoTIFF)")
    parser.add_argument("map_path", help="Path to the vintage map image")
    parser.add_argument("--output", default="preview.png", help="Path to save the output image")
    parser.add_argument("--z_factor", type=float, default=1.0, help="Vertical exaggeration factor")

    args = parser.parse_args()

    if not os.path.exists(args.dem_path):
        print(f"Error: DEM file not found at {args.dem_path}")
    elif not os.path.exists(args.map_path):
        print(f"Error: Map file not found at {args.map_path}")
    else:
        generate_preview(args.dem_path, args.map_path, args.output, args.z_factor)
