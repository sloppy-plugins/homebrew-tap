# Tap ownership

This repository owns Homebrew cask generation, release metadata, tests and docs.
Keep it standalone: use public CLI release assets and no private source checkout.
Do not install packages or change the user's Homebrew taps during routine checks.

Synchronize main with origin/main before editing. Validate, commit and push source
changes, then update the consuming repository's gitlink to the verified commit.
GitHub is a manual mirror: do not stage, commit or push there automatically.

Generate casks only from verified published stable releases. Do not invent asset
URLs/checksums or install development packages from the public tap. Preserve user
plugin data and keep Sloppy.app independent during uninstall.
