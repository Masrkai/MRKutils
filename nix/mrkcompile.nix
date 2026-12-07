{ lib, stdenv, makeWrapper, pandoc, typst, curl, mermaid-cli, coreutils, findutils, gnused, gnugrep }:

stdenv.mkDerivation {
  pname = "mrkcompile";
  version = "0.1.0";
  src = ../MRKcompile;

  nativeBuildInputs = [ makeWrapper ];

  dontBuild = true;

  installPhase = ''
    runHook preInstall
    mkdir -p "$out/share/mrkcompile" "$out/bin"
    cp -r compile "$out/share/mrkcompile/compile"
    chmod +x "$out/share/mrkcompile/compile/compile.sh" "$out/share/mrkcompile/compile/"*.sh
    makeWrapper "$out/share/mrkcompile/compile/compile.sh" "$out/bin/mrkcompile" \
      --prefix PATH : ${lib.makeBinPath [ pandoc typst curl mermaid-cli coreutils findutils gnused gnugrep ]}
    runHook postInstall
  '';

  meta = with lib; {
    description = "MRKutils Markdown-to-PDF compile pipeline (pandoc + typst + mermaid)";
    platforms = platforms.unix;
  };
}
