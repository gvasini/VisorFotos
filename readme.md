# Visor de Fotos en Python

Este proyecto es un visor de fotos simple y funcional desarrollado en Python.  
Permite visualizar imágenes en formato mosaico, navegar entre páginas y seleccionar fotos mediante checkbox o barra espaciadora.

## Características principales
- **Vista en mosaico** de 20–30 imágenes por página.
- **Miniaturas redimensionadas** para una visualización clara.
- **Selección de fotos** mediante checkbox o barra espaciadora.
- **Navegación por páginas** usando las teclas ← y →.
- **Compatibilidad con Debian 13**.
- **Estructura del proyecto organizada** para facilitar mantenimiento y mejoras.

---

## Estructura del proyecto


- `src/` contiene el código fuente.
- `assets/` puede almacenar imágenes de prueba.
- `config/` se usará para configuraciones futuras.
- `logs/` almacenará registros si se implementan.
- `venv/` es el entorno virtual del proyecto.

---

## Requisitos

- Python 3.9 o superior
- Tkinter (normalmente ya incluido en Debian)
- Pillow (para manejar imágenes)

---

## Instalación en Debian 13

### 1. Instalar dependencias del sistema
```bash
sudo apt update
sudo apt install python3-venv python3-pip python3-tk -y
