# Как движок Kenshi создаёт и теряет отряды (разбор заголовков KenshiLib и данных игры)

Для задач 1–3 (конечная численность по расам, отступление, отряды). Источники: заголовки KenshiLib
(`Platoon.h`, `Faction.h`, `FactionWarMgr.h`, `RootObjectFactory.h`, `Character.h`, `Enums.h`), данные
`gamedata.base` + моды (`SQUAD_TEMPLATE`, `FACTION`, `TOWN`, `BIOME_GROUP`), хуки KenshiKin
(`plugin/Npcs.cpp`, `plugin/Characters.cpp`).

**Статус.** Всё ниже выведено из имён и сигнатур функций и из данных, игра **не запускалась**. Что точно, а что
предположение, помечено. Список того, что надо подтвердить в игре, в конце.

## 1. Модель объектов

- **`Platoon`** (отряд) это постоянный объект отряда. Поля: `squadTemplate` (шаблон `SQUAD_TEMPLATE`),
  `squadType` (`SQ_RESIDENT` житель города / `SQ_ROAMING` бродячий), `_characterCountCurrent` и
  `_characterCountOriginal` (сколько сейчас и сколько было), `canRefresh`, `regenerates`,
  `_persistentSquad` (постоянный), `isResidentSquad`, `hasNeverBeenActivated`, `myBaseHomeTownData`
  (родной город), `currentSpawnArea`, `isDead`, `imprisoned`, `isIntact`, `squadleader`.
  Бродячий отряд привязан к **области карты**: `getRoamingMapArea()` / `setRoamingMapArea(AreaBiomeGroup*)`.
  То есть «локации» из `areasmap.tga` участвуют и в спавне.
- **`ActivePlatoon`** это загруженная часть отряда: живые `Character` рядом с игроком (`characterHandles`,
  `squadleader`, `deactivationTimer`, `isPhysical`).
- **`UnloadedPlatoon`** это отряд без тел: симулируется как данные (`Platoon::periodicUpdate_unloaded`).
  Поведение выгруженного отряда задаёт `UnloadedPlatoonJob`: `PATROL_TOWN`, `PATROL_SHORTRANGE`,
  `PATROL_LONGRANGE`, `GOHOME`, `TRAVEL_TARGET`, `TRAVEL_TARGET_FAST`. Выбирает `FactionWarMgr::getMyUnloadedAI`,
  а у кампаний свой `getUnloadedPlatoonBehavior`.
- **`Faction`** держит `activePlatoons` и `unloadedPlatoons`, очереди `platoonKillList` и `platoonRemoveList`,
  `warMgr` (`FactionWarMgr`) и данные `data` (запись `FACTION`).

## 2. Откуда берутся новые отряды и персонажи

| Путь | Функция | Что делает | Известно |
|---|---|---|---|
| Бродячие и особые отряды фракции | `Faction::_spawnASquad(listName, sizeMultiplier)` (protected), вызывается из `spawnSquadMissionsUpdate`, таймер `spawnTimeStamp` | Берёт список шаблонов по имени (поля `squads`, `roaming squads`, `special squads`, `bar squads` записи фракции или города) и создаёт отряд | **хук есть в KenshiKin** (`spawnSquad_hook`, на клиенте возвращает false) |
| Жители зданий | `RootObjectFactory::createCharacterForBuilding(Building*)`, `populateBuilding(Building*)` | Создают жителей при загрузке здания города | **хуки есть в KenshiKin** |
| Любой новый персонаж | `RootObjectFactory::createRandomCharacter(faction, pos, owner, characterTemplate, home, age)` | Единая точка создания случайного персонажа отряда | предположение: через неё идут все спавны, нужно подтвердить подсчётом |
| Выбор расы | `Faction::chooseARace(character, squadTemplate)`; у фракции `raceSelector` (`FitnessSelector<GameData*>`) | Выбирает расу нового персонажа по весам | **главное место для квоты по расам** |
| Пополнение отряда | `Platoon::needsNewCharacters()`, `regenerates`, `canRefresh`, `setCharacterCount` | Отряд сам просит новых людей взамен потерянных | предположение; поле `regenerates` есть в шаблонах (805 из 880) |
| Гнёзда и бездомные | `BIOME_GROUP` поля `homeless spawns`, `nests`, `num nests`, `homeless spawn amount` | Спавн зверей и бродяг по области | данные |
| Кампании и нападения | `FactionWarMgr::triggerCampaign`, `_generateForcesForTown`, `canGenerateThisManyForces`, `hiredForces`, `activeCampaigns` | Армии, идущие на город; силы набираются у фракции | данные и сигнатуры |
| Игрок | `Faction::createNewEmptyActivePlatoon`, `createNewEmptyUnloadedPlatoon`, `createPlatoonUnloaded/Auto` | Создание отрядов из кода (так делает KenshiKin для копий игроков) | в KenshiKin используется |

## 3. Данные, которыми игра регулирует численность

