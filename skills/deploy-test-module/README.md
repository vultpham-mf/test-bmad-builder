# Example Deploy Mod (EDM)

Minimal BMad module used to exercise **`npx bmad-method install`** with **`--custom-source`**.

## Layout

- `module.yaml` — module identity (installer looks for this at the **package root**).
- `.claude-plugin/marketplace.json` — distribution manifest for plugin-style listings.
- `edm-ping/` — standalone self-registering skill (`setup` / `configure` runs `./assets/module-setup.md`).

## Install from this folder (local path)

In an **empty** or **throwaway** directory:

```bash
npx bmad-method@latest install --yes \
  --directory . \
  --modules bmm \
  --tools cursor \
  --custom-source "/absolute/path/to/skills/deploy-test-module"
```

Use your real absolute path (the folder that contains `module.yaml` and `edm-ping/`).

## Install from Git

1. Push **this folder’s contents** as the root of a repository (recommended), **or** push the whole monorepo and pass the subdirectory path if your installer version supports it.
2. Run:

```bash
npx bmad-method@latest install --yes \
  --directory . \
  --modules bmm \
  --tools cursor \
  --custom-source "https://github.com/<org>/<repo>.git"
```

## After install

1. Open the project in Cursor (or your chosen `--tools` target).
2. Invoke the **`edm-ping`** skill with **`setup`** once so `_bmad/config.yaml` gains an `edm` section and `module-help.csv` is merged (the skill’s `module-setup.md` flow).
3. Merge scripts expect **PyYAML** for `merge-config.py`. If `python3` fails, run the same commands with **`uv run`** from `edm-ping/scripts/` (scripts use PEP 723 metadata).

## Publish checklist

- [ ] Fill in `.claude-plugin/marketplace.json` → `owner`, `license`, `homepage`, `repository`.
- [ ] Keep **root** `module.yaml` in sync with `edm-ping/assets/module.yaml` when you change identity or version.
