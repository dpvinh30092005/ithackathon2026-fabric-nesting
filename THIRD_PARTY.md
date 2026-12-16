# Third-party code

| Name | Version / tag | URL | Licence | Used for | Location |
|---|---|---|---|---|---|
| Clipper2 (C++) | `Clipper2_1.5.4` | https://github.com/AngusJohnson/Clipper2 | Boost Software License 1.0 | polygon offset (safe gap inflation) and boolean ops | `solver/third_party/Clipper2/` (CPP/Clipper2Lib include + src only, `LICENSE`) |
| nlohmann/json | `v3.12.0` (single header) | https://github.com/nlohmann/json | MIT | reading input / writing output JSON | `solver/third_party/nlohmann_json/` (`nlohmann/json.hpp`, `LICENSE.MIT`) |

# Third-party datasets (benchmark only, not in the repo)

| Name | Source | Licence | Used for | Location |
|---|---|---|---|---|
| ESICUP nesting benchmark instances (albano, blaz1, dagli, fu, jakobs1/2, mao, marques, shapes0/1, shirts, swim, trousers) plus the sparrow author's gardeyn0–9 sets, in sparrow's JSON format | https://github.com/JeroenGar/sparrow, `data/input` | MIT for the sparrow repository (© 2025 Jeroen Gardeyn, KU Leuven); the instances themselves are the public ESICUP benchmark datasets | held-out benchmark only (generalisation check), converted by `tools/esicup_convert.py`; never used for training or tuning | `data/external/esicup/` (raw, gitignored), `data/external/esicup_contest/` (converted, gitignored) |

# Third-party design resources

| Name | Source | Licence | Used for | Location |
|---|---|---|---|---|
| Geist design system (Vercel), light theme tokens and guidelines | https://vercel.com/design.md, https://vercel.com/geist | Not stated by Vercel; copied unchanged as a design reference, © Vercel | colours, typography, spacing and component rules for any UI | `design/DESIGN.md` |
