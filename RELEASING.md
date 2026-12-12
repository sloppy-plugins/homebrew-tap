# Release maintenance

1. Publish a stable release of [Sloppy CLI](https://github.com/sloppy-plugins/cli).
   Installers must be Developer ID signed and notarized before public release.
   Upload each supported architecture's `.pkg` and `.pkg.sha256` together:
   `sloppy-cli-VERSION-macos-arm64.pkg` and/or
   `sloppy-cli-VERSION-macos-x86_64.pkg`. Checksum files contain a SHA-256 digest
   followed by the corresponding basename, as produced by `shasum -a 256`.
2. Synchronize this source repository's `main` with `origin/main`, then run
   `make update TAG=vVERSION` (omit TAG to use GitHub's latest stable release).
   The updater downloads and verifies each installer. Missing assets, checksum
   mismatches, drafts, prereleases and unexpected download URLs leave the tap
   unchanged. `GH_TOKEN` can authenticate the GitHub metadata request if needed.
3. Run `make test check`, and `make brew-check` on a Mac with Homebrew to validate
   the generated architecture variants against Homebrew's actual cask DSL without
   installing packages or adding taps. Review architecture restrictions, URLs
   and checksums. Existing version/architecture hashes are immutable; publishing
   another architecture is permitted if the original installer is unchanged.
4. Commit and push `main` to the source repository. Mirror the tracked files and
   review, commit and push the GitHub mirror manually. No update workflow creates
   GitHub commits automatically.
5. On a clean supported Mac, validate the mirrored cask with `brew audit --cask
--online sloppy-plugins/tap/sloppy-cli`, then test install, upgrade, pairing
   and uninstall. Use the actual release downloads, not local development builds.

The cask is generated from `releases/sloppy-cli.json`; edit the generator when
changing installation policy. The updater refuses to overwrite manual cask edits
and refuses version downgrades. Checksum verification alone does not replace
release signing, notarization or installer testing.

The installer receipt is `dev.sloppy.cli`. Homebrew quits only
`dev.sloppy.plugins-management` before uninstalling that receipt. The cask has no
zap directive for user data and does not uninstall Sloppy.app.

Before the first published release, `make check` succeeds with an explicit
bootstrap message and `make update` explains the missing release. This is
intentional: the tap should never advertise a nonexistent installable release.
