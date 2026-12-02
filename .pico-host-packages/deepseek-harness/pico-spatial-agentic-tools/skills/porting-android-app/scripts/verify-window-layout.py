#!/usr/bin/env python3
"""Check observed window footprints; does not capture or reposition windows."""

import argparse
import json
import math
from pathlib import Path


EPSILON = 1e-9
COMFORT_FOV_DEG = (65, 40)


def number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Geometry values must be finite numbers")
    try:
        converted = float(value)
    except OverflowError as error:
        raise ValueError("Geometry values must be representable finite numbers") from error
    if not math.isfinite(converted):
        raise ValueError("Geometry values must be finite numbers")
    return converted


def cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def signed_area(points):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1])) / 2


def polygon(value):
    if not isinstance(value, list) or len(value) != 4:
        raise ValueError("Every window/region needs four full, ordered projected corners")
    points = []
    for point in value:
        if not isinstance(point, list) or len(point) != 2:
            raise ValueError("Every corner must contain two normalized viewport coordinates")
        points.append(tuple(number(coordinate) for coordinate in point))
    if signed_area(points) < 0:
        points.reverse()
    if any(cross(points[i], points[(i + 1) % 4], points[(i + 2) % 4]) <= EPSILON for i in range(4)):
        raise ValueError("Corners must form a nondegenerate convex quadrilateral")
    return points


def intersection_area(subject, clip):
    """Clip convex projected polygons, avoiding bounding-rectangle false overlaps."""
    result = list(subject)
    for a, b in zip(clip, clip[1:] + clip[:1]):
        incoming, result = result, []
        if not incoming:
            return 0.0
        previous = incoming[-1]
        previous_distance = cross(a, b, previous)
        for current in incoming:
            distance = cross(a, b, current)
            if (distance >= -EPSILON) != (previous_distance >= -EPSILON):
                fraction = previous_distance / (previous_distance - distance)
                result.append(
                    tuple(previous[i] + fraction * (current[i] - previous[i]) for i in (0, 1))
                )
            if distance >= -EPSILON:
                result.append(current)
            previous, previous_distance = current, distance
    return abs(signed_area(result)) if len(result) >= 3 else 0.0


def contained(subject, container):
    return all(
        cross(a, b, point) >= -EPSILON
        for point in subject
        for a, b in zip(container, container[1:] + container[:1])
    )


