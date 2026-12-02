"""Export MeshSpec v1 into a real USD Mesh, USDZ and static GLB."""

import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile

from mesh_spec import MeshError, bounds, identifier, require, validate_spec


def write_glb(spec, target):
    doc = dict(
        asset={"version": "2.0", "generator": "pico-openusd-mesh/1"},
        scene=0,
        scenes=[{"nodes": [0]}],
        nodes=[{"name": spec["name"], "children": [1]}, {"name": "Geometry", "children": []}],
        meshes=[],
        materials=[],
        accessors=[],
        bufferViews=[],
        buffers=[],
    )
    for material in spec["materials"]:
        doc["materials"].append(
            dict(
                name=material["name"],
                pbrMetallicRoughness=dict(
                    baseColorFactor=material["baseColor"] + [1],
                    metallicFactor=material["metallic"],
                    roughnessFactor=material["roughness"],
                ),
                doubleSided=False,
            )
        )
    data = bytearray()

    def accessor(rows, size, integer=False, position=False):
        while len(data) % 4:
            data.append(0)
        offset = len(data)
        for row in rows:
            data.extend(struct.pack("<" + ("I" if integer else "f") * size, *row))
        view = len(doc["bufferViews"])
        doc["bufferViews"].append(
            dict(
                buffer=0,
                byteOffset=offset,
                byteLength=len(data) - offset,
                target=34963 if integer else 34962,
            )
        )
        result = dict(
            bufferView=view,
            componentType=5125 if integer else 5126,
            count=len(rows),
            type={1: "SCALAR", 2: "VEC2", 3: "VEC3"}[size],
        )
        if position:
            result["min"], result["max"] = bounds(rows)
        doc["accessors"].append(result)
        return len(doc["accessors"]) - 1

    nodes = {"": 1}
    for mesh in spec["meshes"]:
        points, normals, uvs = [], [], []
        for face, tri in enumerate(mesh["triangles"]):
            for i in tri:
                points.append(mesh["points"][i])
                normals.append(
                    mesh["normals"][i] if mesh["normals"] is not None else mesh["faceNormals"][face]
                )
                if mesh["uvs"] is not None:
                    uvs.append(mesh["uvs"][i])
        # Retain unreferenced source points as unindexed GLB vertices so the
        # point data and bounds survive without imposing a modeling rule.
        referenced = {i for tri in mesh["triangles"] for i in tri}
        for i, point in enumerate(mesh["points"]):
            if i not in referenced:
                points.append(point)
                normals.append(
                    mesh["normals"][i] if mesh["normals"] is not None else [0.0, 1.0, 0.0]
                )
                if mesh["uvs"] is not None:
                    uvs.append(mesh["uvs"][i])
        attributes = dict(POSITION=accessor(points, 3, position=True), NORMAL=accessor(normals, 3))
        if uvs:
            attributes["TEXCOORD_0"] = accessor(uvs, 2)
        primitives = []
        for material in sorted(set(mesh["materialIndices"])):
            indices = [
                [face * 3 + corner]
                for face, m in enumerate(mesh["materialIndices"])
                if m == material
                for corner in range(3)
            ]
            primitives.append(
                dict(
                    attributes=attributes,
                    indices=accessor(indices, 1, integer=True),
                    material=material,
                    mode=4,
                )
            )
        mesh_index = len(doc["meshes"])
        doc["meshes"].append(dict(name=mesh["path"].split("/")[-1], primitives=primitives))
        parent = ""
        for part in mesh["path"].split("/"):
            path = parent + "/" + part if parent else part
            if path not in nodes:
                nodes[path] = len(doc["nodes"])
                doc["nodes"].append(dict(name=part, children=[]))
                doc["nodes"][nodes[parent]]["children"].append(nodes[path])
            parent = path
        leaf = doc["nodes"][nodes[parent]]
        leaf["mesh"] = mesh_index
        leaf.pop("children")
    doc["buffers"] = [{"byteLength": len(data)}]
    encoded = json.dumps(doc, separators=(",", ":"), allow_nan=False).encode("utf-8")
    encoded += b" " * (-len(encoded) % 4)
    data.extend(b"\x00" * (-len(data) % 4))
    target.write_bytes(
        struct.pack("<III", 0x46546C67, 2, 28 + len(encoded) + len(data))
        + struct.pack("<II", len(encoded), 0x4E4F534A)
        + encoded
        + struct.pack("<II", len(data), 0x004E4942)
        + data
    )


