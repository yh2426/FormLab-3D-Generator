# FormLab 3D Model Generator (working MVP)

This prototype includes external STL/GLB file upload and in-browser preview, a photo reference upload, editable numeric dimensions with mm/cm/in units, two 3D parametric samples, orbit/zoom controls, mock and real generation, loading/error states, STL/GLB downloads, and an STL → GLB converter.

## Start

```bash
cd model_lab
python -m pip install -r requirements.txt
python -m uvicorn app:app --reload
```

Open **http://127.0.0.1:8000** in a modern browser. Internet access is needed for the Three.js browser modules loaded from jsDelivr. Python generation, conversion, and sample assets work offline.

## Use

1. Optionally upload a JPG, PNG, or WEBP. The image is shown as a reference **but does not affect the geometry**.
2. Pick Phone Stand or Desk Organizer and edit width, depth, height, and units.
3. Keep **Use mock AI response** checked to test the interaction, 3D view, and status states without downloads.
4. Uncheck mock mode and click **Generate 3D Model** to produce actual downloadable STL and GLB files under `outputs/`.
5. Rotate by dragging, zoom using scroll/zoom buttons, pan using right mouse drag, or toggle auto rotate.
6. Select any STL under the converter section and click **Convert and download GLB**.

## Preview external STL or GLB files

1. In **Upload 3D model (STL / GLB)**, choose a local `.stl` or `.glb` file (up to 30 MB).
2. The right-side viewer switches immediately to that file. Orbit, zoom, auto rotate, and reset camera still work.
3. Use **Return to sample model** to restore the parametric preview, or click **Generate 3D Model** to generate a fresh sample.
4. External file preview does **not** generate new downloadable files or change the Download STL/GLB buttons. These buttons only become available for newly generated FormLab models. To convert an external STL, use the separate **STL → GLB converter** and download its result.
5. Use the provided `samples/desk_organizer.stl` or `samples/desk_organizer.glb` to confirm the viewer changes from Phone Stand to Desk Organizer.

The **Reference photo** is a separate image-only preview. Uploading an image does not change the 3D model. Imported GLB materials are displayed when present; STL usually has no material or unit metadata.

## Generate files from CLI

```bash
python modeling.py --model phone_stand --width 90 --depth 110 --height 75 --output samples/phone_stand.stl
python modeling.py --model desk_organizer --width 120 --depth 85 --height 65 --output samples/desk_organizer.glb
python modeling.py --convert samples/phone_stand.stl --output samples/phone_stand_converted.glb
```

All modeling CLI dimensions are **millimeters**. The server converts cm/in inputs to mm. Model parameters range from 5 to 500 mm after conversion.

## Sample dimensions

| Model | Width | Depth | Height |
| --- | ---: | ---: | ---: |
| Phone stand | 90 mm | 110 mm | 75 mm |
| Desk organizer | 120 mm | 85 mm | 65 mm |

## Constraints and future work

* These are editable geometric templates, **not photo-to-3D** results or outputs from a live generative AI model. The UI uses a mock success response to develop the flow, while the backend creates deterministic real geometry.
* The sample models combine box primitives. Parts can intersect, so the exported mesh is not guaranteed watertight. Inspect and repair in a slicer before physical printing; add boolean union, fillets, tolerances, and printability tests for production.
* GLB contains a triangle mesh but no UV textures. Converting STL to GLB does not restore absent materials, original units, UVs, or source CAD features. STL has no dependable unit metadata; the converter assumes its coordinates are mm.
* USDZ is not implemented here. Explore an additional USDZ export pipeline for Quick Look on iOS, e.g., Blender/USD tooling or Apple's supported USDZ conversion workflows; validate textures, axes, scale, and appearance on target XR devices.
* Uploaded images are browser-side previews and are not sent to the server.
* CDN-hosted Three.js needs network access. To run entirely offline, vendor matching Three.js modules and update the import map.
