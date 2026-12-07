{
  description = "MRKutils - Markdown utilities (compile/view/verify)";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  };

  outputs = { self, nixpkgs }:
    let
      # x86_64-darwin is dropped by newer nixpkgs; keep common supported systems.
      systems = [ "x86_64-linux" "aarch64-linux" "aarch64-darwin" ];
      forAllSystems = f: nixpkgs.lib.genAttrs systems (system: f (import nixpkgs { inherit system; }));
    in
    {
      packages = forAllSystems (pkgs:
        let
          py = import ./nix/python.nix { inherit pkgs; };
          mrkcompile = pkgs.callPackage ./nix/mrkcompile.nix { };
          mrkverify = pkgs.callPackage ./nix/mrkverify.nix { pythonPackages = py.packages; };
          mrkview = pkgs.callPackage ./nix/mrkview.nix { pythonPackages = py.packages; };
        in
        {
          inherit mrkcompile mrkverify mrkview;
          default = pkgs.symlinkJoin {
            name = "mrkutils";
            paths = [ mrkcompile mrkverify mrkview ];
            meta.description = "MRKutils bundle (mrkcompile + mrkverify + mrkview)";
          };
        });

      apps = forAllSystems (pkgs:
        let
          mkApp = pkg: program: {
            type = "app";
            program = "${pkg}/bin/${program}";
          };
          system = pkgs.stdenv.hostPlatform.system;
        in
        {
          mrkcompile = mkApp self.packages.${system}.mrkcompile "mrkcompile";
          mrkverify = mkApp self.packages.${system}.mrkverify "mrkverify";
          mrkview = mkApp self.packages.${system}.mrkview "mrkview";
          default = mkApp self.packages.${system}.mrkverify "mrkverify";
        });

      devShells = forAllSystems (pkgs:
        let
          py = import ./nix/python.nix { inherit pkgs; };
        in
        {
          default = pkgs.mkShell {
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
          };
        });

      checks = forAllSystems (pkgs: {
        inherit (self.packages.${pkgs.system}) mrkcompile mrkverify mrkview;
      });
    };
}
