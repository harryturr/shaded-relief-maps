import bpy
import os

def setup_relief_map(dem_path, map_texture_path, displacement_strength=0.5, subdivision_level=6):
    """
    Sets up a 3D relief map in Blender using a DEM and a texture map.
    
    Args:
        dem_path (str): Absolute path to the DEM image (displacement).
        map_texture_path (str): Absolute path to the vintage map image (color).
        displacement_strength (float): Strength of the displacement modifier.
        subdivision_level (int): Viewport subdivision level (render will be higher).
    """
    
    # 1. Cleanup: Remove default cube if it exists
    if "Cube" in bpy.data.objects:
        bpy.data.objects.remove(bpy.data.objects["Cube"], do_unlink=True)
        
    # 2. Import Images
    try:
        dem_image = bpy.data.images.load(dem_path)
        map_image = bpy.data.images.load(map_texture_path)
    except RuntimeError as e:
        print(f"Error loading images: {e}")
        return

    # 3. Create Plane
    bpy.ops.mesh.primitive_plane_add(size=2, enter_editmode=False, align='WORLD', location=(0, 0, 0))
    plane = bpy.context.active_object
    plane.name = "Relief_Map_Plane"
    
    # Adjust plane aspect ratio to match the map image
    aspect_ratio = map_image.size[0] / map_image.size[1]
    plane.scale[0] = aspect_ratio
    plane.scale[1] = 1.0
    
    # 4. Setup Material (Shader)
    mat = bpy.data.materials.new(name="Relief_Material")
    mat.use_nodes = True
    plane.data.materials.append(mat)
    
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    
    # Clear default nodes
    nodes.clear()
    
    # Create Nodes
    node_output = nodes.new(type='ShaderNodeOutputMaterial')
    node_principled = nodes.new(type='ShaderNodeBsdfPrincipled')
    node_tex_image = nodes.new(type='ShaderNodeTexImage')
    
    # Configure Texture Node
    node_tex_image.image = map_image
    node_tex_image.interpolation = 'Cubic'
    
    # Link Nodes
    links.new(node_tex_image.outputs['Color'], node_principled.inputs['Base Color'])
    links.new(node_principled.outputs['BSDF'], node_output.inputs['Surface'])
    
    # Position Nodes nicely
    node_output.location = (400, 0)
    node_principled.location = (0, 0)
    node_tex_image.location = (-400, 0)
    
    # 5. Setup Displacement (Modifier based for better viewport performance)
    # Add Subdivision Surface Modifier
    subsurf = plane.modifiers.new(name="Subdivision", type='SUBSURF')
    subsurf.subdivision_type = 'SIMPLE' # Important: Simple to keep the shape, just add geometry
    subsurf.levels = subdivision_level
    subsurf.render_levels = subdivision_level + 2 # Higher for render
    
    # Create Texture for Displacement
    disp_texture = bpy.data.textures.new(name="Displacement_Texture", type='IMAGE')
    disp_texture.image = dem_image
    
    # Add Displacement Modifier
    disp = plane.modifiers.new(name="Displacement", type='DISPLACE')
    disp.texture = disp_texture
    disp.strength = displacement_strength
    disp.mid_level = 0.0 # Adjust based on your DEM's lowest point, usually 0
    disp.texture_coords = 'UV'
    
    # 6. Setup Lighting (Sun)
    if "Light" in bpy.data.objects:
        light = bpy.data.objects["Light"]
        light.data.type = 'SUN'
        light.data.energy = 5.0
        light.rotation_euler = (0.785, 0.0, 0.5) # Angled sun
    else:
        bpy.ops.object.light_add(type='SUN', location=(10, 10, 10))
        light = bpy.context.active_object
        light.data.energy = 5.0
    
    # 7. Setup Camera for Print (Orthographic Top-Down)
    setup_print_camera(map_image, plane)
    
    # 8. Render Settings (Cycles is best for this)
    bpy.context.scene.render.engine = 'CYCLES'
    bpy.context.scene.cycles.feature_set = 'EXPERIMENTAL' # For adaptive subdivision
    
    # Optimization: Use GPU if available
    try:
        cycles_prefs = bpy.context.preferences.addons['cycles'].preferences
        cycles_prefs.compute_device_type = 'CUDA' # Try CUDA first
        cycles_prefs.get_devices()
        for device in cycles_prefs.devices:
            device.use = True
        bpy.context.scene.cycles.device = 'GPU'
        print("Enabled GPU Rendering")
    except Exception as e:
        print(f"Could not enable GPU, using CPU: {e}")

    bpy.context.scene.cycles.samples = 32 # Reduced from 128 for speed
    bpy.context.scene.cycles.use_denoising = True # Enable denoising
    
    print("Relief Map Setup Complete!")

def setup_print_camera(map_image, plane):
    """
    Sets up an orthographic camera for top-down 2D rendering at original resolution.
    """
    # Create or get Camera
    if "Camera" in bpy.data.objects:
        cam = bpy.data.objects["Camera"]
    else:
        bpy.ops.object.camera_add()
        cam = bpy.context.active_object
        cam.name = "Camera"
    
    # Set Camera to Orthographic
    cam.data.type = 'ORTHO'
    
    # Position: Centered above the plane
    cam.location = (0, 0, 10)
    cam.rotation_euler = (0, 0, 0) # Looking straight down
    
    # Set Orthographic Scale to match the plane height
    # Plane was created with size=2 and scale[1]=1, so height is 2.0
    cam.data.ortho_scale = 2.0
    
    # Set Render Resolution to match Map Image
    bpy.context.scene.render.resolution_x = map_image.size[0]
    bpy.context.scene.render.resolution_y = map_image.size[1]
    bpy.context.scene.render.resolution_percentage = 100 # Reduce this (e.g. to 50) for faster previews
    
    print(f"Camera setup for print: {map_image.size[0]}x{map_image.size[1]} px")

# --- USAGE ---
# This block allows running from the command line with environment variables
if __name__ == "__main__":
    dem_env = os.environ.get("DEM_PATH")
    map_env = os.environ.get("MAP_PATH")
    strength_env = os.environ.get("DISPLACEMENT_STRENGTH")
    
    if dem_env and map_env:
        print(f"Found environment variables:\nDEM: {dem_env}\nMap: {map_env}")
        
        strength = 0.5 # Default
        if strength_env:
            try:
                strength = float(strength_env)
                print(f"Overriding displacement strength: {strength}")
            except ValueError:
                print(f"Invalid DISPLACEMENT_STRENGTH '{strength_env}', using default {strength}")
                
        setup_relief_map(dem_env, map_env, displacement_strength=strength)
    else:
        print("No environment variables found. Please set DEM_PATH and MAP_PATH or edit the script manually.")
        # Fallback for manual editing in Blender Text Editor
        # DEM_PATH = "/path/to/your/dem.tif" 
        # MAP_PATH = "/path/to/your/vintage_map.png"
        # setup_relief_map(DEM_PATH, MAP_PATH)
