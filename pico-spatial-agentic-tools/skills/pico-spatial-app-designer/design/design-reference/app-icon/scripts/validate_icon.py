#!/usr/bin/env python3
"""Read-only checks for a PICO icon artwork directory and its presentation preview.

Requires Python 3.9+ and Pillow. Exit 0: automatic checks pass; 1: hard failure;
2: file checks pass but a compatible ICC needs full color characterization review.
Visual quality, actual color conversion, and portal/device review remain manual.
"""

import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageCms


SIZE = 1024
MAX_BYTES = 4_000_000
REQUIRED = ("icon_bg.png", "icon_fg2.png")
ORDER = (*REQUIRED, "icon_fg3.png")
PREVIEW = "icon_preview.png"
EDGE_BAND = 1
P3_REFERENCE = Path(__file__).resolve().parents[1] / "references" / "color-reference.png"


def nonzero_count(channel):
    histogram = channel.histogram()
    return sum(histogram[1:])


def circle_mask(radius=SIZE / 2):
    # Pixel centers; integer arithmetic avoids floating point boundary drift.
    offsets = [(2 * coordinate + 1 - SIZE) ** 2 for coordinate in range(SIZE)]
    return Image.frombytes(
        "L",
        (SIZE, SIZE),
        bytes(255 if dx + dy <= (2 * radius) ** 2 else 0 for dy in offsets for dx in offsets),
    )


def color_evidence(info):
    """Record actual PNG encoding; never infer gamut from a profile label alone."""
    embedded = info.get("icc_profile")
    srgb = info.get("srgb")
    if embedded:
        try:
            profile = ImageCms.ImageCmsProfile(io.BytesIO(embedded))
            space = profile.profile.xcolor_space.strip()
            if space != "RGB":
                return {"status": "fail", "reason": "Embedded ICC is not an RGB profile"}
            if srgb is not None:
                return {"status": "fail", "reason": "Display P3 ICC conflicts with an sRGB chunk"}
            with Image.open(P3_REFERENCE) as reference_image:
                reference_bytes = reference_image.info["icc_profile"]
            reference = ImageCms.ImageCmsProfile(io.BytesIO(reference_bytes))
            # Check measured, D50-adapted colorants rather than trusting an ICC name.
            attributes = ("red_colorant", "green_colorant", "blue_colorant", "media_white_point")
            for attribute in attributes:
                measured = getattr(profile.profile, attribute)
                expected = getattr(reference.profile, attribute)
                if measured is None:
                    return {
                        "status": "review",
                        "kind": "icc",
                        "description": ImageCms.getProfileDescription(profile).strip(),
                        "profile_sha256": hashlib.sha256(embedded).hexdigest(),
                        "reason": "ICC has no matrix colorants; verify full Display P3 characterization",
                    }
                if any(abs(a - b) > 0.001 for a, b in zip(measured[0], expected[0])):
                    return {
                        "status": "fail",
                        "reason": "ICC characterization does not match Display P3",
                    }
            exact = embedded == reference_bytes
            return {
                "status": "pass" if exact else "review",
                "kind": "icc",
                "description": ImageCms.getProfileDescription(profile).strip(),
                "profile_sha256": hashlib.sha256(embedded).hexdigest(),
                "reason": (
                    "Matches bundled Display P3 ICC; actual pixel conversion remains a manual check"
                    if exact
                    else "P3 matrix colorants match; verify transfer curves and full ICC characterization"
                ),
            }
        except Exception as error:
            return {"status": "fail", "reason": "Unreadable embedded ICC: " + str(error)}
    return {
        "status": "fail",
        "reason": "Display P3 requires an embedded ICC profile; sRGB-only or unprofiled PNG is not accepted",
    }


