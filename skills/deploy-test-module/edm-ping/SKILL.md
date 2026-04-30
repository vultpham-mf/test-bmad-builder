---
name: edm-ping
description: Minimal BMad module for testing custom-source installs. Use when the user wants to verify EDM deployment or run setup for Example Deploy Mod.
---

# Example Deploy Mod (EDM)

## On Activation

1. Read `./assets/module.yaml` and note the `code` field (`edm`).
2. If the user message includes **`setup`**, **`configure`**, or **`install`** (case-insensitive), or passes **`-H` / `--headless`**: load `./assets/module-setup.md` and complete registration before any other work.
3. Else read `{project-root}/_bmad/config.yaml`. If there is **no** `edm` key (module section): load `./assets/module-setup.md` and complete registration first, then continue.
4. Otherwise the module is registered. For **`verify`** intent or when the user asks whether install worked: confirm the `edm` section exists, summarize it in one line, and remind them that deployment is validated when another machine can install via `npx bmad-method` + `--custom-source` pointing at this package root (`skills/deploy-test-module/` in the source repo, or the root of a published copy).

## After setup

When not running setup: respond briefly that **Example Deploy Mod** is active and point to `README.md` next to this skill’s parent folder for deploy commands.
