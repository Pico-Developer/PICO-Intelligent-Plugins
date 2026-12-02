# App structure and machine admission

Restore the accepted behavior within the existing project's architecture. The shared architecture check inspects real source files, names and wiring. These requirements do not add product features.

## Packages and feature files

The package root is resolved from the module's Gradle `namespace`. Keep the generated entry in `Main.kt` thin (at most 50 lines), and use this structure under that package:

```text
platform/                         Android/SDK integration and entry dependencies
domain/model/                     app-owned models
domain/usecase/                   meaningful business transformations, when needed
data/repository/                  repository contracts and implementations, when needed
ui/<feature>/
    FeatureScreen.kt              ViewModel lookup and state collection
    FeatureViewModel.kt           ViewModel and dependency factory
    FeatureUiState.kt             data class FeatureUiState and sealed interface Event
    components/                   extracted stateless regions when needed
```

`platform/`, `ui/` and `domain/model/` must exist. Do not add fake models or product behavior to populate them. Every `*ViewModel.kt` in `ui/` needs same-directory files with the same prefix: `FeatureScreen.kt` and `FeatureUiState.kt`. The latter contains both a `data class FeatureUiState` and a `sealed interface Event` (a sealed class Event also works). These event types represent actual app actions.

In `FeatureScreen.kt`, obtain the ViewModel through a real `viewModel(...)` call, then collect its read-only StateFlow with `collectAsStateWithLifecycle()` and dispatch typed events. Passing a ViewModel only from Main does not satisfy the current Screen wiring check. Keep stateless content independently callable. Resolve dependencies in the ViewModel's factory or another file without Composables; a Composable file must not construct or reference a concrete Repository implementation. App logic must not depend on a Compose scope.

If `data/` exists, include an actual `*Repository.kt` interface, not just a Fake class. Put Fake implementations in `data/repository/Fake*.kt`. Preserve existing real data sources and accepted dataCases; do not add networking because a template includes it. Meaningful use cases handle nontrivial business transformations; their absence produces a review warning rather than permission to invent unnecessary layers.

A feature Screen file with at least three Composables needs real extracted `.kt` components under that feature's `components/`. An empty components directory does not satisfy the check. Keep repository construction and inline mock collections out of Screens. Follow the existing module's compatible conventions while satisfying the same dependency boundaries.

## Tests and exceptions

Implement focused tests for actual ViewModel, use-case or repository behavior. The validation entry runs the module's JVM test task and requires executed tests; empty test folders or a task that ran zero tests do not pass. Test accepted state transitions, selection or filtering rather than the wording of the implementation.

An explicitly justified `.scratch/architecture_waiver.json` can downgrade package-directory findings. It does not waive ViewModel/Screen/UiState pairing, Event placement, Screen state wiring, dependency boundaries, build, tests or launch. Do not create a waiver to clear failures automatically. Report a real incompatibility with an existing architecture in the material-issues summary, with its concrete impact.
