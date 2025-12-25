#!/bin/bash

echo "Creando carpeta assets/icons/"
mkdir -p assets/icons

echo "Descargando iconos PNG estilo Material…"

curl -L -o assets/icons/folder.png \
  "https://img.icons8.com/material-rounded/32/000000/folder-invoices.png"

curl -L -o assets/icons/process.png \
  "https://img.icons8.com/material-rounded/32/000000/settings.png"

curl -L -o assets/icons/delete.png \
  "https://img.icons8.com/material-rounded/32/000000/delete-forever.png"

curl -L -o assets/icons/refresh.png \
  "https://img.icons8.com/material-rounded/32/000000/refresh.png"

curl -L -o assets/icons/exit.png \
  "https://img.icons8.com/material-rounded/32/000000/exit.png"

echo "Iconos descargados correctamente:"
ls -1 assets/icons
