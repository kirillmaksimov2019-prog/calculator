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

echo "[2/5] Подготовка окружения и проверка синтаксиса проекта и тестов..."
PYTHON=build/venv/Scripts/python.exe
if [ ! -f "$PYTHON" ]; then
  python -m venv build/venv
fi
"$PYTHON" -m pip install --disable-pip-version-check PyInstaller==6.22.3
"$PYTHON" -m py_compile calculator.py gui.py test_calculator.py test_gui.py

echo "[3/5] Выполнение unittest..."
"$PYTHON" -m unittest discover -v

echo "[4/5] Создание установщика..."
"$PYTHON" -m PyInstaller --noconfirm --onefile --windowed --name calculator gui.py
ISCC=$(command -v iscc || true)
if [ -z "$ISCC" ]; then
  for dir in "build/tools/InnoSetup" "$LOCALAPPDATA/Programs/Inno Setup 6" \
             "C:/Program Files (x86)/Inno Setup 6" "C:/Program Files/Inno Setup 6" \
             "$LOCALAPPDATA/Programs/Inno Setup 7" "C:/Program Files/Inno Setup 7" \
             "C:/Program Files (x86)/Inno Setup 7"; do
    if [ -f "$dir/ISCC.exe" ]; then
      ISCC="$dir/ISCC.exe"
      break
    fi
  done
fi
if [ -z "$ISCC" ]; then
  echo "Установите Inno Setup или добавьте ISCC.exe в PATH" >&2
  exit 1
fi
"$ISCC" installer.iss

echo "[5/5] Установка приложения..."
INSTALL_DIR=$("$PYTHON" -c 'import os, sys; print(os.path.abspath(sys.argv[1]))' "$INSTALL_DIR")
# Git Bash должен передать ключи Inno Setup без преобразования в пути.
MSYS2_ARG_CONV_EXCL='*' installer_out/calculator_setup.exe \
  /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /NOICONS "/DIR=$INSTALL_DIR"
cmp dist/calculator.exe "$INSTALL_DIR/calculator.exe"
echo "Готово: установлено в $INSTALL_DIR"
