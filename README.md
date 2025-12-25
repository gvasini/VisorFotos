# VisorFotos

Visor de imágenes desarrollado en Python y PyQt5, diseñado para funcionar dentro de un Dev Container reproducible basado en Debian 12.  
El entorno está optimizado para portabilidad, estabilidad y facilidad de uso tanto en Linux como en Windows.

---

## 🚀 Requisitos

- Visual Studio Code
- Extensión: Dev Containers
- Docker instalado y funcionando

---

## 🧱 Estructura del entorno

El proyecto utiliza:

- Dev Container basado en Debian 12
- Entorno virtual `.venv`
- PyQt5 instalado vía apt (bindings nativos del sistema)
- Dependencias Python instaladas desde `requirements.txt`
- Script de setup automático ejecutado al crear el contenedor

---

## 🔧 Configuración automática

Al abrir el proyecto en VS Code y reconstruir el Dev Container, se ejecuta automáticamente:

---

## 🖼 Captura de pantalla

_(Ejemplo de la aplicación en ejecución)_

![VisorFotos en ejecución](docs/screenshots.png)

---

## 📝 Notas técnicas

- PyQt5 no se instala vía pip en Debian 12; se usa la versión del sistema.
- El archivo `.venv/lib/python3.11/site-packages/debian.pth` permite que el entorno virtual vea los módulos nativos.
- El Dev Container está configurado para soportar aplicaciones gráficas vía X11.
- El entorno es portable entre Linux y Windows siempre que se use VS Code + Dev Containers.

---

## 🎯 Objetivo

Mantener un entorno de desarrollo **estable, reproducible y portable**, con un flujo de trabajo limpio y profesional para el desarrollo de aplicaciones PyQt5.