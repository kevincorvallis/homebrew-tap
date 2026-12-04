class AgentGc < Formula
  desc "APFS-aware storage scanner and surgical garbage collector for AI coding agents"
  homepage "https://github.com/kevincorvallis/agent-gc"
  license "MIT"

  if Hardware::CPU.arm?
    url "https://github.com/kevincorvallis/agent-gc/releases/download/v0.1.1/agent-gc-v0.1.1-aarch64-apple-darwin.tar.gz"
    sha256 "0ad0aee78467b1e385cc61ede5dd700a099749874f03a6096dd41b1d67e4898b"
  else
    url "https://github.com/kevincorvallis/agent-gc/releases/download/v0.1.1/agent-gc-v0.1.1-x86_64-apple-darwin.tar.gz"
    sha256 "5627fed433098bcb17bccf8c7b2b1bf7740fdb86ebc6ca336e1378db7e50c61d"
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
