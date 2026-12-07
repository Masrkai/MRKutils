{ pkgs ? import <nixpkgs> { } }:

let
  packages = {
    mrkcompile = pkgs.callPackage ./nix/mrkcompile.nix { };
    mrkverify = pkgs.callPackage ./nix/mrkverify.nix { };
    mrkview = pkgs.callPackage ./nix/mrkview.nix { };
    default = pkgs.symlinkJoin {
      name = "mrkutils";
      paths = [ packages.mrkcompile packages.mrkverify packages.mrkview ];
      meta.description = "MRKutils bundle (mrkcompile + mrkverify + mrkview)";
    };
  };
in
packages.default // packages
