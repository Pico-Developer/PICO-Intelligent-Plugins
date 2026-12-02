# Bounded Manifest Queries

Use this flow for both legacy and current `schemaVersion: "0.1"` full sidecars.
Scene selection uses `sourcePath`; entity selection uses `path` within that scene.
Neither scene ID formatting nor the two legacy entity IDs affect these queries.

Set `M` to the sidecar. Run the examples in the same Bash session. Each successful
output is limited to 16,000 bytes; narrow or paginate a query when it exceeds that
budget. The wrapper rejects oversized output rather than printing partial JSON.

All paginated queries share `page($offset; $limit)` and return the total match count,
`offset`, `limit`, `returned`, `hasMore`, and `nextOffset` (`null` on the final page);
the combined component/material query reports `componentsReturned`/`componentsHasMore` and
`materialsReturned`/`materialsHasMore` alongside the aggregate `hasMore`/`nextOffset`.
Repeat a query with `--argjson offset <nextOffset>` until `hasMore` is `false` before
claiming a complete result.

```bash
M=/path/to/app/src/main/assets/Room.scenes.json

jq -e '.schemaVersion == "0.1" and .scope == "bundle_scenes"
  and (.scenes | type == "array" and length > 0)' "$M" >/dev/null || {
  printf '%s\n' 'Missing or incompatible scene manifest metadata.' >&2
  exit 1
}

manifest_query() {
  local filter="$1"
  shift
  local LC_ALL=C
  local output
  output="$(jq -c --arg scene "${SCENE:-}" --arg entityPath "${ENTITY_PATH:-}" "$@" '
    # BEGIN SHARED JQ DEFINITIONS
    def page($offset; $limit):
      if type != "array" then error("Paged input must be an array")
      elif ($offset | type) != "number" or ($offset != ($offset | floor)) or $offset < 0 then
        error("offset must be a non-negative integer")
      elif ($limit | type) != "number" or ($limit != ($limit | floor)) or $limit <= 0 then
        error("limit must be a positive integer")
      else
        length as $count
        | .[$offset:($offset + $limit)] as $items
        | ($items | length) as $returned
        | ($offset + $returned) as $nextIndex
        | {
            count: $count,
            offset: $offset,
            limit: $limit,
            returned: $returned,
            hasMore: ($nextIndex < $count),
            nextOffset: (if $nextIndex < $count then $nextIndex else null end),
            items: $items
          }
      end;
    def selectedScene:
      [.scenes[] | select(.sourcePath == $scene)]
      | if length == 1 then .[0] else error("Scene selection must match exactly once") end;
    def sceneEntities:
      selectedScene.entities
      | if type == "array" then . else error("Entity data unavailable") end;
    def selectedEntity:
      [sceneEntities[] | select(.path == $entityPath)]
      | if length == 1 then .[0] else error("Entity selection must match exactly once") end;
    def emptyScene($selected; $entities):
      $selected.entityCount == 0 and $selected.rootCount == 0
      and $selected.hierarchy == [] and $entities == []
      and (all($selected.warnings[]?; .code != "SCENE_METADATA_UNAVAILABLE"));
    def topLevelEntities:
      selectedScene as $selected
      | sceneEntities as $entities
      | $selected.hierarchy
      | if emptyScene($selected; $entities) then []
        elif type != "array" or length == 0 then error("Top-level hierarchy unavailable") else . end
      | . as $roots
      | if ([.[].path] | unique | length) != length then error("Duplicate top-level paths") else . end
      | [$roots[] as $root
        | [$entities[] | select(.path == $root.path)] as $matches
        | if ($matches | length) != 1 then error("Top-level entity must match exactly once")
          elif $matches[0].name != $root.name then error("Top-level name mismatch")
          else $matches[0] end];
    def verifiedManifestScope:
      selectedScene as $selected
      | sceneEntities as $entities
      | if emptyScene($selected; $entities) then
          {scene: $scene, manifestScopePath: null, rootCount: 0, empty: true}
        else topLevelEntities as $roots
          | [$roots[].parentPath] | unique
          | if length != 1 then error("Top-level parent scopes must agree") else .[0] end
          | . as $scope
          | if type != "string" or length == 0 then error("Manifest scope unavailable")
            elif ($roots | length) != $selected.rootCount then error("Top-level count mismatch")
            elif any($roots[]; .path != ($scope + "/" + .name)) then error("Top-level path mismatch")
            else {scene: $scene, manifestScopePath: $scope, rootCount: ($roots | length)}
            end
        end;
    # END SHARED JQ DEFINITIONS
    '"$filter" "$M")" || return 1
  if [ "${#output}" -gt 16000 ]; then
    printf '%s\n' 'Query output exceeds 16000 bytes; narrow or paginate it.' >&2
    return 1
  fi
  printf '%s\n' "$output"
}
```

