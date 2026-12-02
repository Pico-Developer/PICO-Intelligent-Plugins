# Example: refactor report with parity evidence (format only)

All values are placeholders (`<…>`). The shape of the evidence is what matters. Two scorecard
columns are shown: one app with a frame loop, and one 2D window app where several items are n/a.

```
Refactor: <what was split / moved / renamed, and why (findings it fixes)>

Release gate: before FAIL (<F7 items>) → after PASS

Focus-area profile       app with System      2D window app       evidence
F1 leaks/lifecycle       <a> → <b>            <a> → <b>           <acquire→release pairs fixed>
F2 threads               <a> → <b>            <UI/async review>   <measured thread name / note>
F3 ownership/layering    <a> → <b>            <a> → <b>           <entry points → shared function>
F4 hard-coding           <a> → <b>            <a> → <b>           <values given one home>
F6 testable/reproducible <tests> → <tests>    <tested / unknown / n/a + reason>      <what each test protects; states driver>
F7 design/a11y gate      <E/W> → <0E/W>       <E/W> → <0E/W>      <verifier summary; kept warnings + reasons>
...
Unknown coverage         <explicit gaps before and after; no aggregate pass score>

Parity (baseline = <tag>; same install path and launch sequence for both builds)
  states: <list>   driver: <UI tests | pico-cli interact | debug commands>
  [if time-driven] time stopped at <t> after <settle> s
  pixel_diff.py: <pairs identical> / <pairs with isolated px> / <pairs with clustered diff = 0>
  unfrozen main journey: <steps>, no exceptions
  release build: installs, launches, renders

Structural changes (no user-visible effect): <list>
Behaviour changes (each with reason): <list>
Not changed (needs a decision): <known issues that would change behaviour>
```
