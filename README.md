# PTX BLE для Home Assistant

Локальная интеграция для пульта PTX X6 с четырьмя кнопками и нажимаемым регулятором. Принимает MiBeacon через настроенную интеграцию Bluetooth. Не требует GATT, MQTT, облака, специальных лямбд.

## Проверенная модель — PTX-X6-QMIMB

Белый накладной пульт (диммер) PTX X6 (贴装版), четыре кнопки и нажимаемый поворотный регулятор. Модель и артикул сверены с заводской этикеткой. Совместимость с другими вариантами PTX не проверялась.

| Идентификатор | Значение |
|---|---|
| Бренд на упаковке | ptxzn |
| Модель | `PTX-X6-QMIMB` |
| SKU | `PTX06000830` |
| EAN-13 | `6974968624087` |
| Связь и питание | Bluetooth 5.0 BLE, CR2032 (3 В) |
| Название в каталоге | PTX 无线情景旋钮开关 |
| Модель Xiaomi / Mi Home | [`090615.remote.x6xnsw`](https://home.miot-spec.com/s/090615.remote.x6xnsw) |
| MiBeacon Product ID | `0x2C09` (11273), байты `09 2C` |

Для проверки совместимости сравните Product ID. Цвет и вариант крепления по BLE определить нельзя.

<img src="docs/ptx-x6-qmimb.jpg" width="520" alt="Упаковка ptxzn PTX-X6-QMIMB с заводской маркировкой и скрытым серийным номером">

## Установка

1. Проверьте в «Настройки → Устройства и службы → Bluetooth», что HA видит хотя бы один сканер. Для PTX подходит пассивный ESPHome Bluetooth Proxy.
2. Скачайте ZIP через **Code → Download ZIP** в [репозитории](https://github.com/syjet/ptx_ble) и распакуйте его.
3. Откройте каталог HA с файлом `configuration.yaml`. Создайте в нём `custom_components`, если его ещё нет. Скопируйте туда папку `ptx_ble` из распакованного `custom_components`. Убедитесь, что получился путь `/config/custom_components/ptx_ble/manifest.json`. Изменять YAML не нужно.
4. Перезапустите HA после установки файлов. В разделе «Настройки → Устройства и службы → Добавить интеграцию» выберите PTX BLE. Укажите MAC пульта и его собственный 16-байтный MiBeacon bindkey в виде 32 шестнадцатеричных цифр. Форма проверяет формат. Подлинность проверяется при поступлении пакета. Ключ хранится в записи конфигурации HA.
5. Проверьте обновления пяти сущностей event. Дедупликация действует внутри PTX BLE.

## Автоматизации

Кнопки 1–4 публикуют `press`. Диммер публикует `press`, `rotate_left` и `rotate_right`. Атрибут counter — составной номер кадра. Знак direction равен −1 для поворота влево и +1 для поворота вправо. Число физических щелчков неизвестно.

Пример для HA 2026.12. Подставьте ID сущности диммера и светильника из HA. Для последовательной обработки используется queued.

```yaml
mode: queued
triggers:
  - trigger: event.received
    target:
      entity_id: event.ptx_dial
    options:
      event_type:
        - rotate_right
actions:
  - action: light.turn_on
    target:
      entity_id: light.example
    data:
      brightness_step_pct: 5
```

## Диагностика

В меню интеграции включите отладочное журналирование. Журнал показывает источник, RSSI, результат и счётчики. Выгрузка диагностики содержит только агрегированные счётчики с момента загрузки. Рост invalid_tag указывает на ошибку аутентификации, проверьте ключ. ignored включает короткие пакеты и посторонние форматы, unknown — неизвестные объекты после аутентификации, duplicate — копии, event — команды декодера.

Подписка через [Bluetooth API](https://contributors.home-assistant.io/core/integrations/bluetooth/) ограничена адресом пульта. async_register_advertisement_callback получает пакеты со всех сканеров. При наличии raw разбирается конкретный пакет. Если raw отсутствует, используется service_data, которая может объединять данные нескольких пакетов. В старых HA используется async_register_callback с connectable=False и PASSIVE. В этом режиме HA может сам отсеять часть объявлений. Публикация через [EventEntity](https://contributors.home-assistant.io/core/entities/event/).

[Протокол и опыты](PROTOCOL.md) · [Требования HACS](https://www.hacs.xyz/docs/publish/integration/)

## Проверки

Python с cryptography. Команда `python -m unittest discover -s tests -v` проверяет расшифрованные объекты, повреждения, повторы и имитацию API двух прокси. Приватный тест требует исходной записи research/capture.jsonl и PTX_BINDKEY. Локальный запуск `python research/test_local.py` читает PTX_BINDKEY или извлекает ключ из резервной копии YAML старого декодера (путь задаётся PTX_LEGACY_YAML). Файлы JSONL исключены из Git. Не публикуйте запись, ключ или конфигурацию ESPHome.