## Inventory and Scene Selection

Read a bounded scene inventory and top-level warnings:

```bash
manifest_query '{schemaVersion, scope, detail, activeScenePath,
  sceneCount: (.scenes | length),
  warningCount: ((.warnings // []) | length),
  warningsHasMore: (((.warnings // []) | length) > 5),
  warnings: (.warnings // [])[0:5]}' || exit 1
manifest_query '.scenes | page($offset; 10)
  | {sceneCount: .count, offset, limit, returned, hasMore, nextOffset,
    scenes: [.items[] | {id, name, sourcePath, runtimeSceneKey, entityCount, rootCount}]}' \
  --argjson offset 0 || exit 1
```

Repeat with `--argjson offset <nextOffset>` while `hasMore` is `true`. Set `SCENE` to the requested
inventory `sourcePath`. Otherwise use `activeScenePath`, then the first scene only when the entry
field is absent. An invalid entry path must fail; never fall back silently.

```bash
SCENE="$(jq -er '.activeScenePath // .scenes[0].sourcePath' "$M")" || exit 1
manifest_query 'selectedScene | {id, name, sourcePath, runtimeSceneKey, entityCount, rootCount}' || exit 1
```

Structural inspection does not require a runtime key. Only before app loading, require the
delivered key or obtain a verified key from that exact older/external bundle:

```bash
SCENE_KEY="$(jq -er --arg scene "$SCENE" '
  [.scenes[] | select(.sourcePath == $scene)] |
  if length != 1 then error("Scene selection must match exactly once")
  else .[0].runtimeSceneKey |
    if type == "string" and length > 0 then . else error("Verified runtimeSceneKey required") end
  end' "$M")" || exit 1
```

## Entity and Parent Scope

Locate direct children by exact `parentPath`, or page name candidates within the selected scene:

```bash
manifest_query '[sceneEntities[] | select(.name == $name and .parentPath == $parent)
  | {name, path, parentPath, transform}]
  | {scene: $scene, count: length, matches: .[0:10]}' \
  --arg name "Door" --arg parent "Root/BuildingA" || exit 1
manifest_query '[sceneEntities[] | select(.name == $name) | {path, parentPath}]
  | page($offset; 20) | {scene: $scene} + .' \
  --arg name "Lamp" --argjson offset 0 || exit 1
```

Extract a bounded subtree with depth relative to its root (up to 40 items per page). Require a
unique root and page with `--argjson offset <nextOffset>` while `hasMore` is `true` (lower
`--argjson limit` or `--argjson maxDepth` if a page exceeds 16,000 bytes):

```bash
manifest_query 'if ($maxDepth | type) != "number" or ($maxDepth != ($maxDepth | floor)) or $maxDepth < 0 then
    error("maxDepth must be a non-negative integer")
  elif ($limit | type) != "number" or ($limit != ($limit | floor)) or $limit <= 0 or $limit > 40 then
    error("limit must be an integer between 1 and 40")
  else sceneEntities as $entities
    | [$entities[] | select(.path == $root)] as $roots
    | if ($roots | length) != 1 then error("Subtree root must match exactly once")
      else [$entities[] | select(.path == $root or (.path | startswith($root + "/")))
        | select(((.path | split("/") | length) - ($root | split("/") | length)) <= $maxDepth)
        | {path, name, type, transform}]
        | page($offset; $limit) | {scene: $scene} + .
      end
  end' --arg root "Root/Vegetation" --argjson maxDepth 3 --argjson offset 0 --argjson limit 40 || exit 1
```

