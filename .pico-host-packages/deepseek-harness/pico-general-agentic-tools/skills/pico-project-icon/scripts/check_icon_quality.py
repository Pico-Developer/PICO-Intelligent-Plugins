#!/usr/bin/env python3
"""Inspect launcher PNG layers and local SDF outputs without changing image files."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

try:
    from PIL import Image, ImageChops, ImageFilter
except ImportError:
    print(
        json.dumps(
            {
                "status": "FAIL",
                "errors": [
                    {
                        "code": "MISSING_PILLOW",
                        "message": (
                            "Quality checks were not executed. Stop generation or build/delivery. "
                            "Use a prepared Python environment with the Skill's requirements.txt, "
                            "or, when installation is allowed, run uv run --no-project "
                            "--managed-python --python 3.11 --with-requirements "
                            f'"{Path(__file__).resolve().parents[1] / "requirements.txt"}" '
                            f'python "{Path(__file__).resolve()}" <stage> <arguments>. '
                            "Preserve offline/no-install/no-python-download restrictions; "
                            "do not install into global Python."
                        ),
                    }
                ],
            }
        )
    )
    raise SystemExit(1)


# Current Primer local generation fits the source to 1024 square and clamps alpha at 200.
SDF_SIZE = 1024
ALPHA_CEILING = 200
EDGE_MARGIN = 2
MATERIAL_DRIFT = 0.05


def digest(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def issue(report: dict, severity: str, code: str, message: str, **context) -> None:
    report[severity].append({"code": code, "message": message, **context})


def read_png(path: str) -> tuple[Image.Image, str]:
    source = Path(path)
    with Image.open(source) as image:
        if image.format != "PNG":
            raise ValueError(f"Expected PNG bytes: {source}")
        if getattr(image, "n_frames", 1) != 1:
            raise ValueError(f"Use a static PNG, not an animated PNG: {source}")
        image.load()
        rgba = image.convert("RGBA")
    return rgba, digest(source.read_bytes())


def footprint(alpha: Image.Image) -> Image.Image:
    return alpha.point([0] + [255] * 255)


def area(mask: Image.Image) -> int:
    return mask.histogram()[255]


def alpha_stats(image: Image.Image) -> dict:
    alpha = image.getchannel("A")
    histogram = alpha.histogram()
    total = image.width * image.height
    return {
        "size": list(image.size),
        "alphaRange": list(alpha.getextrema()),
        "transparentPixels": histogram[0],
        "partialPixels": sum(histogram[1:255]),
        "opaquePixels": histogram[255],
        "transparentRatio": histogram[0] / total,
        "visibleRatio": (total - histogram[0]) / total,
        "visibleBounds": alpha.getbbox(),
        "cornerAlpha": [
            alpha.getpixel(point)
            for point in (
                (0, 0),
                (image.width - 1, 0),
                (0, image.height - 1),
                (image.width - 1, image.height - 1),
            )
        ],
    }


def normalized_alpha(image: Image.Image) -> Image.Image:
    scale = min(SDF_SIZE / image.width, SDF_SIZE / image.height)
    size = (max(1, int(image.width * scale)), max(1, int(image.height * scale)))
    scaled = image.resize(size, Image.Resampling.BICUBIC)
    canvas = Image.new("RGBA", (SDF_SIZE, SDF_SIZE))
    canvas.paste(scaled, ((SDF_SIZE - size[0]) // 2, (SDF_SIZE - size[1]) // 2))
    return canvas.getchannel("A").point(
        [min(255, round(value * 255 / ALPHA_CEILING)) for value in range(256)]
    )


def inspect_inputs(paths: list[str], report: dict) -> list[Image.Image]:
    images = []
    for index, path in enumerate(paths):
        image, sha = read_png(path)
        stats = {
            "index": index,
            "path": str(Path(path).resolve()),
            "sha256": sha,
            **alpha_stats(image),
        }
        report["inputs"].append(stats)
        images.append(image)
        if stats["visibleRatio"] == 0:
            issue(
                report,
                "errors",
                "EMPTY_LAYER",
                "A supplied layer has no visible pixels; repair or omit it.",
                index=index,
            )
        if len(paths) > 1 and index > 0 and stats["transparentPixels"] == 0:
            issue(
                report,
                "errors",
                "OPAQUE_FOREGROUND",
                "A foreground layer needs real transparent pixels outside its subject.",
                index=index,
            )
    if len({image.size for image in images}) > 1:
        issue(
            report,
            "warnings",
            "CANVAS_MISMATCH",
            "Source dimensions differ; verify aligned coordinates or re-export onto a shared canvas.",
        )
    if len(images) > 1 and all(
        image.getchannel("A").getextrema() == (255, 255) for image in images
    ):
        issue(
            report,
            "errors",
            "ALL_LAYERS_OPAQUE",
            "All layers are fully opaque; stop integration and repair the layer exports.",
        )
    return images


def compose(images: list[Image.Image], omit: int | None = None) -> Image.Image:
    result = Image.new("RGBA", images[0].size)
    for index, image in enumerate(images):
        if index != omit:
            result = Image.alpha_composite(
                result, image.resize(result.size, Image.Resampling.BICUBIC)
            )
    return result


def pixel_difference(left: Image.Image, right: Image.Image, tolerance: int = 3) -> float:
    left_alpha, right_alpha = left.getchannel("A"), right.getchannel("A")
    largest = ImageChops.difference(left_alpha, right_alpha)
    for channel in ("R", "G", "B"):
        # Hidden RGB in transparent pixels must not create a visible difference.
        left_visible = ImageChops.multiply(left.getchannel(channel), left_alpha)
        right_visible = ImageChops.multiply(right.getchannel(channel), right_alpha)
        largest = ImageChops.lighter(largest, ImageChops.difference(left_visible, right_visible))
    changed = largest.point([0 if value <= tolerance else 255 for value in range(256)])
    return area(changed) / (left.width * left.height)


def inspect_outputs(
    images: list[Image.Image], sdf_paths: list[str], fallback_path: str, report: dict
) -> None:
    if len(images) != len(sdf_paths):
        issue(
            report, "errors", "SDF_COUNT", "Provide exactly one ordered SDF for each input layer."
        )
        return
    expected_masks = [footprint(normalized_alpha(image)) for image in images]
    sdf_alpha_hashes = []
    for index, path in enumerate(sdf_paths):
        sdf, sha = read_png(path)
        alpha = sdf.getchannel("A")
        sdf_alpha_hashes.append(digest(alpha.tobytes()))
        stats = {
            "index": index,
            "path": str(Path(path).resolve()),
            "sha256": sha,
            "alphaSha256": sdf_alpha_hashes[-1],
            **alpha_stats(sdf),
        }
        report["sdfs"].append(stats)
        expected = expected_masks[index]
        if sdf.size != (SDF_SIZE, SDF_SIZE):
            issue(
                report,
                "errors",
                "SDF_SIZE",
                "Current local generation requires a 1024-square SDF.",
                index=index,
            )
            continue
        observed = footprint(alpha)
        if area(expected) > 0 and area(observed) == 0:
            issue(
                report,
                "errors",
                "EMPTY_SDF",
                "A visible source produced an entirely transparent SDF.",
                index=index,
            )
        if area(expected) < SDF_SIZE * SDF_SIZE and alpha.getextrema() == (255, 255):
            issue(
                report,
                "errors",
                "SOLID_SDF",
                "A source with an empty region produced a fully opaque square SDF.",
                index=index,
            )
        dilated = expected.filter(ImageFilter.MaxFilter(EDGE_MARGIN * 2 + 1))
        eroded = expected.filter(ImageFilter.MinFilter(EDGE_MARGIN * 2 + 1))
        outside = area(ImageChops.subtract(observed, dilated))
        missing = area(ImageChops.subtract(eroded, observed))
        drift = (outside + missing) / max(1, area(expected))
        stats.update(
            {
                "expectedBounds": expected.getbbox(),
                "coverageDrift": drift,
                "outsidePixels": outside,
                "missingPixels": missing,
            }
        )
        if drift > MATERIAL_DRIFT:
            issue(
                report,
                "warnings",
                "SDF_COVERAGE",
                "Inspect the SDF overlay: coverage differs beyond the edge margin.",
                index=index,
                ratio=drift,
            )

    for left in range(len(images)):
        for right in range(left + 1, len(images)):
            union = area(ImageChops.lighter(expected_masks[left], expected_masks[right]))
            shape_difference = area(
                ImageChops.difference(expected_masks[left], expected_masks[right])
            ) / max(1, union)
            same_sdf = sdf_alpha_hashes[left] == sdf_alpha_hashes[right]
            report["comparisons"].append(
                {
                    "layers": [left, right],
                    "shapeDifference": shape_difference,
                    "sameSdfAlpha": same_sdf,
                }
            )
            if same_sdf and shape_difference > MATERIAL_DRIFT:
                issue(
                    report,
                    "errors",
                    "IDENTICAL_SDF_DIFFERENT_SHAPES",
                    "Materially different normalized silhouettes produced identical SDF alpha pixels.",
                    layers=[left, right],
                )

    fallback, sha = read_png(fallback_path)
    expected_fallback = compose(images)
    report["fallback"] = {
        "path": str(Path(fallback_path).resolve()),
        "sha256": sha,
        **alpha_stats(fallback),
    }
    if fallback.size != expected_fallback.size:
        issue(
            report,
            "errors",
            "FALLBACK_SIZE",
            "Fallback dimensions do not match the first source layer.",
        )
        return
    difference = pixel_difference(fallback, expected_fallback)
    report["fallback"]["compositeDifference"] = difference
    if difference > MATERIAL_DRIFT:
        issue(
            report,
            "warnings",
            "FALLBACK_COMPOSITE",
            "Inspect fallback against the ordered source composite.",
            ratio=difference,
        )
    if len(images) > 1:
        for index in range(len(images)):
            contribution = pixel_difference(expected_fallback, compose(images, omit=index))
            report["inputs"][index]["compositeContribution"] = contribution
            if contribution == 0:
                issue(
                    report,
                    "warnings",
                    "LAYER_NOT_VISIBLE_IN_COMPOSITE",
                    "This layer has no detectable contribution in the composite; verify the intended visibility.",
                    index=index,
                )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("inputs", "outputs"))
    parser.add_argument(
        "--image", action="append", required=True, help="Repeat in background-to-foreground order"
    )
    parser.add_argument(
        "--sdf", action="append", default=[], help="Repeat in the matching input-index order"
    )
    parser.add_argument("--fallback", help="Generated launcher composite")
    parser.add_argument("--output", help="Optional JSON report path")
    args = parser.parse_args()
    if args.stage == "outputs" and not args.fallback:
        parser.error("outputs requires --fallback")
    report = {
        "stage": args.stage,
        "status": "PASS",
        "inputs": [],
        "sdfs": [],
        "comparisons": [],
        "errors": [],
        "warnings": [],
        "policy": {
            "sdfSize": SDF_SIZE,
            "alphaCeiling": ALPHA_CEILING,
            "edgeMarginPixels": EDGE_MARGIN,
            "materialDrift": MATERIAL_DRIFT,
        },
    }
    try:
        images = inspect_inputs(args.image, report)
        if args.stage == "outputs":
            inspect_outputs(images, args.sdf, args.fallback, report)
    except (OSError, ValueError, Image.DecompressionBombError) as error:
        issue(report, "errors", "IMAGE_READ", str(error))
    target = Path(args.output) if args.output else None
    if target:
        for source_path in [*args.image, *args.sdf, *([args.fallback] if args.fallback else [])]:
            source = Path(source_path)
            if target.resolve() == source.resolve() or (
                target.is_file() and source.is_file() and target.samefile(source)
            ):
                issue(
                    report,
                    "errors",
                    "REPORT_OVERWRITES_IMAGE",
                    "Choose a JSON report path separate from every source/output image.",
                )
                target = None
                break
    report["status"] = "FAIL" if report["errors"] else "REVIEW" if report["warnings"] else "PASS"
    text = json.dumps(report, indent=2)
    if target:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text + "\n", encoding="utf-8")
    print(text)
    return {"PASS": 0, "FAIL": 1, "REVIEW": 2}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
