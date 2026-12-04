# Kevin's Homebrew tap

Install public Mac apps and command-line tools from Kevin Lee.
The tap and the listed projects use the MIT license. Upstream copyright notices remain in each project.

## Install

[Install Homebrew](https://brew.sh/) first, then choose a package:

| Package | Command | Requirements |
| --- | --- | --- |
| [Emblem](https://github.com/kevincorvallis/Emblem) | `brew install --cask kevincorvallis/tap/emblem` | macOS 14+ |
| [Waystile](https://github.com/kevincorvallis/waystile) | `brew install --cask kevincorvallis/tap/waystile` | macOS 13+; beta |
| [Waystile Actions](https://github.com/kevincorvallis/waystile) | `brew install --cask kevincorvallis/tap/waystile-actions` | macOS 13+; optional Waystile companion |
| [Thanos](https://github.com/kevincorvallis/thanos) | `brew install kevincorvallis/tap/thanos-review` | macOS; separate Cursor CLI account |
| [agent-gc](https://github.com/kevincorvallis/agent-gc) | `brew install kevincorvallis/tap/agent-gc` | macOS 12+ |

Emblem adds custom Finder sidebar icons. Waystile sends links to your chosen browser or profile.
Waystile Actions adds Safari, Share, Shortcuts, and Focus integrations; enable each in macOS after installation.
Thanos runs independent Claude and Gemini reviews through Cursor. Homebrew supplies Python but does not install or authenticate Cursor.
`agent-gc` scans and surgically cleans local macOS storage used by AI coding agents (Codex, Claude Code, Claude Desktop, and Cursor) with APFS-aware accounting and dry-run defaults.

Thanos uses the package name `thanos-review` to coexist with Homebrew's unrelated `thanos` monitoring tool.
These commands use this tap rather than Homebrew's main catalog.
Each package pins a release and its SHA-256 checksum.
Homebrew preserves macOS Gatekeeper checks; installation does not grant app permissions.

Quit an older Waystile or Finicky Plus copy before opening the installed router.
Waystile keeps the older app identity and settings paths for upgrades.
The Waystile packages currently track beta releases. Their live checks include published beta releases with the matching app archive.
The tap explicitly allows those two packages at the listed beta version.
The update script updates that exception for a beta and removes it for a stable release.

## Optional Thanos skill

Homebrew installs `cross-review` on your command path.
It stores the optional assistant skill under `$(brew --prefix thanos-review)/share/thanos/skills/thanos`.
It does not write to your home directory.

To add the skill to Codex, run these commands. The copy stops if the destination already exists:

```sh
thanos_skill_dir="${CODEX_HOME:-$HOME/.codex}/skills/thanos"
if [ -e "$thanos_skill_dir" ] || [ -L "$thanos_skill_dir" ]; then
  echo "Thanos skill already exists: $thanos_skill_dir"
else
  mkdir -p "$(dirname "$thanos_skill_dir")"
  cp -R "$(brew --prefix thanos-review)/share/thanos/skills/thanos" "$thanos_skill_dir"
fi
```

Start a new Codex chat after the copy. Copies do not update when Homebrew upgrades Thanos.
Replace or merge your copy when you choose to update the skill.

## Update or remove

```sh
brew update
brew upgrade --cask kevincorvallis/tap/emblem
brew upgrade --cask kevincorvallis/tap/waystile
brew upgrade --cask kevincorvallis/tap/waystile-actions
brew upgrade kevincorvallis/tap/thanos-review
brew upgrade kevincorvallis/tap/agent-gc
```

Use `brew uninstall` with the same package name to remove it.
Normal removal keeps app settings and review reports.
`brew uninstall --cask --zap` also removes the settings paths listed in that cask.
It does not remove Waystile's iCloud settings or Thanos reports and copied skills.

## Maintain a package

Only publish a package after its release asset exists and its checksum passes.
Do not replace published release assets; use a new version.

1. Publish the app or tool release in its source repository.
2. Run `python3 scripts/update-release.py PACKAGE VERSION` in this tap, without a leading `v` in the version.
3. Review the version, release URL, and checksum changes.
4. Run `brew style Casks/*.rb Formula/*.rb`.
5. Run `brew audit --strict --online --tap kevincorvallis/tap` against the updated tap.
6. Run `brew fetch --cask kevincorvallis/tap/PACKAGE` for a cask, or `brew fetch kevincorvallis/tap/thanos-review` for Thanos.
7. Commit and push the reviewed changes.

The update script accepts `emblem`, `waystile`, `waystile-actions`, or `thanos-review`.
It downloads the exact release asset and computes its SHA-256 checksum before it edits a package.
Waystile and its companion can share a version; update both when both release assets exist.

You can also run the **Update release** workflow from GitHub Actions.
It checks the package and uploads a patch for review. It does not commit, push, or publish changes.
The workflow needs no token for another repository.

The **Check** workflow runs Ruby style checks and package audits on changes.
It fetches package archives to check their pinned checksums without installing or launching the apps.

## License

[MIT](LICENSE).