- `FACTION`: `roaming population` (потолок бродячих), `max prosperity` (потолок богатства), `squad formation`.
- `SQUAD_TEMPLATE` (880 записей): `regenerates`, `dont multiply`, `num random chars` / `num random chars max`,
  `roaming military`, `patrol approaches towns`, `malnourished`, `is trader`, ссылки `squad`, `leader`, `faction`,
  `AI packages`, `animals`.
- `TOWN`: `nest resident population`, `residents`, `default resident`, `roaming squads`.
- Подсчёт в самой игре: `Faction::countPopulation(TownBase*)`, `countNumSquads(template, home)`,
  `getNumPlatoons(template, tempsOnly, hometown)`, `getFactionSize()`. Значит у игры уже есть понятие «сколько у
  фракции людей в городе», его можно читать и сравнивать с квотой.

## 4. Что происходит с отрядом, когда зона выгружается

Цепочка по сигнатурам (предположение до проверки в игре):

1. Отряд далеко от игрока: `Platoon::deactivate(forceCharacterStates)` и `ActivePlatoon::unloadCheck()`.
2. `ActivePlatoon::destroyCharacters(justUnload)`, `serialiseCharacterData`, `saveToDisk`: тела уничтожаются, но
   данные персонажей записываются (`justUnload`).
3. `Faction::_switchToUnloadedPlatoon(ActivePlatoon*)`: отряд переходит в `unloadedPlatoons`, дальше живёт как данные.
4. `Platoon::reCheckPersistenceOnUnload()` (protected, виртуальная): при выгрузке пересматривает, **постоянный** ли
   отряд. Для непостоянных, по всей видимости, отряд удаляется целиком (`Faction::destroyPlatoon`,
   `erasePlatoonFile`, очереди `platoonKillList` / `platoonRemoveList`). Тогда его люди исчезают **без смерти**.
5. `ActivePlatoon::_checkForUniqueCharactersOnUnload()`: уникальные персонажи (имеющие имя, `UNIQUE_SQUAD_TEMPLATE`)
   переносятся в новые отряды, чтобы не пропасть вместе с отрядом.

**Вывод для «убитые не возвращаются».** Нужно различать три исхода персонажа: *убит* (`Character::declareDead`, хук
уже есть в KenshiKin), *выгружен вместе с постоянным отрядом* (остаётся в данных, потом вернётся), *потерян вместе с
непостоянным отрядом* (исчез без смерти). Для квоты нужна именно эта разница: убитые вычитаются из запаса, потерянные
при выгрузке возвращаются в запас, выгруженные остаются в запасе как есть.

## 5. Куда ставить хуки для конечного запаса по расам

- `Faction::chooseARace`: отказать (выбрать другую расу или `NULL`), если запас расы у этой фракции исчерпан.
- `RootObjectFactory::createRandomCharacter`: считать каждое создание и вычитать из запаса; при пустом запасе не
  создавать (вернуть `NULL`, но проверить, что вызывающий код переносит это: возможно, отряд создастся пустым).
- `Faction::_spawnASquad`: отказать целиком (вернуть `false`), если запас фракции не покрывает отряд.
- `Character::declareDead`: убийство окончательно тратит запас.
- `Platoon::deactivate`, `reCheckPersistenceOnUnload`, `Faction::destroyPlatoon`, `removePlatoon`: ловить потерю
  непостоянного отряда и вернуть его людей в запас.
- Пополнение по условиям ваших правил: рождаемость и приток идут через собственный код (создание отряда
  `Faction::createNewEmptyActivePlatoon` / `createPlatoonUnloaded`), а не через ванильный спавн.
- Запас хранить **вне игры** (свой файл рядом с сейвом): движок спавнит при загрузке зоны, а сейв игры о нашем
  запасе ничего не знает.

## 6. Что надо подтвердить в игре (для локальной сессии)

1. Все ли новые персонажи проходят через `createRandomCharacter` и `chooseARace` (посчитать вызовы по
   фракциям и расам и сравнить с числом реально появившихся людей).
2. Что именно происходит с непостоянным и с постоянным отрядом при выгрузке зоны: переходят ли в
   `unloadedPlatoons`, или удаляются (логировать `Platoon::deactivate`, `reCheckPersistenceOnUnload`,
   `Faction::destroyPlatoon`, `removePlatoon` с флагом `_persistentSquad` и числом людей).
3. Пополняет ли ванильный код отряд после потерь (`needsNewCharacters`, `regenerates`), и из какого запаса.
4. Как ведёт себя игра, если `createRandomCharacter` вернуть `NULL`, а `_spawnASquad` вернуть `false`: не падает
   ли код вызывающей стороны (KenshiKin уже возвращает `false` из `_spawnASquad`, это безопасно).
5. Сколько отрядов и людей у каждой фракции к моменту старта (`countPopulation`, `getFactionSize`), чтобы задать
   начальные запасы по расам.
6. Как связаны бродячие отряды и области карты: `getRoamingMapArea()` у разных отрядов и соответствие
   `areasmap.tga`.
