# Privacy

This marketplace provides agent skills and MCP configuration for PICO Spatial SDK and PICO Unity development. The plugins do not intentionally upload prompts, tool calls, project files, logs, or other support artifacts to PICO services by themselves.

## MCP servers

When `pico-cli setup` verifies a global public installation, the Host starts MCP servers
directly with the installed Node.js executable and CLI entry point. This launch requires
no npm package lookup.

Independent installs and setups without a verified global CLI can use the portable `npx`
launcher. It can use a project dependency or contact the npm registry to resolve and download
the package. A registry configured for the `@picoxr` scope takes precedence over the default
registry in this knowledge server example.

```bash
npx -y --registry=https://registry.npmjs.org/ @picoxr/pico-cli knowledge:server
```

Public marketplace releases must not contain private package scopes, private registries, private repository URLs, or internal service URLs.

## User responsibility

Review generated code, logs, traces, screenshots, and device artifacts before sharing them. Do not include confidential source code, credentials, private repository URLs, access tokens, device identifiers, or unreleased product information in public issues or support requests.
