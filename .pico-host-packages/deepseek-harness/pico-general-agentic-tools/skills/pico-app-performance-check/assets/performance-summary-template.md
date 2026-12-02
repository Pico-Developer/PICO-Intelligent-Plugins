# Performance Summary Template

The runner fills this block and saves it as `summary.md`. Field formatting, resolved application
form, metric selection and recommendations belong to the runner.

```text
Status: {{status}}
Summary:
  App: {{application_package}}
  Device: {{device_description}}
  Application form: {{application_form}}
  Build: {{application_build}}
  Scenario: {{scenario}}
  Collection: {{collection_status}}
  Sampling window: {{sampling_window}}

{{fps_lines}}

  Data coverage: {{data_coverage}}
  Limitations: {{limitations}}
  Recommendation: {{recommendation}}
  Development: Continue; this performance advisory does not block development.
  Sampling report: {{report_path}}
  Session artifact: {{session_path}}
```
