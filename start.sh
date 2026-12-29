#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
umask 077
export PYTHONUTF8=1 PYTHONNOUSERSITE=1
unset PYTHONHOME PYTHONPATH VIRTUAL_ENV
runtime="$PWD/.kashka-linux"
py="$runtime/venv/bin/python"
marker="$runtime/installed"
mkdir -p "$runtime"
fail() { printf 'Кашка: %s\n' "$*" >&2; exit 1; }
[[ -f bot.py && -f requirements.txt && -f model/config.json ]] || fail 'Распакуй проект целиком, включая папку model.'
version="cpu-311-$(sha256sum requirements.txt | cut -d ' ' -f1)"
if [[ ! -x "$py" || ! -f "$marker" || $(cat "$marker") != "$version" ]] ||
   ! "$py" -c 'import sys; assert sys.version_info[:2]==(3,11)' 2>/dev/null; then
    uv="$runtime/uv"
    if [[ ! -x "$uv" ]]; then
        case "$(uname -m)" in
            x86_64) hash=4ae93e0f148a18434cc094072547cec88912fc4a72b984183c7d0d0e9586cb5e ;;
            aarch64) hash=e9933d907fb9cd27d606d819bbded419f2844c0e2efc98225ecfa409288eb28d ;;
            *) fail 'Нужен Linux x86_64 или aarch64.' ;;
        esac
        echo 'Скачиваю установщик uv…'
        name="uv-$(uname -m)-unknown-linux-gnu"
        url="https://github.com/astral-sh/uv/releases/download/0.12.11/$name.tar.gz"
        tmp=$(mktemp -d "$runtime/download.XXXXXXXX")
        trap 'rm -f -- "$tmp/archive" "$tmp/uv"; rmdir -- "$tmp"' EXIT
        if command -v curl >/dev/null; then
            curl -fsSL --retry 3 --connect-timeout 20 "$url" -o "$tmp/archive"
        elif command -v wget >/dev/null; then
            wget -q -O "$tmp/archive" "$url"
        else
            fail 'Для загрузки установи curl или wget.'
        fi
        printf '%s  %s\n' "$hash" "$tmp/archive" | sha256sum -c - || fail 'Не совпала контрольная сумма uv.'
        tar -xzf "$tmp/archive" -C "$tmp" --strip-components=1 "$name/uv"
        chmod 700 "$tmp/uv"
        mv "$tmp/uv" "$uv"
        rm -f -- "$tmp/archive"
        rmdir -- "$tmp"
        trap - EXIT
    fi
    echo 'Подготавливаю Python 3.11 и библиотеки для CPU…'
    export UV_HTTP_TIMEOUT=120 UV_HTTP_CONNECT_TIMEOUT=30
    export UV_PYTHON_INSTALL_MIRROR="${UV_PYTHON_INSTALL_MIRROR:-https://github.com/astral-sh/python-build-standalone/releases/download}"
    if ! "$py" -c 'import sys; assert sys.version_info[:2]==(3,11)' 2>/dev/null; then
        "$uv" --no-config venv --python 3.11 "$runtime/venv" || fail 'Не удалось подготовить Python 3.11. Проверь доступ к GitHub и права на папку.'
    fi
    "$uv" --no-config pip install --python "$py" --torch-backend cpu -r requirements.txt || fail 'Ошибка установки. Проверь доступ к PyPI, download.pytorch.org и свободное место.'
    "$uv" --no-config pip check --python "$py"
    printf '%s\n' "$version" > "$marker"
fi
if [[ $# == 0 && ! -f config.txt && ( -z "${DISCORD_TOKEN:-}" || -z "${KASHKA_CHANNELS:-}" ) ]]; then
    exec "$py" -c 'from setup_kashka import settings; settings()'
fi
echo 'Запускаю Кашку…'
exec "$py" bot.py "$@"
