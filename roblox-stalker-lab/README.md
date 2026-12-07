# Лаборатория X-18 / X-16 — локация для Roblox Studio

Тёмная подземная лаборатория в духе S.T.A.L.K.E.R.: бетонные коридоры, ржавые трубы, мигающие лампы, двери с кодовыми замками, столы с документами, аномальные зоны, туман и гул.

Вся локация **строится кодом из Part'ов** при запуске игры: ничего расставлять руками не нужно. Достаточно положить 9 скриптов в нужные места (см. ниже).

- Схема и размеры помещений: [`docs/MAP.md`](docs/MAP.md)
- Единый конфиг (размеры, двери, коды, лампы, аномалии, свет, звуки): `src/ReplicatedStorage/LabLayout.lua`

## Что внутри

```
roblox-stalker-lab/
├── docs/MAP.md                      карта, размеры в studs, двери, коды
├── src/
│   ├── ReplicatedStorage/
│   │   └── LabLayout.lua            ModuleScript, конфиг
│   ├── ServerScriptService/
│   │   ├── BuildLab.server.lua      строит локацию
│   │   ├── LampFlicker.server.lua   мигающий свет
│   │   ├── DoorController.server.lua двери и проверка кодов
│   │   ├── LabAtmosphere.server.lua освещение, туман, постэффекты
│   │   ├── PlayerSpawn.server.lua   спавн во входе, зона выхода
│   │   └── Anomalies.server.lua     аномальные зоны
│   └── StarterPlayerScripts/
│       ├── KeypadClient.client.lua  экран ввода кода
│       └── LabAudio.client.lua      шаги, гул, капли
├── models/                          8 моделей .obj (необязательные)
└── tools/generate_models.py         генератор моделей
```

## Импорт в Studio: пошагово

### 1. Создайте пустой плейс

1. Studio → **New** → шаблон **Baseplate**.
2. Удалите **Baseplate** из Workspace: его верхняя грань на `Y = 0` совпадает с полом локации, и пол может мерцать. Чужие **SpawnLocation** удалять не обязательно: `PlayerSpawn` сам их отключает.

### 2. Положите скрипты

Тип скрипта важен. В Explorer создайте объект нужного типа (правый клик по контейнеру → **Insert Object**), назовите **точно так, как указано**, и вставьте в него содержимое файла.

| Файл | Тип объекта | Куда положить | Имя в Studio |
|------|-------------|---------------|--------------|
| `LabLayout.lua` | **ModuleScript** | `ReplicatedStorage` | `LabLayout` |
| `BuildLab.server.lua` | **Script** | `ServerScriptService` | `BuildLab` |
| `LampFlicker.server.lua` | **Script** | `ServerScriptService` | `LampFlicker` |
| `DoorController.server.lua` | **Script** | `ServerScriptService` | `DoorController` |
| `LabAtmosphere.server.lua` | **Script** | `ServerScriptService` | `LabAtmosphere` |
| `PlayerSpawn.server.lua` | **Script** | `ServerScriptService` | `PlayerSpawn` |
| `Anomalies.server.lua` | **Script** | `ServerScriptService` | `Anomalies` |
| `KeypadClient.client.lua` | **LocalScript** | `StarterPlayer` → `StarterPlayerScripts` | `KeypadClient` |
| `LabAudio.client.lua` | **LocalScript** | `StarterPlayer` → `StarterPlayerScripts` | `LabAudio` |

Итоговая иерархия:

```
ReplicatedStorage
└── LabLayout (ModuleScript)
ServerScriptService
├── BuildLab, LampFlicker, DoorController
└── LabAtmosphere, PlayerSpawn, Anomalies
StarterPlayer
└── StarterPlayerScripts
    ├── KeypadClient (LocalScript)
    └── LabAudio (LocalScript)
```

Порядок вставки не важен: остальные скрипты сами ждут, пока `BuildLab` создаст `Workspace/StalkerLab`.

### 3. Освещение (Lighting)

Руками настраивать **не нужно**: `LabAtmosphere` выставляет всё при запуске игры. Значения для справки (если захотите настроить в редакторе заранее):

| Свойство Lighting | Значение |
|-------------------|----------|
| Ambient | `6, 7, 8` |
| OutdoorAmbient | `0, 0, 0` |
| Brightness | `0` |
| ClockTime | `0` |
| EnvironmentDiffuseScale / EnvironmentSpecularScale | `0` / `0` |
| FogColor | `12, 16, 14` |
| FogStart / FogEnd | `8` / `90` |
| GlobalShadows | включено |

