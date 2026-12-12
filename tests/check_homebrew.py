"""Load generated fixtures with Homebrew without installing software or taps."""
import os
from pathlib import Path
import subprocess
import tempfile

from test_update_cask import CaskTests, update

with tempfile.TemporaryDirectory(prefix="sloppy-brew-dsl-") as temporary:
    files = []
    for label, arches in [("arm", ("arm64",)), ("intel", ("x86_64",)), ("both", update.ARCHITECTURES)]:
        directory = Path(temporary) / label
        directory.mkdir()
        file = directory / "sloppy-cli.rb"
        file.write_text(update.render(CaskTests().manifest(arches)))
        files.append(str(file))
    ruby = '''
require "cask/cask_loader"
require "uri"
ARGV.each do |file|
  cask = Cask::CaskLoader::FromContentLoader.new(File.read(file)).load(config: nil)
  raise "wrong version" unless cask.version.to_s == "0.1.0"
  raise "missing checksum" unless cask.sha256.hexdigest.match?(/\\A[a-f0-9]{64}\\z/)
  pkg = cask.artifacts.find { |artifact| artifact.is_a?(Cask::Artifact::Pkg) }
  uninstall = cask.artifacts.find { |artifact| artifact.is_a?(Cask::Artifact::Uninstall) }
  raise "installer does not match URL" unless pkg.path.basename.to_s == File.basename(URI(cask.url.to_s).path)
  matcher = Regexp.new(uninstall.directives.fetch(:pkgutil))
  raise "incorrect package receipt" unless matcher.match?("dev.sloppy.cli") && !matcher.match?("devXsloppyYcli")
  raise "wrong app quit" unless uninstall.directives[:quit] == "dev.sloppy.plugins-management"
  puts "Homebrew DSL passed: #{File.basename(File.dirname(file))}"
end
'''
    subprocess.run(["brew", "ruby", "-e", ruby, *files], check=True, env={
        **os.environ, "HOMEBREW_DEVELOPER": "1", "HOMEBREW_NO_AUTO_UPDATE": "1", "HOMEBREW_NO_ANALYTICS": "1",
    })
