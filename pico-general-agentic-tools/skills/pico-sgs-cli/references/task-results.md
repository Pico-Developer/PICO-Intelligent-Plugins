# Task query and download commands

Use the catalog-selected `<sgs-command>` and preserve the task's original region and type.
CN supports both `3d` and `image`. ROW and US do not provide the managed SGS CLI;
stop all ROW and US queries and downloads without switching region.

The maintained query, polling, download, overwrite and delivery contract is in
[execution-and-results.md](execution-and-results.md). Read its Task identity and matching
Query and monitor or Download artifacts sections before executing. After download, read the
matching image or 3D inspection and delivery sections.

A failed query or download does not authorize generation again. Preserve the existing task ID;
never switch region or probe another type to recover it.
