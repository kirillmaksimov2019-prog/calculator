#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
BRANCH="${1:-master}"
INSTALL_DIR="${2:-$LOCALAPPDATA/Programs/Calculator}"

echo "[1/5] Загрузка актуального состояния с сервера..."
if [ "$(git branch --show-current)" != "$BRANCH" ]; then
  echo "Сначала переключитесь на ветку $BRANCH" >&2
  exit 1
fi
git pull --ff-only origin "$BRANCH"

PYTHON=python
if [ -f build/venv/Scripts/python.exe ]; then
  PYTHON=build/venv/Scripts/python.exe
fi

echo "[2/5] Проверка синтаксиса проекта и тестов..."
"$PYTHON" -m py_compile calculator.py gui.py test_calculator.py test_gui.py

echo "[3/5] Выполнение unittest..."
"$PYTHON" -m unittest discover -v

echo "[4/5] Создание установщика..."
"$PYTHON" -m PyInstaller --noconfirm --onefile --windowed --name calculator gui.py
if command -v iscc >/dev/null 2>&1; then
  iscc installer.iss
elif [ -f build/tools/InnoSetup/ISCC.exe ]; then
  build/tools/InnoSetup/ISCC.exe installer.iss
else
  echo "Добавьте ISCC.exe из Inno Setup в PATH" >&2
  exit 1
fi

echo "[5/5] Установка приложения..."
INSTALL_DIR=$("$PYTHON" -c 'import os, sys; print(os.path.abspath(sys.argv[1]))' "$INSTALL_DIR")
# Git Bash должен передать ключи Inno Setup без преобразования в пути.
MSYS2_ARG_CONV_EXCL='*' installer_out/calculator_setup.exe \
  /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /NOICONS "/DIR=$INSTALL_DIR"
cmp dist/calculator.exe "$INSTALL_DIR/calculator.exe"
echo "Готово: установлено в $INSTALL_DIR"
