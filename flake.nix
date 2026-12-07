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
          mrkcompile = pkgs.callPackage ./nix/mrkcompile.nix { };
          mrkverify = pkgs.callPackage ./nix/mrkverify.nix { };
          mrkview = pkgs.callPackage ./nix/mrkview.nix { };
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

      devShells = forAllSystems (pkgs: {
        default = pkgs.mkShell {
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
        };
      });

      checks = forAllSystems (pkgs: {
        inherit (self.packages.${pkgs.system}) mrkcompile mrkverify mrkview;
      });
    };
}
