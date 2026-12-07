{ lib, pythonPackages }:

pythonPackages.buildPythonApplication {
  pname = "mrkverify";
  version = "0.1.0";
  src = ../MRKverify;
  pyproject = true;

  build-system = [ pythonPackages.hatchling ];

  dependencies = [ pythonPackages.pyyaml ];

  nativeCheckInputs = [ pythonPackages.pytestCheckHook ];

  pythonImportsCheck = [ "mrkverify" ];

  meta = with lib; {
    description = "MRKutils Markdown frontmatter validator";
    mainProgram = "mrkverify";
    platforms = platforms.unix;
  };
}
