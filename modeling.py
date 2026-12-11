"""Parametric sample geometry and STL → GLB conversion (all dimensions in mm)."""
from pathlib import Path
import argparse
import trimesh


def make_model(kind: str, width: float, depth: float, height: float) -> trimesh.Trimesh:
    if not all(5 <= v <= 500 for v in (width, depth, height)):
        raise ValueError('Dimensions must be between 5 and 500 mm.')
    pieces = []
    def box(extents, center):
        mesh = trimesh.creation.box(extents=extents)
        mesh.apply_translation(center)
        pieces.append(mesh)
    if kind == 'phone_stand':
        # Base plus rear stop and front lip; robust manifold individual components.
        base_t = max(3, height * .09)
        lip_t = max(3, depth * .07)
        lip_h = max(5, height * .16)
        rear_t = max(3, depth * .10)
        box([width, depth, base_t], [0, 0, base_t / 2])
        box([width, lip_t, lip_h], [0, -depth / 2 + lip_t / 2, base_t + lip_h / 2])
        box([width, rear_t, height - base_t], [0, depth / 2 - rear_t / 2, (height + base_t) / 2])
    elif kind == 'desk_organizer':
        wall = min(3, width / 8, depth / 8)
        floor = min(3, height / 5)
        box([width, depth, floor], [0, 0, floor/2])
        box([wall, depth, height-floor], [-width/2+wall/2, 0, (height+floor)/2])
        box([wall, depth, height-floor], [width/2-wall/2, 0, (height+floor)/2])
        box([width-2*wall, wall, height-floor], [0, -depth/2+wall/2, (height+floor)/2])
        box([width-2*wall, wall, height-floor], [0, depth/2-wall/2, (height+floor)/2])
    else:
        raise ValueError('Unknown model type.')
    # STL supports triangle soups; GLB retains geometry. Seams are intentional in MVP.
    return trimesh.util.concatenate(pieces)


def export_model(mesh, path):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.suffix.lower() == '.glb':
        scene = trimesh.Scene()
        scene.add_geometry(mesh, geom_name='sample_model')
        scene.export(str(p))
    elif p.suffix.lower() == '.stl':
        mesh.export(str(p))
    else:
        raise ValueError('Output must be .stl or .glb')


def stl_to_glb(input_path, output_path):
    geometry = trimesh.load(str(input_path), force='mesh')
    if geometry.is_empty:
        raise ValueError('STL contains no geometry')
    export_model(geometry, output_path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Generate sample models or convert STL to GLB')
    parser.add_argument('--model', choices=['phone_stand','desk_organizer'], default='phone_stand')
    parser.add_argument('--width', type=float, default=90)
    parser.add_argument('--depth', type=float, default=110)
    parser.add_argument('--height', type=float, default=75)
    parser.add_argument('--output', default='samples/phone_stand.stl')
    parser.add_argument('--convert', help='Existing STL file to convert instead of creating new model')
    args = parser.parse_args()
    if args.convert:
        stl_to_glb(args.convert, args.output)
    else:
        export_model(make_model(args.model, args.width, args.depth, args.height), args.output)
    print('Saved:', args.output)
