"""MeshSpec v1 validation and shared float32 geometry. Standard library only."""

import hashlib
import json
import math
import re
import struct


class MeshError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise MeshError(message)


def object_value(value, label):
    require(isinstance(value, dict), f"{label} must be an object")


def identifier(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", value)


def number(value):
    require(type(value) in (int, float), "Expected a finite number")
    try:
        result = struct.unpack("<f", struct.pack("<f", value))[0]
    except (OverflowError, struct.error):
        raise MeshError("Number is outside float32 range") from None
    require(math.isfinite(result), "Expected a finite float32 number")
    return result


def vector(value, size):
    require(isinstance(value, list) and len(value) == size, f"Expected a vector of length {size}")
    return [number(v) for v in value]


def index(value, limit):
    require(type(value) is int and 0 <= value < limit, f"Index {value!r} outside [0,{limit})")
    return value


def normal(a, b, c):
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    cross = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
    length = math.hypot(*cross)
    # Zero-area faces serialize normally; their undefined normal needs a finite,
    # unit fallback for GLB. This does not change or reject the topology.
    if length == 0:
        return [0.0, 1.0, 0.0]
    return [number(x / length) for x in cross]


def bounds(points):
    return [
        [min(p[i] for p in points) for i in range(3)],
        [max(p[i] for p in points) for i in range(3)],
    ]


def validate_spec(raw):
    object_value(raw, "MeshSpec")
    require(
        type(raw.get("schemaVersion")) is int and raw["schemaVersion"] == 1,
        "Expected schemaVersion=1",
    )
    name = raw.get("name", "Asset")
    require(identifier(name), "Invalid asset name")
    materials = raw.get("materials", [{"name": "Default"}])
    require(isinstance(materials, list) and materials, "Expected nonempty materials")
    clean_materials = []
    names = set()
    for m in materials:
        object_value(m, "material")
        require(
            identifier(m.get("name")) and m["name"] not in names,
            "Invalid or duplicate material name",
        )
        names.add(m["name"])
        color = vector(m.get("baseColor", [0.8, 0.8, 0.8]), 3)
        roughness, metallic = number(m.get("roughness", 0.5)), number(m.get("metallic", 0))
        require(
            all(0 <= v <= 1 for v in color + [roughness, metallic]),
            "Material factors must be in [0,1]",
        )
        clean_materials.append(
            dict(name=m["name"], baseColor=color, roughness=roughness, metallic=metallic)
        )
    meshes = raw.get("meshes")
    require(isinstance(meshes, list) and meshes, "Expected nonempty meshes")
    clean_meshes, paths = [], set()
    for mesh in meshes:
        object_value(mesh, "mesh")
        path = mesh.get("path")
        require(
            isinstance(path, str) and all(identifier(p) for p in path.split("/")),
            "Invalid mesh path",
        )
        require(path not in paths, "Duplicate mesh path")
        paths.add(path)
        require(isinstance(mesh.get("points"), list) and mesh["points"], "Expected nonempty points")
        points = [vector(p, 3) for p in mesh["points"]]
        require(
            isinstance(mesh.get("triangles"), list) and mesh["triangles"],
            "Expected nonempty triangles",
        )
        triangles, face_normals = [], []
        for tri in mesh["triangles"]:
            require(isinstance(tri, list) and len(tri) == 3, "Only triangles are supported")
            tri = [index(i, len(points)) for i in tri]
            face_normals.append(normal(*(points[i] for i in tri)))
            triangles.append(tri)
        normals = None
        if "normals" in mesh:
            require(
                isinstance(mesh["normals"], list) and len(mesh["normals"]) == len(points),
                "Normals must match point count",
            )
            normals = [vector(n, 3) for n in mesh["normals"]]
            for n in normals:
                length = math.hypot(*n)
                n[:] = [number(v / length) for v in n] if length else [0.0, 1.0, 0.0]
        uvs = None
        if "uvs" in mesh:
            require(
                isinstance(mesh["uvs"], list) and len(mesh["uvs"]) == len(points),
                "UVs must match point count",
            )
            uvs = [vector(uv, 2) for uv in mesh["uvs"]]
        mi = mesh.get("materialIndices", [0] * len(triangles))
        require(
            isinstance(mi, list) and len(mi) == len(triangles),
            "Material indices must match triangle count",
        )
        mi = [index(i, len(materials)) for i in mi]
        clean_meshes.append(
            dict(
                path=path,
                points=points,
                triangles=triangles,
                normals=normals,
                faceNormals=face_normals,
                uvs=uvs,
                materialIndices=mi,
            )
        )
    for path in paths:
        parts = path.split("/")
        require(
            not any("/".join(parts[:i]) in paths for i in range(1, len(parts))),
            "A mesh cannot be another mesh's ancestor",
        )
    canonical = json.dumps(raw, sort_keys=True, separators=(",", ":"), allow_nan=False).encode(
        "utf-8"
    )
    return dict(
        name=name,
        materials=clean_materials,
        meshes=clean_meshes,
        meshSpecSha256=hashlib.sha256(canonical).hexdigest(),
        boundsMeters=bounds([p for m in clean_meshes for p in m["points"]]),
    )
