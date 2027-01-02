# LogArchFit by ITVERD

LogArchFit измеряет, сколько места, времени, процессорных секунд и памяти
требуют gzip, Zstandard и LZ4 на ваших логах. Подходящие профили сравниваются
с gzip уровня 6. Для выбранного профиля gzip или Zstandard можно получить
черновик конфигурации logrotate.

[English README](README.md) · [Методика](docs/METHODOLOGY.ru.md) ·
[Сравнение](docs/COMPETITORS.md) · [Отчёт о готовности](docs/RELEASE_REVIEW.md)

## Установка из PyPI

После появления [версии 0.1.0 на PyPI](https://pypi.org/project/logarchfit/0.1.0/)
установите CLI в виртуальном окружении Python 3.11–3.14 на Linux или macOS.
Дополнение `codecs` добавляет Zstandard и LZ4.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install 'logarchfit[codecs]==0.1.0'
logarchfit --help
```

Wheel и его контрольная сумма SHA-256 также доступны в [релизе на GitHub](https://github.com/ITVERD/LogArchFit/releases/tag/v0.1.0).

## Локальный запуск

Нужны Python 3.11–3.14, Linux или macOS и обычная учётная запись.
В каталоге версии 0.1.0 установите CLI и сгенерируйте тестовые данные.
В [демонстрации](docs/DEMO.md) весь цикл выполняется одной командой.

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install '.[codecs]'
python scripts/generate_data.py workloads --mib 4
logarchfit benchmark workloads/synthetic.jsonl > benchmark.json
logarchfit recommend benchmark.json --max-wall-s 2 --max-restore-s 1 --max-rss-mib 96
logarchfit report benchmark.json --format csv > metrics.csv
logarchfit report benchmark.json --format csv --raw > trials.csv
```

Локальный wheel можно установить через pip или pipx. Для установки без дополнительных кодеков укажите `--profiles gzip:1 gzip:6 gzip:9`.
На вход подавайте стабильный файл после ротации. Путь до файла должен состоять
из обычных компонентов без символических ссылок. В отчёте остаются числовые
метрики, настройки прогона и сведения о системе. Имя файла, строки и хеш выборки
в отчёт не попадают. Размеры и время могут раскрывать особенности нагрузки.

Пример оценки для 5 GiB сырых логов в день, хранения 30 дней и цены
0,02 условной денежной единицы за GiB в месяц:

```sh
logarchfit recommend benchmark.json --daily-bytes 5368709120 --retention-days 30 \
  --price-per-gib-month 0.02 --format csv
```

## Черновик logrotate

```sh
logarchfit benchmark workloads/synthetic.log --profiles gzip:6 zstd:3 > policy-benchmark.json
logarchfit policy policy-benchmark.json --log-path /var/log/example/app.log --rotate 14
```

Перед применением проверьте абсолютные пути к утилитам, наследуемые настройки
logrotate и механизм переоткрытия файла приложением. Команда печатает блок
конфигурации. Код завершения `0` означает успех, `2` – ошибку ввода или
неподдерживаемый черновик, `3` – неполный бенчмарк с сохранённым отчётом,
`4` – отсутствие подходящего профиля.

## Контейнер

В [образе GHCR](https://github.com/orgs/ITVERD/packages/container/package/logarchfit)
предусмотрены варианты для Linux amd64 и arm64. После открытия пакета Docker
автоматически выберет архитектуру хоста.

```sh
docker pull ghcr.io/itverd/logarchfit:0.1.0
docker run --rm --network none --read-only ghcr.io/itverd/logarchfit:0.1.0 --help
```

Образ также можно собрать из исходников через Compose.

```sh
docker compose build
docker compose run --rm logarchfit benchmark /data/synthetic.jsonl --mode file-io
```

Минимальный образ Python рассчитан на Linux amd64 и arm64. Compose запускает процесс без root и без сети, с каталогом входных данных
и корневой ФС только для чтения. `LOGARCHFIT_INPUT` задаёт каталог с файлами,
доступными процессу на чтение. Режим `file-io` использует ограниченный `/tmp`.

Лицензия Apache 2.0. [LICENSE](LICENSE) · [Сторонние компоненты](THIRD_PARTY_NOTICES.md)
