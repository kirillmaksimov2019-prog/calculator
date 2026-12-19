#!/usr/bin/env bash
set -euo pipefail

BRANCH="${1:-master}"
INSTALL_DIR="${2:-$LOCALAPPDATA/Programs/Calculator}"

echo "[1/5] Загрузка актуального состояния с сервера..."
git fetch origin
git pull --ff-only origin "$BRANCH"

echo "[2/5] Проверка синтаксиса проекта и тестов..."
py -m py_compile calculator.py gui.py test_calculator.py test_gui.py

echo "[3/5] Выполнение unittest..."
py -m unittest discover -v

echo "[4/5] Создание установщика..."
py -m PyInstaller --noconfirm --onefile --windowed --name calculator gui.py
mkdir -p installer_out
if command -v iscc >/dev/null 2>&1; then
  iscc installer.iss
else
  cp dist/calculator.exe installer_out/calculator_setup.exe
fi

echo "[5/5] Установка приложения..."
mkdir -p "$INSTALL_DIR"
cp dist/calculator.exe "$INSTALL_DIR/calculator.exe"
cp installer_out/calculator_setup.exe "$INSTALL_DIR/calculator_setup.exe"
echo "Готово: установлено в $INSTALL_DIR"
