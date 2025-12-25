FROM debian:12

# Configurar locales UTF-8
RUN apt-get update -y && \
    apt-get install -y locales && \
    sed -i 's/# es_ES.UTF-8 UTF-8/es_ES.UTF-8 UTF-8/' /etc/locale.gen && \
    locale-gen es_ES.UTF-8

ENV LANG=es_ES.UTF-8
ENV LANGUAGE=es_ES:es
ENV LC_ALL=es_ES.UTF-8

# Instalar dependencias del sistema
RUN apt-get update -y && \
    apt-get install -y \
        python3-venv \
        python3-pip \
        python3-wheel \
        python3-pyqt5 \
        python3-pyqt5.qtsvg \
        python3-pyqt5.qtquick \
        python3-pyqt5.qtwebengine \
        git \
        nano \
        build-essential \
        libgl1 \
        libxkbcommon-x11-0 \
        libxcb-icccm4 \
        libxcb-image0 \
        libxcb-keysyms1 \
        libxcb-render-util0 \
        libxcb-xinerama0 \
        libxcb-shape0 \
        libxcb-randr0 \
        libxcb-xfixes0 \
        libxcb-sync1 \
        libxcb-xkb1 \
        x11-apps && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*
