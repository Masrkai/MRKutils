{ lib, python3Packages }:

python3Packages.buildPythonApplication {
  pname = "mrkverify";
  version = "0.1.0";
  src = ../MRKverify;
  pyproject = true;

  build-system = [ python3Packages.hatchling ];

  dependencies = [ python3Packages.pyyaml ];

  nativeCheckInputs = [ python3Packages.pytestCheckHook ];

  pythonImportsCheck = [ "mrkverify" ];

  meta = with lib; {
    description = "MRKutils Markdown frontmatter validator";
    mainProgram = "mrkverify";
    platforms = platforms.unix;
  };
}