Hierarchy nodes have no `parentPath`. Join each top-level hierarchy `path` to exactly one
flat entity before reading the shared parent scope. The scope need not have its own entity record:

```bash
manifest_query 'verifiedManifestScope' || exit 1
manifest_query 'topLevelEntities | page($offset; 20)
  | {scene: $scene, count, offset, limit, returned, hasMore, nextOffset,
    roots: [.items[] | {name, path, parentPath}]}' \
  --argjson offset 0 || exit 1
```

For a verified empty scene, `empty` is `true`, `manifestScopePath` is `null`, and the
root page is empty. Skip runtime scope resolution for that scene.
Collect all root pages before comparing names and `rootCount` with the runtime scope.
Use the verified `manifestScopePath` as `selectedManifestScopePath`; never substitute
`Root` or the current runtime node name. Stop on missing, duplicate or inconsistent records.

## Components, Materials and Warnings

Select exactly one flat entity. Page its exported component types and material summaries:

```bash
ENTITY_PATH=Root/BuildingA/Door
manifest_query 'selectedEntity
  | 20 as $limit
  | ((.components // []) | page($offset; $limit)) as $compPage
  | ((.resources.materials // []) | page($offset; $limit)) as $matPage
  | {scene: $scene, path, parentPath, offset: $offset, limit: $limit,
    componentsPresent: has("components"), componentCount: $compPage.count,
    componentsReturned: $compPage.returned, components: $compPage.items,
    componentsHasMore: $compPage.hasMore,
    materialsPresent: ((.resources // {}) | has("materials")), materialCount: $matPage.count,
    materialsReturned: $matPage.returned, materials: $matPage.items,
    materialsHasMore: $matPage.hasMore,
    hasMore: ($compPage.hasMore or $matPage.hasMore),
    nextOffset: ($compPage.nextOffset // $matPage.nextOffset)}' \
  --argjson offset 0 || exit 1
```

Absent fields and empty arrays preserve legacy compatibility; they do not establish absent
runtime components or materials. Summaries can also be disabled in a newer Editor.
Material item `path` is the exported bundle loading key, not an Entity path or filesystem path.
Do not reconstruct it from display names, source paths or the runtime scene key.
Keep each item's `type` with its `path`. For the `UNLIT`, `PHYSICALLY_BASED`, `SHADER_GRAPH`
and unmapped `CLOTH` cases, read the owning
[SDK material mapping](../../spatial-sdk-guideline/reference/resources-loading.md#load-materials-from-a-bundle)
before loading or casting. An exported type does not identify a material slot, and repeated paths
on multiple entities do not establish independent runtime material instances.

Read both warning levels. Entity warnings are scoped by the containing scene; `entityPath`
alone is insufficient across scenes. Global index warnings may have no entity detail:

```bash
manifest_query '(.warnings // []) | page($offset; 10)
  | {warningCount: .count, offset, limit, returned, hasMore, nextOffset, warnings: .items}' \
  --argjson offset 0 || exit 1
manifest_query 'selectedScene | .sourcePath as $sourcePath
  | ((.warnings // []) | page($offset; 10))
  | {scene: $sourcePath, warningCount: .count, offset, limit, returned, hasMore, nextOffset,
    warnings: .items}' --argjson offset 0 || exit 1
```

Material warnings can explain omitted entries, including `MATERIAL_NOT_IN_BUNDLE`,
`MATERIAL_PATH_UNAVAILABLE`, `MATERIAL_READ_FAILED` and `BUNDLE_MATERIAL_INDEX_UNAVAILABLE`.
Check all applicable warning pages before interpreting empty results.

If `jq` is unavailable, use a `node -e` reader that prints selected fields only. Keep the same
schema checks, unique scene/entity joins, page limits and byte budget. Never open a large
manifest whole with a general file reader.
