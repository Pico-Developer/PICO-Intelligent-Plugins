# State, bindings and actions

Use the requested initial state, bindings, events, actions, data cases and visibility/state differences. Read these from the functional notes and exercise the corresponding Preview states. The design need not describe a complete business state machine. Implement those relationships as typed app state and callbacks; do not evaluate binding strings as arbitrary Kotlin/JavaScript.

- Bind controls to the actual current value. Callbacks dispatch the corresponding action; selection changes content/resources as well as highlighting.
- Keep one selection scope when the design shares it across sections. Preserve page-specific versus session-wide state and accepted retention on return.
- Implement initially hidden menus, details, popups, dialogs and sheets. Their trigger, dismissal and independent child actions remain wired.
- A parent row and its trailing Switch must not dispatch one toggle twice. Button/slider examples receive real app callbacks, not log-only or comment-only substitutes.
- Repeated content uses the correct data record and asset binding; error/empty cases follow the requirements. Do not add networking, timers or persistence merely to make a demo look complete.
- Model notes can require behaviors not simulated in Web. Restore the actual target, transforms, animation and follow relationship. A click counter is not a waving animation or model rotation.

## Implementation structure

Keep Main.kt as a thin entry (at most 50 lines). Feature Screen is a state-wiring shell plus stateless content; reusable regions live in ui/<feature>/components. Keep immutable UiState/events and a ViewModel with a read-only StateFlow. Data-backed apps use repository interfaces/implementations, domain models and use cases for nontrivial filtering, sorting or selection; assemble repository dependencies in ViewModelFactory, not Composables. Keep ordinary domain/data logic independent of Compose. Follow existing module conventions where compatible.

Add meaningful focused ViewModel/use-case tests for app behavior. Empty components directories, copied inline mock data in a Screen and tests that exercise no behavior do not meet the existing architecture/test checks. For architecture changes or architecture admission, read the [architecture contract](architecture.md) for exact file/entry requirements. An explicit architecture waiver with a reason only downgrades package-directory findings; it cannot skip ViewModel pairing/wiring, builds or tests. Do not create a waiver automatically.

## Material feedback

When a behavior or property cannot be implemented from these materials, record its node/property, missing API/example, grounded resolution or unresolved impact, and suggested addition. Report relevant additional SDK lookups and their resolution without a mandatory warnings format. Blockers prevent claiming success; routine material issues can be collected while implementation continues.

## Spatial container state

For behavior that depends on spatial focus or visibility, read
`LocalSpatialContainerStateManager.current` from `com.pico.spatial.ui.platform`.
Its `isFocused.value`, `isOnstage.value` and `isSighted.value` are observable container
signals. Read them in composition for the corresponding UI state; keep selection,
loading and other business state in the application's existing state owner.
