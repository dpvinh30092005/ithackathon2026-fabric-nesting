# Third-party code

| Name | Version / tag | URL | Licence | Used for | Location |
|---|---|---|---|---|---|
| Clipper2 (C++) | `Clipper2_1.5.4` | https://github.com/AngusJohnson/Clipper2 | Boost Software License 1.0 | polygon offset (safe gap inflation) and boolean ops | `solver/third_party/Clipper2/` (CPP/Clipper2Lib include + src only, `LICENSE`) |
| nlohmann/json | `v3.12.0` (single header) | https://github.com/nlohmann/json | MIT | reading input / writing output JSON | `solver/third_party/nlohmann_json/` (`nlohmann/json.hpp`, `LICENSE.MIT`) |

# C# experiment

The .NET 8 solver compiles the seven upstream C# source files from Clipper2 tag `Clipper2_1.5.4`, commit `ef88ee97c0e759792e43a2b2d8072def6c9244e8`. They supply polygon unions, offsets and differences for NFP construction. Original source headers and the Boost Software License 1.0 are preserved in `experiments/csharp/vendor/Clipper2/`.

The test project references xUnit 2.9.3 and its Visual Studio runner 3.1.4 (Apache-2.0), and Microsoft.NET.Test.Sdk 17.10.0 (MIT). NuGet supplies these test-only packages with their original metadata.

# E0-A isolated Rust experiment

The project owner confirmed optimizer, geometry and AI-assisted reuse for local research and competition use on 2026-12-13. No third-party files were modified or vendored. The [lockfile](experiments/sparrow-e0/Cargo.lock) identifies all 78 external packages including target-specific dependencies. The [build record](experiments/sparrow-e0/README.md) describes the local evidence. No binary or submission was distributed.

**Sparrow 0.3.0** supplies the fixed-width separator. [MIT license at the pinned revision](https://github.com/JeroenGar/sparrow/blob/6186a79ecc33ba74a4b559b74eb68910c830e073/LICENSE)

Copyright (c) 2025 Jeroen Gardeyn, KU Leuven

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

**Jagua-rs 2.0.0** supplies import, geometry, collision detection and solution export. Preserve the [upstream notices](https://github.com/JeroenGar/jagua-rs/tree/783a1f27171c3ee64c0ac7282d961ff210bb97ee) and [MPL 2.0](https://www.mozilla.org/en-US/MPL/2.0/). On executable distribution, make the corresponding covered source available under MPL 2.0, tell recipients how to obtain it by reasonable means and avoid restricting their source rights. The unchanged [2.0.0 source archive](https://crates.io/api/v1/crates/jagua-rs/2.0.0/download) is the locked source. Keep any future changes to covered files under MPL and retain notices. The adapter is in separate files.

## License review of the resolved graph

Package versions and checksums are in Cargo.lock. MIT is the selected option where available. Include copyright, permission, disclaimer and applicable additional notices with copies. For Apache-2.0 preserve the license, attribution and any applicable NOTICE and mark modified files. Preserve Unicode copyright and permission text. For Zlib retain the notice in source, credit original authorship and mark altered sources. The local notice bundle includes original license texts and supplemental upstream notices for crates with incomplete packaged texts. Supply the applicable texts and source information with any future distribution. The compiler and linker are local build tools.

| Declared terms | Count | Packages |
|---|---:|---|
| MIT | 14 | float-cmp, float_next_after, geographiclib-rs, i_float, i_key_sort, i_shape, i_tree, libm, numfmt, ordered-float, slab, sparrow, tap, zmij |
| MIT OR Apache-2.0 | 53 | anyhow, bumpalo, cfg-if, chacha20, cpufeatures, crossbeam-deque, crossbeam-epoch, crossbeam-utils, document-features, dtoa, either, futures-core, futures-task, futures-util, geo, geo-types, getrandom, hash32, heapless, i_overlay, itertools, itoa, js-sys, libc, litrs, log, num-traits, proc-macro2, quote, rand, rand_core, rand_distr, rand_pcg, rayon, rayon-core, robust, rstar, rustversion, serde, serde_core, serde_derive, serde_json, sif-itree, smallvec, stable_deref_trait, syn, thiserror, thiserror-impl, wasm-bindgen, wasm-bindgen-macro, wasm-bindgen-macro-support, wasm-bindgen-shared, web-time |
| Apache-2.0 OR MIT | 3 | autocfg, pin-project-lite, svg |
| MIT/Apache-2.0 | 1 | version_check |
| Unlicense OR MIT | 2 | byteorder, memchr |
| MIT OR Apache-2.0 OR LGPL-2.1-or-later | 1 | r-efi |
| (MIT OR Apache-2.0) AND Unicode-3.0 | 1 | unicode-ident |
| Apache-2.0 | 1 | approx |
| Zlib | 1 | slotmap |
| MPL-2.0 | 1 | jagua-rs |

# Third-party datasets (benchmark only, not in the repo)

| Name | Source | Licence | Used for | Location |
|---|---|---|---|---|
| ESICUP nesting benchmark instances (albano, blaz1, dagli, fu, jakobs1/2, mao, marques, shapes0/1, shirts, swim, trousers) plus the sparrow author's gardeyn0–9 sets, in sparrow's JSON format | https://github.com/JeroenGar/sparrow, `data/input` | MIT for the sparrow repository (© 2025 Jeroen Gardeyn, KU Leuven); the instances themselves are the public ESICUP benchmark datasets | held-out benchmark only (generalisation check), converted by `tools/esicup_convert.py`; never used for training or tuning | `data/external/esicup/` (raw, gitignored), `data/external/esicup_contest/` (converted, gitignored) |

# Third-party design resources

| Name | Source | Licence | Used for | Location |
|---|---|---|---|---|
| Geist design system (Vercel), light theme tokens and guidelines | https://vercel.com/design.md, https://vercel.com/geist | Not stated by Vercel; copied unchanged as a design reference, © Vercel | colours, typography, spacing and component rules for any UI | `design/DESIGN.md` |
