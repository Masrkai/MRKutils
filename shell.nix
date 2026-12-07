{ pkgs ? import <nixpkgs> { } }:

pkgs.mkShell {
  packages = [
    pkgs.pandoc
    pkgs.typst
    pkgs.curl
    pkgs.mermaid-cli
    pkgs.python311
    pkgs.uv
    pkgs.ruff
    pkgs.python311Packages.pytest
    pkgs.python311Packages.httpx
    pkgs.python311Packages.pyyaml
    pkgs.python311Packages.cmarkgfm
    pkgs.python311Packages.fastapi
    pkgs.python311Packages.uvicorn
    pkgs.python311Packages.watchfiles
  ];

  shellHook = ''
    echo "MRKutils dev shell: pandoc/typst/mermaid-cli/python/uv available"
  '';
}
