# Города и поселения Kenshi (из данных игры)

Список построен из записей `TOWN` файлов `gamedata.base`, `Newwworld.mod`, `rebirth.mod` (записи с одним
идентификатором склеены, как это делает игра), скрипт `tools/towns.py`, полный список в
[towns.json](towns.json) (348 записей: города, лагеря, руины, гнёзда, точки интереса).

**Оговорки.**
- «Фракция» это владелец **по умолчанию** в данных. Во время игры владелец меняется (состояния мира: разрушенные
  и захваченные города, например варианты «Bark (override ...)», «Okran's Shield (override shek)»). Такие
  варианты из списка убраны.
- «Группы жителей» это число записей в списке `residents` города, а не число людей: население задают шаблоны
  отрядов. Для оценки численности нужны шаблоны (`SQUAD_TEMPLATE`).
- Положений на карте здесь нет: в данных их нет, их даёт живой мир (проба Kingdom выводит позиции и радиусы).
- Всего по типу: города 80, деревни 25, аванпосты 30, военные 13, лагеря рабов 13, тюрьма 1, руины 105,
  гнёзда 52, точки интереса 21 (в эти числа входят и варианты состояний мира).

## Крупные города (TOWN)

Главные города фракций (Admag и Squin шеков, The Hub, Black Desert City, Bark, Brink, Heft, Stack, Heng,
Stoat, Sho-Battai, Catun, World's End, Mourn, Flats Lagoon, Black Scratch, Shark, Mongrel, The Free City, Spring
и т. д.) это записи типа `TOWN`.

### Города (31)

| Город | Фракция (по умолчанию) | Тип | Открыт | Группы жителей |
|---|---|---|---|---|
| The Free City | Anti-Slavers | TOWN | да | 8 |
| Cannibal Capital | Cannibals | TOWN | нет | 6 |
| Bark (override prosperous) | Empire Peasants | TOWN | да | 13 |
| Bark (override prosperous) 2 | Empire Peasants | TOWN | да | 13 |
| The Hub | Holy Nation Outlaws | TOWN | да | 4 |
| Mongrel | Mongrel | TOWN | да | 0 |
| Cat-Lon's Exile | Second Empire Exile | TOWN | да | 2 |
| Admag | Shek Kingdom | TOWN | да | 2 |
| Squin | Shek Kingdom | TOWN | да | 0 |
| Black Desert City | Skeletons | TOWN | да | 6 |
| Southern Hive | Southern Hive | TOWN | да | 3 |
| Shark | Swampers | TOWN | да | 9 |
| Black Scratch | Tech Hunters | TOWN | да | 13 |
| Flats Lagoon | Tech Hunters | TOWN | да | 10 |
| Mourn | Tech Hunters | TOWN | да | 8 |
| World's End | Tech Hunters | TOWN | да | 12 |
| Bad Teeth | The Holy Nation | TOWN | да | 0 |
| Blister Hill | The Holy Nation | TOWN | да | 1 |
| Stack | The Holy Nation | TOWN | да | 1 |
| Bark | United Cities | TOWN | да | 7 |
| Brink | United Cities | TOWN | да | 9 |
| Catun | United Cities | TOWN | да | 6 |
| Clownsteady | United Cities | TOWN | да | 2 |
| Drifter's Last | United Cities | TOWN | да | 6 |
| Heft | United Cities | TOWN | да | 13 |
| Heng | United Cities | TOWN | да | 7 |
| Port South | United Cities | TOWN | да | 0 |
| Sho-Battai | United Cities | TOWN | да | 11 |
| Ska | United Cities | TOWN | да | 1 |
| Stoat | United Cities | TOWN | да | 9 |
| Spring | — | TOWN | да | 8 |

### Военные базы, тюрьма, лагеря рабов (18)

Rebirth (Святая Нация) в данных помечен как лагерь рабов.

| Город | Фракция (по умолчанию) | Тип | Открыт | Группы жителей |
|---|---|---|---|---|
| The Bastion | Cannibal Hunters | MILITARY | да | 3 |
| Last Stand | Shek Kingdom | MILITARY | да | 8 |
| The Great Fortress | Shek Kingdom | MILITARY | да | 3 |
| Barrier Tower | Skeleton Legion | MILITARY | да | 1 |
| Eyesocket | Slave Traders | SLAVE_CAMP | да | 7 |
| Port North | Slave Traders | SLAVE_CAMP | да | 8 |
| Port South | Slave Traders | SLAVE_CAMP | да | 8 |
| Slave Farm | Slave Traders | SLAVE_CAMP | да | 7 |
| Slave Farm South | Slave Traders | SLAVE_CAMP | да | 7 |
| South Stone Camp | Slave Traders | SLAVE_CAMP | да | 8 |
| Stone Camp | Slave Traders | SLAVE_CAMP | да | 8 |
| Holy Military Base | The Holy Nation | MILITARY | да | 11 |
| Narko's Trap | The Holy Nation | MILITARY | нет | 5 |
| Okran's Fist | The Holy Nation | MILITARY | да | 9 |
| Okran's Shield | The Holy Nation | MILITARY | да | 8 |
| Rebirth | The Holy Nation | SLAVE_CAMP | да | 6 |
| Military Outpost | United Cities | MILITARY | да | 0 |
| Tengu's Vault | United Cities | PRISON | нет | 2 |

### Деревни (20)

| Город | Фракция (по умолчанию) | Тип | Открыт | Группы жителей |
|---|---|---|---|---|
| Cannibal Village | Cannibals | VILLAGE | нет | 2 |
| First Village | Cannibals | VILLAGE | нет | 4 |
| Fishing Village | Deadcat | VILLAGE | да | 4 |
| Gatherer Village | Deadcat | VILLAGE | да | 1 |
| Ghost Village | Deadcat | VILLAGE | да | 1 |
| Dead Fishing Village | Fisher | VILLAGE | да | 1 |
| Flotsam Village | Flotsam Ninjas | VILLAGE | да | 0 |
| Settled Nomad Village | Nomads | VILLAGE | да | 3 |
| Settled Nomads | Nomads | VILLAGE | да | 2 |
| Southern Hive Village | Southern Hive | VILLAGE | да | 1 |
| Stone Rat Village (takeover) | Swamp Ninjas | VILLAGE | да | 2 |
| Grayflayer Village | Swampers | VILLAGE | да | 1 |
| Mud Town | Swampers | VILLAGE | да | 3 |
| Swamp Village | Swampers | VILLAGE | да | 1 |
| Holy Farm | The Holy Nation | VILLAGE | да | 5 |
| Holy Mines | The Holy Nation | VILLAGE | да | 5 |
| Farming Village | United Cities | VILLAGE | да | 6 |
| Fishing Village | United Cities | VILLAGE | да | 5 |
| Distant Hive Village | Western Hive | VILLAGE | да | 3 |
| Hive Village | Western Hive | VILLAGE | да | 4 |

### Аванпосты (21)

| Город | Фракция (по умолчанию) | Тип | Открыт | Группы жителей |
|---|---|---|---|---|
| Berserker Village | Berserkers | OUTPOST | да | 2 |
| Secret Drug Farm | Blackshifters | OUTPOST | да | 2 |
| Cannibal Village 2 | Cannibals | OUTPOST | нет | 0 |
| Crab Town | Crab Raiders | OUTPOST | да | 7 |
| Empire Village | Empire Peasants | OUTPOST | да | 0 |
| Manhunter Base | Manhunters | OUTPOST | да | 3 |
| Mercenary base | Mercenary Guild | OUTPOST | да | 0 |
| Your Outpost | Nameless | OUTPOST | да | 0 |
| Ark | Reavers | OUTPOST | да | 1 |
| Fort Simion | Rebel Farmers | OUTPOST | да | 4 |
| Iron HQ | Skeleton Bandits | OUTPOST | да | 2 |
| Skinhouse | Skin Bandits | OUTPOST | да | 1 |
| Skinhouse HQ | Skin Bandits | OUTPOST | да | 2 |
| Slave Markets | Slave Traders | OUTPOST | да | 6 |
| Waystation | Tech Hunters | OUTPOST | да | 3 |
| Waystation Four | Tech Hunters | OUTPOST | да | 5 |
| Trader's Edge | Traders Guild | OUTPOST | да | 6 |
| Fort Mirage | United Heroes League | OUTPOST | нет | 1 |
| Fort Yabuta | Yabuta Outlaws | OUTPOST | нет | 3 |
| nestruin- holy outpost | — | OUTPOST | да | 0 |
| ruin warehouse | — | OUTPOST | да | 0 |
