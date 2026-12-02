# Stage implementation

Keep the generated DefaultStage entry and restore the accepted stage style/immersion metadata. Mixed, progressive and full are already design decisions; do not select another variant from the appearance of a Preview.

| Accepted form | stage.style | immersion / min / max                                           |
| ------------- | ----------- | --------------------------------------------------------------- |
| mixed         | 1           | 0 / 0 / 0                                                       |
| progressive   | 2           | accepted current/min/max; preserve an omitted scaffold baseline |
| full          | 3           | 100 / 100 / 100                                                 |

Use the scaffold's pico.spatial.stage.id/style/immersion/immersion_min/immersion_max metadata on its launcher Activity. Stage is Full Space; Stage/Entity spatial transforms use right-handed meters. No full-window glass is added to the Stage root.

Place required 3D content through the scene/ECS path. Scene-bound 2D controls use AttachmentPanel and their accepted entity relationship; a bare Compose page is not a substitute for required scene content. WindowContainer-owned fittings need that window context; do not declare TabBar directly as a Stage overlay. An independent WindowContainer inside Stage may own its own attachments.

Load delivered Editor bundles/scenes when required; keep the .bundle and .scenes.json together. Do not add models, lights, anchors or effects merely because the Stage API allows them. Define lifecycle cleanup for entities, tracking and coroutines. Surface/anchor physical behavior needs actual runtime evidence; carry unverified physical behavior explicitly in the result.
