# Dracars 3MF Workbench

An independently maintained, local, open-source 3MF converter and model workbench,
based on [YAB3D by rendez2k](https://github.com/rendez2k/yab3u1).
The goal is a usable alternative to 3MF Translator. Full feature parity remains
unfinished; see the [coverage roadmap](docs/translator-parity.md).

## Get the beta

Download **0.1.0-beta.1** from [Releases](https://github.com/cdracars/yab3u1/releases).
Extract the entire ZIP and read `START-HERE.txt`.

- Windows: install Python 3.10+ and double-click **Start Workbench.cmd**.
- macOS/Linux: run `python3 launch.py` in the extracted folder. These platforms
  have not been qualified for this release.
- The converter opens in your browser. Keep the launcher window open.
- Studio is at `http://127.0.0.1:8765/index.html` while the launcher is running.

No Node or Python packages are needed to run the release. Model processing stays
in your browser. Official Bambu printer-profile lookup needs internet access;
saved target snapshots can be restored offline. Open and slice your exports in
your own slicer before printing. The upstream MakerWorld extension is not
configured or qualified for this fork. Upstream's website serves upstream code,
not this fork.

## Scope

Convert between Snapmaker Orca, Bambu Studio, OrcaSlicer and PrusaSlicer. The fork
adds tested multi-volume and painted-model preservation, negative volumes,
modifiers, support blockers/enforcers, incoming mixed filaments, reviewed gradient
conversion, height-range shell/infill settings, and saved printer targets/groups.

**Exact nonlinear and per-part Snapmaker gradients require our separate native
Snapmaker fork.** Stock Snapmaker 2.4.2 cannot read those extensions. Its explicit
custom-fork option is off by default. No native slicer is bundled here.

Group exports currently cover the selected plate. Automatic all-plate groups,
per-printer rotation and installed-printer discovery remain gaps. Test coverage
is bounded; aliases and arbitrary archives are not all qualified. Color previews
are estimates, and no physical print qualifies this beta.

Read [release notes and limits](docs/releases/0.1.0-beta.1.md),
[saved targets](docs/saved-printer-targets.md), and the linked actual-file evidence
in the [coverage roadmap](docs/translator-parity.md).

## Build and verify

Install Python 3.10+, Node and the pinned development dependencies:

```text
npm ci --prefix experiments/workbench
python tools/build_fork_release.py --out analysis-previews/my-release
```

The source checkout must be clean. The output is a ZIP, file manifest and
SHA256SUMS; nothing in an existing nonempty artifact directory is deleted.
For development only, `--allow-dirty` records that state in the manifest.

```text
npm test --prefix experiments/workbench
python -m unittest discover -s tests -p test_fork_release.py
```

The engine suite uses `node --test` on `web/tests/*.test.mjs`, excluding
`real_file.test.mjs`, which is a separate CLI requiring a model argument.
Release browser/file acceptance is recorded in
[the verification receipt](docs/verification/fork-release-0.1.0-beta.1.json).
Historical native acceptance reports retain their original dates and limits.

## Contributing and upstream

[Report fork issues here](https://github.com/cdracars/yab3u1/issues).
Keep behavior commits separate from branding and release infrastructure.
Upstream history and original contribution branches are preserved so upstream
can merge the work or select individual changes with their prerequisites.
See [handback guidance](docs/upstream-handback.md). Upstream acceptance is the
maintainer's decision and is not required for this fork's releases.

GPL-3.0. Original authorship and dependency credits remain in
[LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt).
The original Python CLI and legacy UI remain in source history/tree; this beta
packages the browser application and its local launcher.
