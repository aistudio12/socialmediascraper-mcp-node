class SocialmediascraperMcp < Formula
  desc "MCP stdio server for offline social-data request planning"
  homepage "https://socialmediascraper.org/"
  url "https://github.com/aistudio12/socialmediascraper-mcp-node/releases/download/v0.1.1/socialmediascraper-mcp-0.1.1.tgz"
  version "0.1.1"
  sha256 "98d24faf67114de1596645e40f5808fe514c0acec27a0b8c410aa735439fcc0e"
  license "MIT"

  depends_on "node"

  resource "dependency-lock" do
    url "https://raw.githubusercontent.com/aistudio12/socialmediascraper-mcp-node/bd8a209862a32f5e713006b0451aa5ee10a4c816/examples/homebrew/npm-shrinkwrap.json"
    version "0.1.1"
    sha256 "3668fd9e3a8b40dd516329dcb7929032765f7bdc87f00fb51d0c372895a0997f"
  end

  resource "mcp-smoke-test" do
    url "https://raw.githubusercontent.com/aistudio12/socialmediascraper-mcp-node/bd8a209862a32f5e713006b0451aa5ee10a4c816/examples/homebrew/smoke.cjs"
    version "0.1.1"
    sha256 "ee67d4e7e003aeb912f4c802261c9c9a1b1c4255033247529ee7df7c1798a74c"
  end

  allow_network_access! :build

  def install
    resource("dependency-lock").stage do
      buildpath.install "npm-shrinkwrap.json"
    end
    # std_npm_args repacks the source. The archive's explicit files allowlist
    # otherwise excludes this added lock, so it would not constrain install.
    package_json = JSON.parse((buildpath/"package.json").read)
    package_json.fetch("files") << "npm-shrinkwrap.json"
    (buildpath/"package.json").atomic_write JSON.pretty_generate(package_json) + "\n"
    system "npm", "install", "--omit=dev", *std_npm_args
    bin.install_symlink libexec.glob("bin/*")
    resource("mcp-smoke-test").stage do
      pkgshare.install "smoke.cjs"
    end
  end

  def caveats
    <<~EOS
      This third-party tap packages the v0.1.1 development archive.
      The command waits for MCP stdio input; it does not have a CLI help screen.
      Catalog/schema/preview tools need no provider key. Paid execution is
      disabled by default but can be enabled deliberately by an operator.
      Free MIT client software does not include free provider data.
      See https://socialmediascraper.org/docs before enabling paid execution.
    EOS
  end

  test do
    system formula_opt_bin("node")/"node", pkgshare/"smoke.cjs", bin/"socialmediascraper-mcp"
  end
end
