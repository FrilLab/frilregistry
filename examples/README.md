# Registry examples

Run these commands from the repository root with Node.js 18+ and npm. The examples are original FrilRegistry fixtures under the [MIT License](asset/LICENSE). The 1×1 blue PNG was generated for this example. The CSS and license are installed alongside it. The `clsx` package is declared separately and its code is distributed by its own publisher.

## Standalone registries

| Example | Manifest | Item | Installed resource |
| --- | --- | --- | --- |
| Source code | [v1](source/registry.json) | `clamp` | Import `clamp` from `lib/clamp/clamp.mjs`. |
| UI component | [v2](ui/registry.json) | `disclosure` | Use the markup in `components/disclosure/disclosure.html` and load the sibling stylesheet. |
| Binary asset and companions | [v2](asset/registry.json) | `blue-pixel` | Load `assets/pixel/pixel.css` to use `.example-pixel`; its URL resolves the adjacent PNG. |

```sh
project=$(mktemp -d)
npx --yes friladd@0.2.3 add clamp --registry ./examples/source/registry.json --project "$project"
npx --yes friladd@0.2.3 add disclosure --registry ./examples/ui/registry.json --project "$project"
npx --yes friladd@0.2.3 add blue-pixel --registry ./examples/asset/registry.json --project "$project"
```

## Cross-provider dependency

The generated [`pixel-badge` item](generated/resources/pixel-badge.json) pins the asset provider's exact manifest digest and `blue-pixel@1.0.0`. Its stylesheet imports the installed asset stylesheet. Load `styles/pixel-badge.css` and use both `pixel-badge` and `example-pixel` classes on the element.

```sh
project=$(mktemp -d)
npx --yes friladd@0.2.3 registry add example-pixels ./examples/asset/registry.json --project "$project"
npx --yes friladd@0.2.3 registry add example-helpers ./examples/generated/registry.json --project "$project"
npx --yes friladd@0.2.3 add example-helpers/pixel-badge --project "$project" --managed --dry-run --json
npx --yes friladd@0.2.3 add example-helpers/pixel-badge --project "$project" --managed
```

The same generated provider offers [`class-names`](generated/resources/class-names.json). Preview it with `add example-helpers/class-names --project "$project" --dry-run --json` to see its advisory `clsx` requirement.

## Generate from individual resource manifests

Edit one JSON file per item in [`generated/resources/`](generated/resources/). These authoring inputs mirror v2 item fields. Their file entries use paths relative to the output manifest directory and omit the computed `sha256` and `size`. The [generator](generated/build-registry.mjs) reads these inputs in filename order and writes the [v2 manifest](generated/registry.json). Adapt the example's layout for your repository. When adopting changed asset manifest bytes, update the dependency's digest from `registry verify --json` and check its exact version before regenerating.

```sh
node examples/generated/build-registry.mjs
npx --yes friladd@0.2.3 registry verify --registry ./examples/generated/registry.json
```

To run the same checks as CI, install the repo's pinned dependencies with `npm ci --ignore-scripts` and run `node scripts/verify-examples.mjs`. It checks reproducible output, verifies every manifest with the published CLI, exercises local installs, and compares the installed files byte for byte.
