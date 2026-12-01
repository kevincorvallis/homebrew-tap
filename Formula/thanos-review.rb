class ThanosReview < Formula
  include Language::Python::Shebang

  desc "Independent Claude and Gemini reviews through Cursor"
  homepage "https://github.com/kevincorvallis/thanos"
  url "https://github.com/kevincorvallis/thanos/releases/download/v0.1.0/thanos-0.1.0.zip"
  sha256 "f38fdce773e4b35dc7f878bac5570e697bf386e15f7b6bfcbfa6494829282832"
  license "MIT"

  depends_on :macos
  depends_on "python@3.14"

  def install
    rewrite_shebang detected_python_shebang, "bin/cross-review"
    bin.install "bin/cross-review"
    (share/"thanos/skills").install "skills/thanos"
    inreplace share/"thanos/skills/thanos/SKILL.md", "~/bin/cross-review", "#{HOMEBREW_PREFIX}/bin/cross-review"
    doc.install "NOTICE.md"
  end

  def caveats
    <<~EOS
      Install and authenticate Cursor CLI separately before a review.
      Run: cross-review --help

      The optional assistant skill is in:
        #{opt_share}/thanos/skills/thanos
      Skill setup: https://github.com/kevincorvallis/homebrew-tap#optional-thanos-skill
      Homebrew does not edit your skills.
    EOS
  end

  test do
    assert_match "Independent Cursor reviews", shell_output("#{bin}/cross-review --help")
    assert_match "--no-reconcile", shell_output("#{bin}/cross-review run --help")
    assert_path_exists share/"thanos/skills/thanos/SKILL.md"
  end
end
