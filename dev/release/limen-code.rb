cask "limen-code" do
  version "VERSION"
  sha256 "SHA256"

  url "https://github.com/AlfonsoCampodonico/limen-code/releases/download/v#{version}/limen-code-#{version}-macos-arm64.dmg"
  name "Limen Code"
  desc "Fast, simple editor for git repositories and their diffs"
  homepage "https://github.com/AlfonsoCampodonico/limen-code"

  depends_on macos: :sonoma
  depends_on arch: :arm64

  app "Limen Code.app"

  uninstall quit: "org.limen-lang.code"

  zap trash: [
    "~/Library/Application Support/Limen Code",
    "~/Library/Saved Application State/org.limen-lang.code.savedState",
  ]
end
