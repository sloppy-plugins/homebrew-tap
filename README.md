# Sloppy Homebrew tap

Homebrew distribution of **Sloppy CLI and Sloppy Plugins Management** for macOS.
Sloppy.app is installed separately.

## Install

After the first CLI release is published and its cask is generated:

```sh
brew tap sloppy-plugins/tap
brew install --cask sloppy-plugins/tap/sloppy-cli
```

The cask installs the `sloppy` command and the Plugins Management application
together, using the official installer. Open Sloppy, enable its service in
Settings, and run `sloppy pair` to connect them.

Only architectures with published installers are supported; a release containing
only an Apple Silicon installer is restricted to Apple Silicon Macs. Node.js and
Python are checked when a plugin needs them, rather than being requirements for
installing the CLI itself.

## Update and uninstall

```sh
brew update
brew upgrade --cask sloppy-plugins/tap/sloppy-cli
brew uninstall --cask sloppy-plugins/tap/sloppy-cli
```

Uninstall quits the Plugins Management app and removes the installer's files.
Installed plugins, private identities, settings and Sloppy.app are preserved.
Use the management app to remove plugin versions and their registrations before
uninstalling the tools if desired. Choose either Homebrew or manual installer
management for the CLI installation.

## Release status and maintenance

The tap starts without an installable cask. It does not publish placeholder URLs,
local development-package checksums or `sha256 :no_check`. A cask is generated only from
a published stable [CLI release](https://github.com/sloppy-plugins/cli/releases).

Run `make test check` to validate this repository; on a Mac with Homebrew,
`make brew-check` also loads generated architecture variants in the actual cask
DSL without installing software or adding taps. After a release's installers and
their checksum files are uploaded, run `make update` or `make update TAG=v0.1.0`.
This verifies the actual downloaded bytes and generates `Casks/sloppy-cli.rb` and
`releases/sloppy-cli.json`. Review and commit the source repository changes, then
mirror files for separate manual GitHub commits. The update command never makes
Git commits or pushes.

See the [cask updater](scripts/update-cask.py) and Homebrew's
[Cask Cookbook](https://docs.brew.sh/Cask-Cookbook).
