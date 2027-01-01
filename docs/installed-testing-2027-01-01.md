# Installed beta testing and update support

The published `v0.1.0-beta.1` ZIP was downloaded again, verified against its
manifest and installed in a versioned user-local directory on Windows. A Start
menu shortcut launches the managed installation. The original extracted beta is
retained. The installed browser runtime remains the published beta; no new
conversion feature or renamed repository is claimed by this update.

## Results

- 402 engine tests, 146 Workbench tests, 12 site-build checks and 2 release
  boundary tests passed. The separate real-file CLI test is excluded from the
  generic engine command because it requires an input argument.
- Installed cube workflow: target creation, distinct nozzles, group membership,
  page reload, backup/restore, invalid-library refusal, two- and four-printer
  group downloads passed in a fresh Edge profile.
- Installed nonlinear painted parrot: two Bambu exports and two explicit stock
  Snapmaker skips; the embedded Studio, release notes and Help loaded.
- Eight downloaded projects passed independent geometry/paint/gradient checks,
  nonblank-thumbnail decoding and real native slices in Bambu Studio and stock
  Snapmaker. Four model tools were retained in the parrot outputs.
- The broader installed-app check passed 15 sequential loads across painted,
  fuzzy, shared-material and parrot fixtures, invalid-ZIP refusal and recovery.
  This checks loading/replacement, not destination export for all 15 inputs.
- One installation integration test exercised real release bytes: first/repeat
  install, corrupt ZIP refusal without activation changes, side-by-side update,
  rollback and refusal to reuse modified installed files. Its update package
  changes source metadata for testing; it is not a new product release.

Two earlier browser runs timed out waiting for the loaded-model panel. Later
diagnostic runs passed, including three consecutive parrot replacements. The
cause has not been established. The browser checker now retains load failures
with status text and page errors. Do not erase these failures from the result
or describe the application as fully qualified.

## Installation issue and change

An unrelated Python service occupies the old default loopback port 8765 on the
test machine. The beta launcher correctly refused the bind, but that made the
default installed shortcut unusable. The managed entry point now uses port
18765, retaining the configured port across updates and rollback. The existing
service was not stopped or modified. The managed entry point served the actual
installed converter successfully after activation.

`tools/install_workbench.py` verifies every release payload byte, retains
immutable versions by archive SHA-256, activates through an atomic JSON pointer,
and checks retained files before reuse or rollback. It installs only clean
release packages. Close the running launcher before switching versions, then
restart it; an existing process continues serving its previous version.

```text
python tools/install_workbench.py <release.zip> --root <installation-directory>
python <installation-directory>/start.py
python tools/install_workbench.py --rollback --root <installation-directory>
```

Saved browser data belongs to the origin. Moving from 8765 to 18765 does not
automatically migrate it: restore a saved target-library JSON backup if needed.
The installer does not inspect, copy or clear personal browser profiles.

The Windows Start menu and Dracars Launcher are separate catalogs. Register the
managed installation in the latter with `tools/Register-DracarsLauncher.ps1`.
It creates a shortcut in the existing DracarsTaskbar dashboard directory. The
entry reuses the running Workbench server or starts the managed version with
file logging before opening the browser. It refuses to reuse an unrelated app
on that port. Close and reopen the Dracars launcher to refresh its visible list.

## Reproduce

The existing `check-printer-targets-browser.mjs` and
`check-fork-release-browser.mjs` were pointed at installed files, rather than
the source build. `check-installed-loads.mjs` adds sequential actual-file loads
and invalid-file recovery. These local targets and Windows slicers require local
execution, so the remote browser queue was not used. Existing bounded browser
journeys were extended rather than adding Bombadil in this change.

```text
python -m unittest discover -s tests -p test_install_workbench.py
node tools/check-installed-loads.mjs <playwright/index.mjs> <installed-package> tests/fixtures <parrot.3mf> <fresh-output> <edge.exe>
python tools/verify-fork-release-exports.py <cube.3mf> <cube-downloads> <parrot.3mf> <parrot-downloads> <fresh-output> <bambu.exe> <stock-snapmaker.exe>
```

The installation integration test requires the downloaded beta under
`analysis-previews/install-baseline-20270101/`; without it the test reports a
skip. It is not silently counted as passing in an environment without the ZIP.
Detailed local receipts remain in `analysis-previews/install-*20270101/`.

## Remaining qualification

The intermittent load timeout needs further diagnosis if it recurs. This pass
does not newly qualify multi-plate group exports, every destination format,
native GUI save/reload, physical printing, other operating systems, real-GPU
rendering or every mobile workflow. Browser acceptance used software rendering
and fresh profiles. Existing dated acceptance covers additional bounded cases.
Keep the current project name until a permanent rename is chosen. Preserve
upstream attribution and history even if the repository is later renamed.
