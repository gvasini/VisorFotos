#!/bin/bash
set -e

echo "==> Configurando entorno del usuario devuser..."

# Crear carpetas si no existen
mkdir -p ~/Pictures
mkdir -p ~/Downloads
mkdir -p ~/Documents
mkdir -p ~/Desktop
mkdir -p ~/DiskAux

# Instalar dependencias Python del proyecto (si existe requirements.txt)
if [ -f "requirements.txt" ]; then
    echo "==> Instalando dependencias Python..."
    pip install --user -r requirements.txt
fi

echo "==> setup.sh completado correctamente."
