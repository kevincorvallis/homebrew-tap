class AgentGc < Formula
  desc "APFS-aware storage scanner and surgical garbage collector for AI coding agents"
  homepage "https://github.com/kevincorvallis/agent-gc"
  license "MIT"

  if Hardware::CPU.arm?
    url "https://github.com/kevincorvallis/agent-gc/releases/download/v0.1.2/agent-gc-v0.1.2-aarch64-apple-darwin.tar.gz"
    sha256 "954c0e4b2f826df0b0cda86f02ca22d9d92633ac9d20db590a2f7a1454d6d66f"
  else
    url "https://github.com/kevincorvallis/agent-gc/releases/download/v0.1.2/agent-gc-v0.1.2-x86_64-apple-darwin.tar.gz"
    sha256 "55fb59edf5b0e24ccdc239cf919a76fae4589504d51f5edce5c54c379c96f6bb"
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
