{ lib, python3Packages }:

python3Packages.buildPythonApplication {
  pname = "mrkview";
  version = "0.1.0";
  src = ../MRKview;
  pyproject = true;

  build-system = [ python3Packages.hatchling ];

  dependencies = with python3Packages; [
    cmarkgfm
    fastapi
    pyyaml
    uvicorn
    watchfiles
  ];

  nativeCheckInputs = with python3Packages; [
    pytestCheckHook
    httpx
  ];

  pythonImportsCheck = [ "mrkview" ];

  meta = with lib; {
    description = "MRKutils browser-based GFM Markdown viewer";
    mainProgram = "mrkview";
    platforms = platforms.unix;
  };
}