def write_usd(spec, target, package):
    from pxr import Gf, Sdf, Usd, UsdGeom, UsdShade, UsdUtils

    stage = Usd.Stage.CreateNew(str(target))
    root = "/" + spec["name"]
    stage.SetDefaultPrim(UsdGeom.Xform.Define(stage, root).GetPrim())
    UsdGeom.SetStageUpAxis(stage, UsdGeom.Tokens.y)
    UsdGeom.SetStageMetersPerUnit(stage, 1.0)
    UsdGeom.Xform.Define(stage, root + "/Geometry")
    UsdGeom.Scope.Define(stage, root + "/Looks")
    materials = []
    for m in spec["materials"]:
        material = UsdShade.Material.Define(stage, root + "/Looks/" + m["name"])
        shader = UsdShade.Shader.Define(stage, material.GetPath().AppendChild("Surface"))
        shader.CreateIdAttr("UsdPreviewSurface")
        shader.CreateInput("diffuseColor", Sdf.ValueTypeNames.Color3f).Set(
            Gf.Vec3f(*m["baseColor"])
        )
        shader.CreateInput("roughness", Sdf.ValueTypeNames.Float).Set(m["roughness"])
        shader.CreateInput("metallic", Sdf.ValueTypeNames.Float).Set(m["metallic"])
        shader.CreateOutput("surface", Sdf.ValueTypeNames.Token)
        material.CreateSurfaceOutput().ConnectToSource(shader.ConnectableAPI(), "surface")
        materials.append(material)
    for mesh in spec["meshes"]:
        parts = mesh["path"].split("/")
        path = root + "/Geometry"
        for part in parts[:-1]:
            path += "/" + part
            UsdGeom.Xform.Define(stage, path)
        usd = UsdGeom.Mesh.Define(stage, path + "/" + parts[-1])
        usd.CreatePointsAttr(mesh["points"])
        usd.CreateFaceVertexCountsAttr([3] * len(mesh["triangles"]))
        usd.CreateFaceVertexIndicesAttr([i for t in mesh["triangles"] for i in t])
        usd.CreateSubdivisionSchemeAttr(UsdGeom.Tokens.none)
        usd.CreateOrientationAttr(UsdGeom.Tokens.rightHanded)
        usd.CreateDoubleSidedAttr(False)
        usd.CreateExtentAttr(bounds(mesh["points"]))
        normals = mesh["normals"]
        if normals is None:
            normals = [n for n in mesh["faceNormals"] for _ in range(3)]
        usd.CreateNormalsAttr(normals)
        usd.SetNormalsInterpolation(
            UsdGeom.Tokens.vertex if mesh["normals"] is not None else UsdGeom.Tokens.faceVarying
        )
        if mesh["uvs"] is not None:
            UsdGeom.PrimvarsAPI(usd).CreatePrimvar(
                "st", Sdf.ValueTypeNames.TexCoord2fArray, UsdGeom.Tokens.vertex
            ).Set(mesh["uvs"])
        binding = UsdShade.MaterialBindingAPI.Apply(usd.GetPrim())
        for material in sorted(set(mesh["materialIndices"])):
            faces = [i for i, m in enumerate(mesh["materialIndices"]) if m == material]
            subset = binding.CreateMaterialBindSubset("Material_" + str(material), faces)
            UsdShade.MaterialBindingAPI.Apply(subset.GetPrim()).Bind(materials[material])
        binding.SetMaterialBindSubsetsFamilyType(UsdGeom.Tokens.partition)
    stage.GetRootLayer().Save()
    # Release the writer before packaging; reopening is a required success check.
    stage = None
    require(
        UsdUtils.CreateNewUsdzPackage(Sdf.AssetPath(str(target)), str(package)),
        "USDZ packaging failed",
    )
    for artifact in (target, package):
        reopened = Usd.Stage.Open(str(artifact))
        require(
            bool(reopened) and bool(reopened.GetDefaultPrim()), f"Cannot reopen {artifact.name}"
        )
        require(
            UsdGeom.GetStageUpAxis(reopened) == UsdGeom.Tokens.y
            and UsdGeom.GetStageMetersPerUnit(reopened) == 1,
            "USD coordinate metadata mismatch",
        )
        actual = [p for p in reopened.Traverse() if p.IsA(UsdGeom.Mesh)]
        require(len(actual) == len(spec["meshes"]), "USD mesh count mismatch")
        for expected in spec["meshes"]:
            mesh = UsdGeom.Mesh.Get(reopened, root + "/Geometry/" + expected["path"])
            require(
                [list(v) for v in mesh.GetPointsAttr().Get()] == expected["points"],
                "USD points mismatch",
            )
            require(
                list(mesh.GetFaceVertexIndicesAttr().Get())
                == [i for t in expected["triangles"] for i in t],
                "USD topology mismatch",
            )


def export(spec_path, output_dir, name="asset"):
    require(identifier(name), "Output name must be an identifier")
    raw = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    spec = validate_spec(raw)
    output = Path(output_dir).expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    targets = [output / (name + suffix) for suffix in (".usd", ".usdz", ".glb", ".receipt.json")]
    # Build the candidate before replacing outputs. Revision ownership and
    # concurrent writers belong to the caller, not this serializer.
    with tempfile.TemporaryDirectory(prefix=".mesh-", dir=output) as folder:
        temp = Path(folder)
        write_usd(spec, temp / targets[0].name, temp / targets[1].name)
        write_glb(spec, temp / targets[2].name)
        files = []
        for target, fmt in zip(targets[:3], ("usd", "usdz", "glb")):
            data = (temp / target.name).read_bytes()
            files.append(
                dict(
                    format=fmt,
                    path=str(target),
                    sha256=hashlib.sha256(data).hexdigest(),
                    sizeBytes=len(data),
                )
            )
        receipt = dict(
            ready=True,
            schemaVersion=1,
            meshSpecSha256=spec["meshSpecSha256"],
            boundsMeters=spec["boundsMeters"],
            triangleCount=sum(len(m["triangles"]) for m in spec["meshes"]),
            files=files,
        )
        (temp / targets[3].name).write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
        targets[3].unlink(missing_ok=True)
        for target in targets:
            (temp / target.name).replace(target)
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--name", default="asset")
    args = parser.parse_args()
    try:
        result = export(args.spec, args.output_dir, args.name)
    except ImportError as error:
        result = dict(
            ready=False,
            errorCode="ENV_NOT_READY",
            message=str(error),
            remediation="Run prepare_env.py and use its interpreterPath to run this helper.",
        )
    except (MeshError, ValueError, OSError) as error:
        result = dict(ready=False, errorCode="MESH_EXPORT_FAILED", message=str(error))
    except Exception as error:
        # pxr may raise Tf.ErrorException; report without claiming a ready asset.
        result = dict(ready=False, errorCode="USD_EXPORT_FAILED", message=str(error))
    print(json.dumps(result))
    return 0 if result["ready"] else 1


if __name__ == "__main__":
    sys.exit(main())
