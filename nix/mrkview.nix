{ lib, pythonPackages }:

pythonPackages.buildPythonApplication {
  pname = "mrkview";
  version = "0.1.0";
  src = ../MRKview;
  pyproject = true;

  build-system = [ pythonPackages.hatchling ];

  dependencies = with pythonPackages; [
    cmarkgfm
    fastapi
    pyyaml
    uvicorn
    watchfiles
  ];

  nativeCheckInputs = with pythonPackages; [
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
