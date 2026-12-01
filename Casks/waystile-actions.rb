cask "waystile-actions" do
  version "0.1.0-beta.2"
  sha256 "88e92cfc73b6a2f24192b00a393b8c9b83c2b0322840ea06af3cb25c8ff15c50"

  url "https://github.com/kevincorvallis/waystile/releases/download/v#{version}/Waystile-Actions-#{version}-universal.zip"
  name "Waystile Actions"
  desc "Safari, Share, Shortcuts, and Focus companion for Waystile"
  homepage "https://github.com/kevincorvallis/waystile"

  livecheck do
    url :url
    regex(/^v?(\d+(?:\.\d+)+(?:-beta\.\d+)?)$/i)
    strategy :github_releases do |json, regex|
      json.filter_map do |release|
        next if release["draft"]

        release_version = release.fetch("tag_name").delete_prefix("v")
        asset_name = "Waystile-Actions-#{release_version}-universal.zip"
        next unless release.fetch("assets", []).any? { |asset| asset["name"] == asset_name }

        release["tag_name"]&.[](regex, 1)
      end
    end
  end

  depends_on macos: :ventura

  app "Waystile Actions.app"

  zap trash: "~/Library/Preferences/com.kevinlee.finicky.actions.plist"
end
