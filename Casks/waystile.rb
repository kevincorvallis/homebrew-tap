cask "waystile" do
  version "0.1.0-beta.2"
  sha256 "6e449853b4e23525d5844c3be23521a01e49e696ff7e4286fd00cbd9cfd763c2"

  url "https://github.com/kevincorvallis/waystile/releases/download/v#{version}/Waystile-#{version}-universal.zip"
  name "Waystile"
  desc "Route links to browsers and profiles with visual rules"
  homepage "https://github.com/kevincorvallis/waystile"

  livecheck do
    url :url
    regex(/^v?(\d+(?:\.\d+)+(?:-beta\.\d+)?)$/i)
    strategy :github_releases do |json, regex|
      json.filter_map do |release|
        next if release["draft"]

        release_version = release.fetch("tag_name").delete_prefix("v")
        asset_name = "Waystile-#{release_version}-universal.zip"
        next unless release.fetch("assets", []).any? { |asset| asset["name"] == asset_name }

        release["tag_name"]&.[](regex, 1)
      end
    end
  end

  depends_on macos: :ventura

  app "Waystile.app"

  zap trash: [
    "~/Library/Application Support/Finicky Plus",
    "~/Library/Logs/Finicky Plus",
    "~/Library/Preferences/com.kevinlee.finicky.plist",
  ]
end
