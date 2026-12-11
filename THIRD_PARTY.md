# Third-party code

| Name | Version / tag | URL | Licence | Used for | Location |
|---|---|---|---|---|---|
| Clipper2 (C++) | `Clipper2_1.5.4` | https://github.com/AngusJohnson/Clipper2 | Boost Software License 1.0 | polygon offset (safe gap inflation) and boolean ops | `solver/third_party/Clipper2/` (CPP/Clipper2Lib include + src only, `LICENSE`) |
| nlohmann/json | `v3.12.0` (single header) | https://github.com/nlohmann/json | MIT | reading input / writing output JSON | `solver/third_party/nlohmann_json/` (`nlohmann/json.hpp`, `LICENSE.MIT`) |

# C# experiment

The .NET 8 solver compiles the seven upstream C# source files from Clipper2 tag `Clipper2_1.5.4`, commit `ef88ee97c0e759792e43a2b2d8072def6c9244e8`. They supply polygon unions, offsets and differences for NFP construction. Original source headers and the Boost Software License 1.0 are preserved in `experiments/csharp/vendor/Clipper2/`.

The test project references xUnit 2.9.3 and its Visual Studio runner 3.1.4 (Apache-2.0), and Microsoft.NET.Test.Sdk 17.10.0 (MIT). NuGet supplies these test-only packages with their original metadata.

# Third-party design resources

| Name | Source | Licence | Used for | Location |
|---|---|---|---|---|
| Geist design system (Vercel), light theme tokens and guidelines | https://vercel.com/design.md, https://vercel.com/geist | Not stated by Vercel; copied unchanged as a design reference, © Vercel | colours, typography, spacing and component rules for any UI | `design/DESIGN.md` |
