{ lib, pythonPackages, mermaid-cli, pandoc, makeWrapper }:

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

  nativeBuildInputs = [ makeWrapper ];

  nativeCheckInputs = with pythonPackages; [
    pytestCheckHook
    httpx
  ];

  pythonImportsCheck = [ "mrkview" ];

  postFixup = ''
    wrapProgram $out/bin/mrkview --prefix PATH : ${lib.makeBinPath [ mermaid-cli pandoc ]}
  '';

  meta = with lib; {
    description = "MRKutils browser-based GFM Markdown viewer";
    mainProgram = "mrkview";
    platforms = platforms.unix;
  };
}
