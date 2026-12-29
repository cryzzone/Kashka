import hashlib
import os
from pathlib import Path
import re
import tempfile
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
SETTINGS = ROOT / "config.txt"
MODEL = ROOT / "model" / "model.safetensors"
SIZE = 1423517184
SHA = "7455eeb6b1e9ac856a68a308afbf5f6ace0ed2daa32c8418dfc037b61eae2be8"
URL = ("https://media.githubusercontent.com/media/cryzzone/Kashka/"
       "b424f2ba38e5129ea97ad9829b63dc25eba37318/model/model.safetensors")
TEMPLATE = """# Настройки Кашки. Не отправляй этот файл другим людям!
# Вставь Bot Token после знака = без кавычек, в одну строку.
DISCORD_TOKEN=

# Вставь ID текстового канала после =. Несколько ID разделяй запятыми.
KASHKA_CHANNELS=

# Сохрани файл (Ctrl+S), закрой его и вернись в окно запуска.
"""


def settings():
    if not SETTINGS.exists() and not all(os.getenv(k) for k in ("DISCORD_TOKEN","KASHKA_CHANNELS")):
        with SETTINGS.open("x", encoding="utf-8-sig") as file:
            file.write(TEMPLATE)
        if os.name != "nt":
            print("Создан config.txt. Заполни DISCORD_TOKEN и KASHKA_CHANNELS, сохрани и снова выполни bash start.sh.")
            raise SystemExit(0)
        if os.name == "nt":
            print("Заполни config.txt и сохрани его. Не показывай токен другим людям.")
            try:
                os.startfile(str(SETTINGS))
            except OSError:
                print("Открой config.txt в Блокноте.")
            input("После сохранения нажми Enter здесь > ")
    values = {}
    if SETTINGS.exists():
        for line in SETTINGS.read_text(encoding="utf-8-sig").splitlines():
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            key, sep, value = line.partition("=")
            key = key.strip()
            if not sep or key not in ("DISCORD_TOKEN","KASHKA_CHANNELS") or key in values:
                raise SystemExit("Ошибка config.txt. Оставь по одной строке DISCORD_TOKEN= и KASHKA_CHANNELS=.")
            values[key] = value.strip()
    token = (os.getenv("DISCORD_TOKEN") or values.get("DISCORD_TOKEN","")).strip()
    raw = os.getenv("KASHKA_CHANNELS") or values.get("KASHKA_CHANNELS","")
    if not token or re.search(r"""[\s'"]""",token):
        raise SystemExit("В config.txt вставь Bot Token после DISCORD_TOKEN= без кавычек и пробелов.")
    if not re.fullmatch(r"\s*[1-9][0-9]{15,19}(?:\s*,\s*[1-9][0-9]{15,19})*\s*",raw):
        raise SystemExit("В config.txt укажи числовые ID текстовых каналов после KASHKA_CHANNELS= через запятую.")
    return token, {int(item) for item in raw.split(",")}


def valid(path):
    if not path.is_file() or path.stat().st_size != SIZE:
        return False
    with path.open("rb") as file:
        return hashlib.file_digest(file,"sha256").hexdigest() == SHA


def ensure_model():
    print("Проверяю файл модели…",flush=True)
    if valid(MODEL):
        return
    if not (MODEL.parent / "config.json").is_file():
        raise SystemExit("Нет папки model с настройками. Распакуй весь архив целиком.")
    backup = None
    if MODEL.exists():
        with MODEL.open("rb") as file:
            pointer = file.read(64).startswith(b"version https://git-lfs.github.com/spec/")
        if not pointer:
            backup = MODEL.with_suffix(".safetensors.bak")
            if backup.exists():
                raise SystemExit("Модель повреждена. Перемести старый файл model.safetensors.bak из model и повтори запуск.")
    print("Загружаю модель с GitHub (1,42 ГБ). Не закрывай окно.",flush=True)
    tmp = None
    try:
        with urlopen(URL, timeout=60) as response, tempfile.NamedTemporaryFile(
                dir=MODEL.parent, suffix=".part", delete=False) as out:
            tmp = Path(out.name)
            size = 0
            while chunk := response.read(2**20):
                size += len(chunk)
                if size > SIZE:
                    raise SystemExit("Размер скачанной модели не совпадает. Запуск отменён.")
                out.write(chunk)
                if size % (16*2**20) == 0:
                    print(f"\rЗагрузка {size*100//SIZE}%",end="",flush=True)
        if not valid(tmp):
            raise SystemExit("Проверка скачанной модели не пройдена. Повтори запуск или скачай файл по ссылке из README.")
        if backup is not None:
            MODEL.rename(backup)
        tmp.replace(MODEL)
        print("\rМодель готова. 100%")
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)

if __name__ == "__main__":
    import subprocess
    import sys

    marker = ROOT / ".venv" / "installed"
    requirements = ROOT / "requirements.txt"
    version = hashlib.sha256(requirements.read_bytes()).hexdigest()
    if not marker.exists() or marker.read_bytes() != version.encode():
        print("Установка библиотек. Первый запуск может занять несколько минут.", flush=True)
        result = subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(requirements)])
        if result.returncode:
            raise SystemExit("Не удалось установить библиотеки. Проверь интернет и свободное место.")
        marker.write_bytes(version.encode())
