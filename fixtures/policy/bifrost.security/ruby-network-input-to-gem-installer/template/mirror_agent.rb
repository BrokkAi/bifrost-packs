require "net/http"
require "rubygems/installer"

module MirrorAgent
  # The control service names the gem; the agent builds the cache path from it.
  def self.install_named(control_uri)
    gem_path = "vendor/cache/NAME.gem".gsub("NAME", Net::HTTP.get(control_uri))
    Gem::Installer.at(gem_path).install
  end

  def self.install_named_once(control_uri)
    gem_path = "vendor/cache/NAME.gem".sub("NAME", Net::HTTP.get(control_uri))
    Gem::Installer.at(gem_path).install
  end

  # The response only picks which part of a fixed path to replace, so the
  # installed path is the vendored archive or that path with "x" in it.
  def self.install_vendored_variant(control_uri)
    gem_path = "vendor/cache/billing-client-2.4.0.gem".sub(Net::HTTP.get(control_uri), "x")
    Gem::Installer.at(gem_path).install
  end
end