Постэффекты (создаются автоматически): **ColorCorrection** (Brightness −0.04, Contrast 0.15, Saturation −0.35, Tint `215, 235, 220`), **Bloom** (Intensity 0.35, Size 20, Threshold 1.1), **Blur** (Size 0). Небо и Atmosphere удаляются.

Значения света и тумана меняются в `LabLayout.lua` → `Layout.Lighting`.

### 4. Запуск

Нажмите **Play** (F5). Игрок появляется во входном помещении, лицом к двери D1. Локация строится из Part'ов, в Workspace появляется папка `StalkerLab` (Shell, Doors, Lamps, Props, Decor).

### 5. Прохождение

1. Из **Входа** по **Коридору** в **Главный зал** (двери D1 и D2 без кода: подойдите к панели рядом с дверью и удерживайте `E` около 0.2 с).
2. В зале на столе документ с кодом лаборатории → дверь D3.
3. В лаборатории документ с кодом серверной → дверь D4.
4. В серверной документ с кодом выхода → дверь D5.
5. Касание зоны выхода возвращает игрока на спавн.

Коды хранятся в `LabLayout.lua` (`Layout.Doors[...].code` и текст документов в `Layout.Tables[...].doc`). Если меняете код, поменяйте и текст документа. Код проверяется только на сервере.

## Модели `.obj` (необязательно)

Папка `models/` содержит 8 моделей: `wall_concrete`, `wall_doorway`, `door_panel`, `pipe_straight`, `pipe_elbow`, `table`, `lamp`, `server_rack`. Размеры совпадают с Part'ами из `BuildLab` (1 unit = 1 stud).

> **Важно:** `BuildLab` строит локацию из Part'ов и модели **не использует**. Для запуска локации импортировать их не нужно. Они пригодятся, если вы захотите заменить Part'ы на собственные MeshPart'ы или собирать новые помещения вручную.

Чтобы импортировать:

1. Studio → **View** → **Asset Manager** → **Bulk Import** (или **Home → Import 3D**).
2. Выберите нужные `.obj` из папки `models/`.
3. В окне **3D Importer** оставьте масштаб `1` (единицы файла = studs), нажмите **Import**.
4. Готовые MeshPart'ы появятся в Workspace. Перетащите их в `ReplicatedStorage` или `ServerStorage`, если будете клонировать скриптом.

Перегенерировать модели (нужен Python 3.8+, зависимостей нет):

```
cd roblox-stalker-lab
python3 tools/generate_models.py
```

## Звук

По умолчанию работают шаги и звуки дверей (встроенные `rbxasset://`). Гул вентиляции и капли отключены, потому что для них нужны свои аудио-файлы:

1. Загрузите звук на сайте Roblox Creator Hub (**Creations → Audio**; нужна проверка аккаунта).
2. Скопируйте Asset ID.
3. В `LabLayout.lua` в `Layout.Sounds` впишите `Hum = "rbxassetid://ЧИСЛО"` и/или `Drip = "rbxassetid://ЧИСЛО"`.

Пустая строка = звук выключен.

## Настройка

Всё в `LabLayout.lua`:

| Что | Где |
|-----|-----|
| Размеры комнат | `Layout.Rooms` |
| Двери и коды | `Layout.Doors` |
| Позиции ламп, доли мигающих и мёртвых | `Layout.Lamps`, `LampFlickerChance`, `LampDeadChance`, `LampSeed` |
| Столы и тексты документов | `Layout.Tables` |
| Аномалии (позиция, радиус, урон) | `Layout.Anomalies` |
| Спавн и зона выхода | `Layout.Spawn`, `Layout.ExitZone` |
| Свет и туман | `Layout.Lighting` |
| Звуки | `Layout.Sounds` |

## Если что-то не работает

- **Пустая сцена, нет `StalkerLab` в Workspace.** Проверьте тип и имя скриптов (особенно `LabLayout`: это ModuleScript с точным именем) и вкладку **Output** на ошибки.
- **Кейпад не открывается.** `KeypadClient` должен быть **LocalScript** в `StarterPlayerScripts`, а не в `ServerScriptService`.
- **Мерцает пол.** В Workspace остался Baseplate. Удалите его.
- **Слишком темно.** Поднимите `Layout.Lighting.Ambient` или `FogEnd` в `LabLayout.lua`.