def evaluate(payload, input_root):
    if not isinstance(payload, dict):
        raise ValueError("Layout input must be an object")
    if payload.get("coordinate_space") != "normalized-viewport":
        raise ValueError("Use one capture's normalized-viewport coordinate space")
    capture_id = payload.get("capture_id")
    if not isinstance(capture_id, str) or not capture_id.strip():
        raise ValueError("A capture_id is required")
    evidence = payload.get("evidence_file")
    if (
        not isinstance(evidence, str)
        or not evidence.strip()
        or not (input_root / evidence).is_file()
        or (input_root / evidence).stat().st_size == 0
    ):
        raise ValueError("An existing runtime observation or capture evidence_file is required")
    fov = payload.get("projection_fov_deg")
    if not isinstance(fov, list) or len(fov) != 2:
        raise ValueError("Provide the actual capture's horizontal and vertical projection_fov_deg")
    fov = [number(value) for value in fov]
    if any(value <= 0 or value >= 180 for value in fov):
        raise ValueError("Projection FOV must be between 0 and 180 degrees")
    projection_tangents = [math.tan(math.radians(actual) / 2) for actual in fov]
    if any(tangent <= 0 for tangent in projection_tangents):
        raise ValueError("Projection FOV is too small to represent")
    half_extents = [
        0.5 * math.tan(math.radians(min(comfort, actual)) / 2) / tangent
        for comfort, actual, tangent in zip(COMFORT_FOV_DEG, fov, projection_tangents)
    ]
    safe_bounds = [
        0.5 - half_extents[0],
        0.5 - half_extents[1],
        0.5 + half_extents[0],
        0.5 + half_extents[1],
    ]
    layout = payload.get("layout")
    if layout not in {"grid", "cascade"}:
        raise ValueError("Select grid or cascade layout policy")
    windows = payload.get("windows")
    if not isinstance(windows, list) or not windows:
        raise ValueError("Observe every active window; an empty window list cannot pass")
    expected = payload.get("expected_window_ids")
    if (
        not isinstance(expected, list)
        or not expected
        or any(not isinstance(identity, str) or not identity.strip() for identity in expected)
        or len(set(expected)) != len(expected)
    ):
        raise ValueError(
            "Provide the complete, unique expected_window_ids from the active-window registry"
        )
    footprints, identifiers, orders, regions = [], [], [], []
    for item in windows:
        if (
            not isinstance(item, dict)
            or not isinstance(item.get("id"), str)
            or not item["id"].strip()
        ):
            raise ValueError("Every window needs a nonempty id")
        if item["id"] in identifiers:
            raise ValueError("Window identities must be unique")
        identifiers.append(item["id"])
        footprints.append(polygon(item.get("corners")))
        if layout == "cascade":
            order = item.get("z_order")
            if isinstance(order, bool) or not isinstance(order, int) or order in orders:
                raise ValueError("Cascade needs the observed, unique z_order of every window")
            orders.append(order)
            protected = item.get("protected_regions")
            if not isinstance(protected, dict) or not {"title", "close", "content"}.issubset(
                protected
            ):
                raise ValueError(
                    "Cascade needs protected title, close and essential content regions"
                )
            regions.append({name: polygon(value) for name, value in protected.items()})
            if any(not contained(region, footprints[-1]) for region in regions[-1].values()):
                raise ValueError("Protected regions must be inside their owning window")
    if set(identifiers) != set(expected):
        raise ValueError("Observed window ids must exactly match expected_window_ids")
    budget = number(payload.get("max_occlusion_ratio")) if layout == "cascade" else 0
    if budget < 0 or budget >= 1:
        raise ValueError("Cascade max_occlusion_ratio must be an explicit budget in [0, 1)")

    failures, occlusion = [], {}
    boundary_checks: list[tuple[str, list[float]]] = [
        ("outside-viewport", [0, 0, 1, 1]),
        ("outside-comfort", safe_bounds),
    ]
    for identity, points in zip(identifiers, footprints):
        for rule, bounds in boundary_checks:
            if any(
                x < bounds[0] - EPSILON
                or x > bounds[2] + EPSILON
                or y < bounds[1] - EPSILON
                or y > bounds[3] + EPSILON
                for x, y in points
            ):
                failures.append({"rule": rule, "window": identity})
    for index, points in enumerate(footprints):
        occluded_area = 0.0
        for other_index, other in enumerate(footprints):
            if other_index == index:
                continue
            overlap = intersection_area(points, other)
            if overlap <= EPSILON:
                continue
            if layout == "grid" and other_index > index:
                failures.append(
                    {
                        "rule": "window-overlap",
                        "windows": [identifiers[index], identifiers[other_index]],
                    }
                )
            if layout == "cascade" and orders[other_index] > orders[index]:
                occluded_area += overlap
                for name, region in regions[index].items():
                    if intersection_area(region, other) > EPSILON:
                        failures.append(
                            {
                                "rule": "protected-region-occluded",
                                "window": identifiers[index],
                                "region": name,
                                "occluder": identifiers[other_index],
                            }
                        )
        if layout == "cascade":
            # Summation is a conservative upper bound when foreground footprints overlap.
            ratio = min(1.0, occluded_area / signed_area(points))
            occlusion[identifiers[index]] = ratio
            if ratio > budget + EPSILON:
                failures.append(
                    {
                        "rule": "occlusion-budget-exceeded",
                        "window": identifiers[index],
                        "ratio_upper_bound": ratio,
                        "budget": budget,
                    }
                )
    return {
        "schema_version": 1,
        "passed": not failures,
        "capture_id": capture_id,
        "layout": layout,
        "safe_bounds": safe_bounds,
        "window_count": len(windows),
        "occlusion_ratio_upper_bounds": occlusion,
        "failures": failures,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        result = evaluate(payload, args.input.parent)
    except (OSError, ValueError, TypeError) as error:
        result = {
            "schema_version": 1,
            "passed": False,
            "failures": [{"rule": "invalid-observation", "detail": str(error)}],
        }
    rendered = json.dumps(result, indent=2, allow_nan=False) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
