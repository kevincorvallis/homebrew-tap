class AgentGc < Formula
  desc "APFS-aware storage scanner and surgical garbage collector for AI coding agents"
  homepage "https://github.com/kevincorvallis/agent-gc"
  license "MIT"

  if Hardware::CPU.arm?
    url "https://github.com/kevincorvallis/agent-gc/releases/download/v0.1.0/agent-gc-v0.1.0-aarch64-apple-darwin.tar.gz"
    sha256 "08286914bee0cc02f635160c649b27e64a57a12aed1a1a05884e88ffec1f22b2"
  else
    url "https://github.com/kevincorvallis/agent-gc/releases/download/v0.1.0/agent-gc-v0.1.0-x86_64-apple-darwin.tar.gz"
    sha256 "b0e250c2dac848d62e9c6b926a05c28fe828ce20fe37174f5dae534c5cde10e2"
  end

  depends_on :macos

  def install
    bin.install "agent-gc"
  end

  test do
    require "json"
    assert_match "agent-gc #{version}", shell_output("#{bin}/agent-gc --version")
    output = shell_output("#{bin}/agent-gc scan --home #{testpath} --json")
    parsed = JSON.parse(output)
    assert_equal 0, parsed["total_files"]
  end
end
