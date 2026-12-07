{ pkgs }:

let
  # Single source of truth: change this attribute to move every Nix Python consumer.
  pythonAttr = "python313";
  pythonPackages = pkgs."${pythonAttr}Packages";
in
{
  interpreter = pythonPackages.python;
  packages = pythonPackages;
}
