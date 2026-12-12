.DEFAULT_GOAL := help
PYTHON ?= python3
TAG ?=

.PHONY: help test check brew-check update
help:
	@printf '%s\n' 'make test       Test release verification and cask generation' 'make check      Validate generated cask/metadata without network' 'make brew-check Validate generated fixtures with Homebrew on macOS' 'make update     Generate from the latest published CLI release' 'make update TAG=v0.1.0  Generate from an exact published tag'

test:
	$(PYTHON) -m unittest discover -s tests -v

check:
	$(PYTHON) scripts/update-cask.py --check

brew-check:
	$(PYTHON) tests/check_homebrew.py

update:
	$(PYTHON) scripts/update-cask.py $(if $(TAG),--tag '$(TAG)')
