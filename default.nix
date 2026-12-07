{ pkgs ? import <nixpkgs> { } }:

let
  py = import ./nix/python.nix { inherit pkgs; };
  packages = {
    mrkcompile = pkgs.callPackage ./nix/mrkcompile.nix { };
    mrkverify = pkgs.callPackage ./nix/mrkverify.nix { pythonPackages = py.packages; };
    mrkview = pkgs.callPackage ./nix/mrkview.nix { pythonPackages = py.packages; };
    default = pkgs.symlinkJoin {
      name = "mrkutils";
      paths = [ packages.mrkcompile packages.mrkverify packages.mrkview ];
      meta.description = "MRKutils bundle (mrkcompile + mrkverify + mrkview)";
    };
  };
in
packages.default // packages
