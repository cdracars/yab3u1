# Keeping changes available to upstream

Dracars 3MF Workbench is an independent fork of YAB3D. The upstream repository
remains https://github.com/rendez2k/yab3u1. Keep its authorship, GPL license,
notices and commit ancestry intact.

The fork starts from upstream main at
`467bfeee10bc52754e248dfb74b6bf21a7c879c5`. The cumulative conversion work ends
at `5aef8a129637ba565afee0e904a5ebb1fb0efee6`. Fork release/branding work starts
after that commit. Existing upstream PR branches stay unchanged.

The fork's main branch is the maintained product. Keep an `upstream` remote
pointing at rendez2k/yab3u1 and an `origin` remote pointing at cdracars/yab3u1
in new clones. Existing clones may retain `origin` for upstream and `fork` for
our repository; inspect `git remote -v` before any push.

Do not squash, rewrite or force-push the shared history. Keep conversion
behavior changes separate from fork branding, packaging and hosting. Record
acceptance evidence with the change. Integrate upstream changes by merging
and resolving conflicts with tests.

For a complete handback, upstream can merge the cumulative contribution branch,
then select later conversion commits. They can also merge the maintained branch
if they want the fork's product changes. For a partial handback, cherry-pick
individual commits with their prerequisites, using `git cherry-pick -x` to keep
the original commit reference. Some features depend on preceding changes, so
individual selection still needs review and tests.

Keep the current PRs open for the maintainer's decision. Do not send automatic
comments or PR updates. A later handback should be agreed with the maintainer;
shared history makes it feasible but cannot guarantee a conflict-free merge.

The separate Snapmaker native-gradient fork has its own source, licensing,
release requirements and acceptance. Its native changes cannot be handed back
by merging this browser repository alone.
