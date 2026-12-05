# Стены и ворота для королевства: готовые модели игры и как их ставить

Для облачной сессии (стены по границе локаций, `data/borders.cfg`, `OP_SET_WALL`). Всё в игре уже есть: новых
моделей не нужно. Данные из `gamedata.base` и модов (`BUILDING`, `BUILDING_PART`) и файлы в `data/buildings/walls/` и
`data/buildings/distant/`. Игра не запускалась при сборе этой выжимки: ставку, размеры и повороты надо проверить.

## 1. Семейства стен (sid, высота, шаг звена)

Поле `link length` — шаг звена вдоль линии (игровые единицы): звенья ставятся друг за другом с этим шагом. Поле
`building height` — высота.

| Семейство | Звено (sid) | Высота | Шаг | Угол | Башня | Короткое | Ворота | Меши (data/buildings/walls) |
|---|---|---|---|---|---|---|---|---|
| Basic (базовая, дешёвая) | Basic Wall **2039** | 25 | 115 | — | — | — | — | wall_basic01/02.mesh |
| Concrete | Concrete Wall **2041** | 25 | 115 | — | — | — | Concrete Gate **2045** | wall_basic / basicwall01/02.XML |
| Makeshift (самодельная) | Makeshift Wall **3005** | 40 | 155 | — | — | Makeshift Wall Short **3082** (38) | Makeshift Gate **3007** (120/140) | wall01.mesh |
| Swamp Fence (болотная) | Swamp Fence **51838** | 40 | 155 | — | — | Swamp Fence Short **51841** (38) | — | Wall Level 01_SWAMP-FENCE.mesh |
| Defensive II | Defensive Wall II **3004** | 75 | 152 | Connector **3015** | — | Defensive Wall II Short **3014** (38) | Defensive Gate II **3006** (110/136) | Wall Level 02 |
| Defensive III | Defensive Wall III **2916** | 95 | 300 | Connector **3088**, Tower **3096** (67), Wedge **3089** | — | Short **3087** (47) | Defensive Gate III **2932** (140/255) | Wall3.mesh, Wall3Tower, Wall3_Connector, Wall3_LowWedge |
| Defensive IV | Defensive Wall IV **2939** | 140 | 300 | Connector **3026**, Tower **3097**, Wedge **3027** | — | Short **3025** (47) | Defensive Gate IV **2934** (190/255) | Wall4.mesh, Wall4Tower, Wall4_Connector, Wall4_LowWedge |
| Defensive V | Defensive Wall V **2940** | 190 | 300 | Connector **3020**, Tower **3098**, Wedge **3021** | — | Short **3017** (47) | Defensive Gate V **2935** (240/255) | Wall5.mesh, Wall5Tower, Wall5_Connector, Wall5_LowWedge |

Ворота (`doors`) собраны из створки (`Defensive Gate level N Door`: 2912, 2936–2938) и каркаса; у Concrete Gate
створки `Concrete Gate Door` **2049**, у Makeshift — `Makeshift Gate Panel` **2908**.

**Пандусы** (`snaps to`, чтобы стена шла на другой уровень): Wall Ramp **2893** (40/115), Defensive Wall Ramp II **2829**
(40/150), III **2988** (60/150), IV **2992** (60/150), V **2993** (60/150).

**Дальние модели** (LOD, для дальнего вида) есть для Defensive II–V, Makeshift, Gate II–IV: `wall2/3/4-distant.mesh`,
`gate2/3/4-distant.mesh` в `data/buildings/distant/`.

## 2. Что брать для королевства

- **Самое дешёвое и понятное: Basic Wall 2039 + Concrete Gate 2045** (шаг 115). Для ранней границы.
- **Крепкая граница: Defensive III (2916)** (шаг 300, высота 95) или **IV (2939)** — звенья длинные, углы и башни
  отдельными sid, ворота **Defensive Gate III/IV** на 255.
- Сочетание для одной линии: звенья серии + **Connector** в углах (или **Wedge** для острого угла) + **Tower** на
  стыках и ещё через каждые несколько звеньев + **Short** для подгонки последнего куска под длину + ворота на проходе.
- Высота серий разная, поэтому смешивать звенья разных серий в одной линии нельзя (ворота и звенья должны быть
  одной серии, иначе не сойдутся по высоте).

Облачной сессии: `OP_SET_WALL` сейчас принимает один sid (в тесте `2039-gamedata.base`). Выбирать его по
серии: Basic 2039 для дешёвой, Defensive III 2916 или IV 2939 для крепкой. Звенья для линии надо брать по шагу
`link length` этой серии.

## 3. Как ставить (тот же вызов, что в KenshiKin)

Здания создаются `RootObjectFactory::createBuilding` — тем же вызовом, что KenshiKin использует для построек (в кооп-моде строения у игроков ставятся им)
(`plugin/Buildings.cpp`, `safeCreate`):

```
ou->theFactory->createBuilding(gd, pos, NULL, faction, rot, NULL, NULL, NULL, NULL, NULL, false, completed, false, 0, false)
```

- `gd` — запись здания (`ou->gamedata.getData(sid)`), `faction` — фракция королевства, `rot` — поворот (кватернион
  вдоль линии), `completed` = true для готового звена.
- Звенья ставятся от начала линии к концу с шагом `link length`, каждое звено поворачивается по направлению линии.
- Углы: Connector (или Wedge) в вершине; башни на стыках; короткое звено в конце линии, чтобы сошлось по длине.
- Ворота заменяют одно звено на проходе (ширина ворот `link length` ворот, 136/255/185).
- Высота: звенья одной серии стоят на одном уровне; на перепаде ставить пандус (`snaps to`).

**Что не проверено (надо в игре):** точный шаг и поворот при установке (не равна ли длина звена `link length` или
полу-звену), сходятся ли Connector и Wedge под прямым углом, нужна ли поправка по высоте на склонах, и не закрывают
ли звенья проходы в существующие города (если граница пересекает город).

## 4. Про границу и ворота для королевства

- Линии границ — в `data/borders.cfg` (рёбра клеток карты по границе локаций, см. `tools/area_borders.py`).
- Ворота ставятся на проход (дорогу): место по пересечению линии границы и дороги (`roads.level`).
- Ворота закрываются и открываются по политике королевства (`Doors.cpp`: `lockDoor` / `openDoor` у `DoorStuff`),
  это уже есть в KenshiKin для городских ворот.
