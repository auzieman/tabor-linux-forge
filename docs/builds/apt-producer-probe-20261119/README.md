# Desktop dependency probe — 2026-11-19

A disposable Debian side container attempted `apt-get build-dep` for
GStreamer, Avahi, Geany, Pluma, Mesa demos and Chromium against the frozen
snapshot and retained lab package indexes. All six returned unresolved
requirements. [producer-map.json](producer-map.json) maps binary names in APT's
reported dependency errors to source names in the authenticated frozen native
package index and identifies producers already in the factory inventory.

This is an intake and triage list, not a complete transitive closure, build
order, or proof of missing binary artifacts. The probe used unpatched Debian
source metadata, while actual GStreamer and LLVM builds use reviewed patched
sources and profiles; check those real build results separately. A native
package's source name does not prove its target binary exists or is installable.

A follow-on factory pass includes the already-inventoried producers from this
list and the affected desktop/audio targets. Thirteen previously absent source
producers have been downloaded and checked against the frozen source index; see
the [source lock](../../../profiles/apt-producer-sources-20261119.lock.json).
They are included in a prepared later build plan, not the already-submitted
follow-on pass. The factory still needs to consume APT probe output
automatically and repeat its audit after accepted target packages change.
