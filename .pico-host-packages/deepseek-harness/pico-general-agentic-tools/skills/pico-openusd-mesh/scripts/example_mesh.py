"""Create a parameterized asymmetric wedge with two materials, in meters."""

import argparse
import json
from pathlib import Path

from mesh_spec import validate_spec


def wedge(width=2.0, height=1.0, depth=0.6):
    if not all(v > 0 for v in (width, height, depth)):
        raise ValueError("Dimensions must be positive")
    points = [
        [0, 0, 0],
        [width, 0, 0],
        [0, height, 0],
        [0, 0, depth],
        [width, 0, depth],
        [0, height, depth],
    ]
    triangles = [
        [0, 2, 1],
        [3, 4, 5],
        [0, 1, 4],
        [0, 4, 3],
        [0, 3, 5],
        [0, 5, 2],
        [1, 2, 5],
        [1, 5, 4],
    ]
    spec = dict(
        schemaVersion=1,
        name="Wedge",
        materials=[
            dict(name="Blue", baseColor=[0.05, 0.2, 0.8], roughness=0.6, metallic=0),
            dict(name="Copper", baseColor=[0.6, 0.25, 0.1], roughness=0.3, metallic=0.8),
        ],
        meshes=[
            dict(
                path="Body/Ramp",
                points=points,
                triangles=triangles,
                materialIndices=[0, 0, 0, 0, 0, 0, 1, 1],
            )
        ],
    )
    validate_spec(spec)
    return spec


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    parser.add_argument("--width", type=float, default=2)
    parser.add_argument("--height", type=float, default=1)
    parser.add_argument("--depth", type=float, default=0.6)
    args = parser.parse_args()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as stream:
        json.dump(wedge(args.width, args.height, args.depth), stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