def validate(submission):
    submission = Path(submission)
    report = {
        "scope": "Automatic file checks only; not portal approval or complete visual validation",
        "submission_directory": str(submission.resolve()),
        "circle_sampling": "pixel-center radial distance from (512,512); radius 512",
        "circle_edge_band_px": EDGE_BAND,
        "byte_limit": MAX_BYTES,
        "file_checks": "fail",
        "color_checks": "pending",
        "errors": [],
        "files": [],
        "manual_review": {
            "actual_color_space_and_conversion": {"status": "pending", "evidence": []},
            "alignment_edges_and_layer_roles": {"status": "pending", "evidence": []},
            "visual_style_and_grid_at_1024": {"status": "pending", "evidence": []},
        },
        "device_hover": "not_checked",
        "portal_approval": "not_checked",
    }
    errors = report["errors"]
    if not submission.is_dir():
        errors.append("Submission directory does not exist")
        report["color_checks"] = "not_checked"
        return report, 1

    entries = {entry.name for entry in submission.iterdir()}
    for name in (*REQUIRED, PREVIEW):
        if name not in entries:
            errors.append("Missing required file: " + name)
    for name in sorted(entries - {*ORDER, PREVIEW}):
        errors.append("Unexpected submission entry: " + name)

    core_mask = circle_mask(SIZE / 2 - EDGE_BAND)
    exterior_mask = ImageChops.invert(circle_mask(SIZE / 2 + EDGE_BAND))
    edge_mask = ImageChops.subtract(circle_mask(SIZE / 2 + EDGE_BAND), core_mask)
    decoded_hashes = {}
    color_signatures = set()
    needs_color_review = False
    colors_failed = False

    for name in ORDER:
        path = submission / name
        if name not in entries:
            continue
        item = {"filename": name, "errors": []}
        report["files"].append(item)
        issues = item["errors"]
        if not path.is_file():
            issues.append("Expected a PNG file, found a non-file entry")
            errors.extend(name + ": " + issue for issue in issues)
            continue
        try:
            raw = path.read_bytes()
            item["bytes"] = len(raw)
            item["sha256"] = hashlib.sha256(raw).hexdigest()
            if len(raw) > MAX_BYTES:
                issues.append("Exceeds 4,000,000-byte local limit")
            with Image.open(io.BytesIO(raw)) as im:
                im.load()
                item["encoding"] = im.format
                item["size"] = list(im.size)
                item["mode"] = im.mode
                if im.format != "PNG":
                    issues.append("Actual encoding is not PNG")
                if getattr(im, "n_frames", 1) != 1:
                    issues.append("Expected a static, single-frame PNG")
                if im.size != (SIZE, SIZE):
                    issues.append("Dimensions must be exactly 1024 x 1024")
                color = color_evidence(im.info)
                item["color_evidence"] = color
                if color["status"] == "fail":
                    colors_failed = True
                    issues.append(color["reason"])
                else:
                    needs_color_review |= color["status"] == "review"
                    color_signatures.add("icc:" + color["profile_sha256"])

                rgba = im.convert("RGBA")
                if rgba.size == (SIZE, SIZE):
                    alpha = rgba.getchannel("A")
                    outside = nonzero_count(ImageChops.multiply(alpha, exterior_mask))
                    item["beyond_circle_edge_band_nonzero_alpha_pixels"] = outside
                    if outside:
                        issues.append("Nonzero alpha beyond the circular antialiasing band")
                    if name == "icon_bg.png":
                        missing = nonzero_count(
                            ImageChops.multiply(ImageChops.invert(alpha), core_mask)
                        )
                        item["background_core_nonopaque_pixels"] = missing
                        if missing:
                            issues.append(
                                "Background contains transparent or semitransparent pixels in its opaque core"
                            )
                        partial = alpha.point(lambda value: 255 if 0 < value < 255 else 0)
                        edge_partial = nonzero_count(ImageChops.multiply(partial, edge_mask))
                        item["background_edge_semitransparent_pixels"] = edge_partial
                        if not edge_partial:
                            issues.append(
                                "Background circle has no coverage-antialiased contour pixels"
                            )
                    elif alpha.getbbox() is None:
                        issues.append(
                            "Foreground is fully transparent; omit an unused optional third layer"
                        )
                    item["semitransparent_pixels"] = sum(alpha.histogram()[1:255])
                    digest = hashlib.sha256(rgba.tobytes()).hexdigest()
                    if digest in decoded_hashes:
                        issues.append("Decoded layer duplicates " + decoded_hashes[digest])
                    decoded_hashes[digest] = name
        except Exception as error:
            issues.append("Cannot decode/check image: " + str(error))
        errors.extend(name + ": " + issue for issue in issues)

    # Preserve the existing Designer handoff: preview and layers share one directory.
    if not errors:
        try:
            composite = None
            layer_encoding = None
            for name in ORDER:
                if name not in entries:
                    continue
                with Image.open(submission / name) as layer:
                    encoding = (layer.info.get("icc_profile"), layer.info.get("srgb"))
                    if layer_encoding is None:
                        layer_encoding = encoding
                    rgba = layer.convert("RGBA")
                    composite = (
                        rgba if composite is None else Image.alpha_composite(composite, rgba)
                    )
            with Image.open(submission / PREVIEW) as preview:
                if preview.format != "PNG" or getattr(preview, "n_frames", 1) != 1:
                    errors.append(PREVIEW + ": Expected a static PNG")
                if preview.size != (SIZE, SIZE):
                    errors.append(PREVIEW + ": Dimensions must be exactly 1024 x 1024")
                elif preview.convert("RGBA").tobytes() != composite.tobytes():
                    errors.append(PREVIEW + ": Does not equal the ordered layer composition")
                if (preview.info.get("icc_profile"), preview.info.get("srgb")) != layer_encoding:
                    errors.append(PREVIEW + ": Color encoding differs from the background layer")
            report["preview_checks"] = "fail" if errors else "pass"
        except Exception as error:
            errors.append(PREVIEW + ": Cannot decode/check preview: " + str(error))
            report["preview_checks"] = "fail"
    else:
        report["preview_checks"] = "not_checked"

    report["color_encoding_consistent"] = len(color_signatures) == 1
    if len(color_signatures) > 1:
        colors_failed = True
        errors.append("Layers must share one consistent embedded Display P3 ICC profile")
    if colors_failed:
        report["color_checks"] = "fail"
    elif needs_color_review:
        report["color_checks"] = "review"
    elif len(color_signatures) == 1:
        report["color_checks"] = "display_p3_encoding_passed"
    else:
        report["color_checks"] = "not_checked"

    report["file_checks"] = "fail" if errors else "pass"
    if errors:
        return report, 1
    return report, 2 if needs_color_review else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("submission", type=Path)
    parser.add_argument(
        "--report", type=Path, help="JSON output path outside the submission directory"
    )
    args = parser.parse_args()
    if args.report and args.report.resolve().is_relative_to(args.submission.resolve()):
        parser.error("Save the report outside submission/ to keep submission entries canonical")
    report, code = validate(args.submission)
    payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(payload, encoding="utf-8")
    print(payload, end="")
    raise SystemExit(code)


if __name__ == "__main__":
    main()
