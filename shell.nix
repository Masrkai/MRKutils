{ pkgs ? import <nixpkgs> { } }:

let
  py = import ./nix/python.nix { inherit pkgs; };
in

pkgs.mkShell {
  packages = [
    pkgs.pandoc
    pkgs.typst
    pkgs.curl
    pkgs.mermaid-cli
    py.interpreter
    pkgs.uv
    pkgs.ruff
    py.packages.pytest
    py.packages.httpx
    py.packages.pyyaml
    py.packages.cmarkgfm
    py.packages.fastapi
    py.packages.uvicorn
    py.packages.watchfiles
  ];

  shellHook = ''
    echo "MRKutils dev shell: pandoc/typst/mermaid-cli/python/uv available"
  '';
}
