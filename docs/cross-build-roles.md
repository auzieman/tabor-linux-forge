# Python roles in cross builds

Use native interpreters, generators and packaging tools on the build host;
keep target headers, libraries and extension modules in the target architecture.
The development wrapper `python3-dev` also pulls an interpreter. Where native
Python tools coexist with target development inputs, review the split into
`python3-dev:native` and target `libpython3-dev`. Apply the equivalent split for
versioned and all-version development wrappers. Preserve version constraints
and source-specific configuration; this is not a blanket text replacement.

The shared `scripts/cross_build_roles.py` checks active build dependencies,
including independent output dependencies, using Dpkg's architecture/profile
reduction. The maintained server audit emits a hash-pinned
`cross-role-preflight.json`; dispatch holds flagged requests until their source
recipe is corrected or the registry records a reasoned `cross_role_exceptions`
entry. Exceptions never override Debian dependency installability. Native-only
independent builds do not get target interpreter holds. This policy is one
concrete recurring pattern, not a complete classification of every tool.

The 2026-11-20 selected-source scan found 21 affected recipes among 628 sources.
See the retained factory export `cross-role-inventory-20261120.json`. LLVM's
candidate source revision is `1:19.1.7-3+spe2`, retaining native documentation
and generator tools plus target Python library development inputs. The scan
uses retained source metadata and does not assume pending patches are applied.
Compilation, binding/link correctness and hardware acceptance remain separate.

## Native and target library versions

When native generators and target development libraries pull `Multi-Arch: same`
binaries into one build root, Debian requires matching binary versions. A custom
source revision such as `+spe1` may need matching native companion packages.
The shared checker inventories candidate version mismatches before dispatch;
APT/dose decide which pairs actually have to coexist. Do not rebuild every
candidate or relabel retained packages. Preserve source changes and build a
reviewed companion when the dependency closure requires it.

On November 20, native Z3 `4.13.3-1+spe1` completed with all six declared outputs
and debug packages. LLVM's subsequent audit cleared that conflict and identified
the corresponding binutils `libsframe1` native/target version conflict. LLVM
and Chromium remain unqualified for compilation until their full requests pass.
