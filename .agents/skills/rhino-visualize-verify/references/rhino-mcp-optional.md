# Optional Live Rhino MCP

Use when the user explicitly asks Codex to inspect or capture a viewport in a running Rhino session. The core `.3dm` path uses `rhino3dm` plus Blender and does not depend on MCP.

## Suitable tool

`jingcheng-chen/rhinomcp` targets Rhino 8 and exposes:

- document, layer, object-attribute, and camera inspection;
- `capture_viewport` for viewport image capture;
- native Rhino command and script execution;
- optional Grasshopper control.

Source: <https://github.com/jingcheng-chen/rhinomcp>

## Requirements

- Rhino 8.20 or later running on .NET 8;
- the RhinoMCP plugin installed through Rhino Package Manager;
- `uv`/`uvx` available on the Codex host;
- one local MCP server configured for Rhino;
- `mcpstart` running in the active Rhino session.

The MCP bridge uses unauthenticated TCP loopback and exposes command/script execution inside Rhino. Keep it on `127.0.0.1`; do not expose it to a network.

## Capability statement

An installed MCP entry or open TCP port does not prove that:

- the expected document is active;
- the correct view is current;
- viewport capture succeeds;
- materials are assigned correctly;
- a final render can be written.

Verify each with actual tool output and the saved PNG.

## Two-pass white-model calibration

Single-view is the default. Capture only the view requested for the current deliverable.
Do not create Plan/Elevation/Perspective batches unless the user explicitly requests a
multi-view set. A Plan-only render needs only the Plan base; other views are not prerequisites.

For white-model captures, do not put a permanent scale rod into the generation source. Use a disposable Rhino slot and produce two PNGs from exactly the same camera:

1. **Calibration PNG**: add one temporary 1.800 m vertical rod for each distinct target ground depth. Place rods on the intended ground plane near the person positions to be checked. Record world coordinates, object IDs, layer, camera, and resolution.
2. **Clean source PNG**: remove only the temporary objects and layer, confirm object/layer counts and camera returned to their pre-capture state, then capture again without rods.

The clean PNG is the image-generation source. The calibration PNG is measurement evidence only. It must never replace the clean source or appear as the final output.

If the requested image does not add or verify people, omit the scale-rod calibration and capture only the clean source view. A scale rod is required only when human scale must be measured.

Use `assets/rhino/scripts/two_pass_scale_capture.py` through `run_python` with a `RHINO_CAPTURE_CONFIG` dictionary containing:

```text
view, width, height
calibration_png, clean_png, report_json
rods: [{x, y, z, label}, ...]
```

The script records camera metadata, writes both PNGs, removes the temporary geometry, and reports the before/after active object and layer counts. Prefer running it in a newly spawned Rhino slot loaded from the approved `.3dm`.

If `spawn_slot` is unavailable because the host blocks a new Rhino process, the user may approve the saved-document fallback below. Without that approval, stop before touching the adopted document.

## Guarded existing-slot fallback

Use only when the user approved modifying a saved document temporarily. Stop if any precondition fails.

1. Prefer an already saved, unmodified `.3dm` whose path and SHA256 match `底图清单.txt`. If MCP imported the document and `doc.Path` is unavailable, write a project-local snapshot with MCP `save_doc` to `work/rhino-capture/snapshots/<project>-<timestamp>.3dm`, then record its SHA256 and active object/layer counts.
2. Copy that source snapshot byte-for-byte to `work/rhino-capture/backups/<project>-<timestamp>.3dm`; never use overwrite-in-place as the backup.
3. Compute the backup SHA256 and require it to equal the source SHA256.
4. Run `two_pass_scale_capture.py` with `execution_mode: existing-slot`, `source_path`, `source_sha256`, `backup_path`, and `backup_sha256`. For a project-local MCP snapshot also supply `source_is_mcp_snapshot: true`, `snapshot_object_count`, and `snapshot_layer_count`. The script refuses mismatched hashes or a document whose counts changed after the snapshot.
5. Require `report.json` to show equal source hashes before and after, restored active object/layer counts, no temporary layer, and an unchanged camera.
6. Discard only the temporary document state with `close_doc` without a save path. Some Rhino MCP configurations close the slot with the document; do not call `run_command` on a pruned slot.
7. Reopen the backup as an actual file: use the host's Rhino executable with the backup path, or an equivalent native reopen that updates `doc.Path`. Wait for MCP to adopt the new slot.
8. Run `assets/rhino/scripts/verify_reopened_backup.py` with the backup path/hash, expected active object/layer counts, named view, and camera. Require `status: Pass`.
9. If reopen or verification fails, keep the backup, do not delete anything, and report the block.

Do not accept an import that leaves the temporary document active as proof of restoration. Do not continue image generation when the backup hash, reopened document, camera, or cleanup counts cannot be verified.

Recovery pattern when `close_doc` also closes the slot:

```powershell
Start-Process -FilePath $verifiedRhinoExe `
  -ArgumentList ('"' + $verifiedBackupPath + '"')
```

Then call `list_slots`, reacquire the adopted slot, and run `verify_reopened_backup.py`. Never call a command on the pruned slot ID before the new Rhino process appears.

The basic MCP viewport-image tool is diagnostic JPG and may be capped below the required resolution. It does not replace the full-resolution PNG path.

The temporary rod uses magenta endpoint circles, a vertical line, cross-ticks, and `G`/`T 1.8` labels. Measure between the **centers of the ground and top circles**, not between the text boxes. Both images must have the same dimensions and camera metadata.

## Named-view batch capture

Use `assets/rhino/scripts/capture_named_views.py` only after the user explicitly
requests a view set and each capture has a named view or manifest camera. The script
checks the active document path and SHA256 against `底图清单.txt`, captures the requested
views at the configured dimensions, restores each viewport afterward, and records
reference availability, camera metadata, output hashes, and source-hash equality.

Provide a `RHINO_NAMED_CAPTURE_CONFIG` dictionary containing:

```text
manifest_path, out_dir
width, height
approved_entries
captures: [{entry_filename, view_type, camera_mode, view, output}, ...]
```

`camera_mode` may be `named`, `manifest`, `explicit`, `top-bounds`,
`north-elevation-bounds`, or `skip`. Use `skip` when the required camera or section basis
is absent. Never derive a Section or AXO camera that the manifest has not approved.

After execution, inspect `named-view-capture-report.json` and the actual PNGs. Require
`source_unchanged: true`, restored viewport state, the expected dimensions, and a correct
projection for every view. The report is evidence, not visual approval.

## Existing-material captures

Do not add an automatic scale rod to an existing-material or previously rendered source. Prefer a same-depth, modeled/measured door, railing, stair, storey, or tree. If no valid anchor exists, record human absolute scale as `Unverifiable`.

## Capture rule

Before capture:

1. Match the active document path and SHA256 to `底图清单.txt`.
2. Select the required view.
3. Confirm camera position, target, up vector, projection, and viewport dimensions.
4. For a white model, perform the paired calibration and clean capture in a disposable slot.
5. Capture to a new PNG without editing the source `.3dm`.
6. Inspect both saved PNGs, the cleanup report, and camera metadata.
7. When using the existing-slot fallback, reopen the byte-identical backup and verify the restored document before image generation.

Use the captured PNG as the base image for the existing image-generation workflow. Never claim that MCP connectivity alone rendered the final image.
