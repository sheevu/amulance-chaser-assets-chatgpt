LIGHT VERSION: download the GLB zips for the game; FBX zips are only needed for Unity/other tools. Extract all into one folder. Texture copies are not included (they are inside each model).

# Lucknow Ambulance Game - 3D Asset Pack

Folders 01-05 hold one .glb (primary) and one .fbx (secondary) per element. `Textures/` has a copy of each 1024x1024 atlas
(already embedded). `Previews/` has contact sheets, `Inventory.csv` opens in Google Sheets.

## Conventions
- Y-up, front = +Z, pivot = bottom centre, units = metres.
- Characters 1.70 m (patient is lying, cow is animal scale). Ambulance vans and 4x4s 5.0 m long.
- Colour = shared palette UVs inside each atlas (flat colours), plus text panels. Two materials: normal and glow.
  These are not unique lightmap UVs: let the engine generate lightmap UVs if you bake lighting.
- Animation-ready node names (no skeleton/rig): characters Leg_L/R, Arm_L/R, Torso, Head; vehicles Wheel_*, LightBar;
  signal Lamp_Red/Amber/Green; hospital gate Gate_L/R.

## Three.js
    import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
    const gltf = await new GLTFLoader().loadAsync('02_Vehicles/VEH_Ambulance_Core.glb');
    scene.add(gltf.scene);
    gltf.scene.traverse(o => { if (o.name.startsWith('Wheel_')) wheels.push(o); }); // wheel.rotation.x += speed * dt

## Godot 4
Drag the .glb into the FileSystem panel, then drag it into your scene.

## Unity
Use the .fbx: drag its folder into Assets. If it looks grey, select the file > Materials tab > Extract Textures.
(.glb in Unity needs the free glTFast package.)

## Rebuild or edit (optional, source/ folder)
Windows, step by step:
1. Install Python from python.org in the version that matches the `bpy` package (built here with Python 3.13). Tick "Add to PATH".
2. Unzip this pack. Press the Windows key, type `cmd`, press Enter.
3. Type `cd ` (with a space), drag the `source` folder into the window, press Enter.
4. Paste: `pip install bpy pillow`
5. Paste: `python build.py ..\rebuilt`        (one model only: `python build.py ..\rebuilt VEH_Ambulance_Core`)
The scripts look for Noto fonts at Linux paths: change FONT_EN and FONT_HI at the top of lib.py to your .ttf files
(Noto Sans Bold and Noto Sans Devanagari Bold, free from Google Fonts). Hindi shaping needs Pillow with raqm support.

## Notes
- The medical mark is a blue six-arm star, not a red cross: the red cross emblem is legally protected in India.
- Billboards are fictional public-safety art with no government emblem. KGMU is a real institution: check you are happy
  to use its name before publishing.
