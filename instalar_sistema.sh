#!/usr/bin/env bash
# Instala ferramentas do sistema que precisam de administrador (sudo).
# Uso: bash instalar_sistema.sh          (básico)
#      bash instalar_sistema.sh --latex  (inclui LaTeX, ~1 GB)
set -euo pipefail

echo ">> Atualizando lista de pacotes..."
sudo apt-get update

echo ">> Instalando Git, compiladores C/C++/Fortran e utilitários..."
sudo apt-get install -y git build-essential gfortran cmake \
    libopenblas-dev liblapack-dev wget gpg apt-transport-https

echo ">> Adicionando repositório oficial da Microsoft para o VSCode..."
wget -qO- https://packages.microsoft.com/keys/microsoft.asc \
    | gpg --dearmor | sudo tee /usr/share/keyrings/microsoft.gpg >/dev/null
echo "deb [arch=amd64 signed-by=/usr/share/keyrings/microsoft.gpg] https://packages.microsoft.com/repos/code stable main" \
    | sudo tee /etc/apt/sources.list.d/vscode.list >/dev/null
sudo apt-get update
sudo apt-get install -y code

if [[ "${1:-}" == "--latex" ]]; then
    echo ">> Instalando LaTeX (para relatórios e artigos)..."
    sudo apt-get install -y texlive-latex-extra texlive-lang-portuguese \
        texlive-science cm-super dvipng latexmk
fi

echo ">> Instalando extensões do VSCode (sem sudo)..."
for ext in ms-python.python ms-python.vscode-pylance ms-toolsai.jupyter \
           charliermarsh.ruff eamodio.gitlens; do
    code --install-extension "$ext" --force
done

echo
echo "Pronto! Versões instaladas:"
git --version
gcc --version | head -1
gfortran --version | head -1
code --version | head -1
