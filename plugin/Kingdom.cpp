// Kingdom: your own realm in Kenshi (work in progress, see ../DESIGN.md).
//
// Step 0, the probe: writes what the game knows about towns, zones, factions and walls into
// Kingdom_probe.txt (in the Kenshi folder), 15 s after a world is loaded and on every F10.
// No gameplay change yet. The file is what the design is checked against.
#include <Debug.h>
#include <kenshi/GameWorld.h>
#include <kenshi/Globals.h>
#include <kenshi/PlayerInterface.h>
#include <kenshi/Character.h>
#include <kenshi/Faction.h>
#include <kenshi/FactionWarMgr.h>
#include <kenshi/FactionRelations.h>
#include <kenshi/GameData.h>
#include <kenshi/GameDataManager.h>
#include <kenshi/Town.h>
#include <kenshi/SharedKing.h>
#include <kenshi/ZoneManager.h>
#include <kenshi/Kenshi.h>
#include <core/Functions.h>

#include <windows.h>
#include <stdio.h>
#include <string>
#include <map>
#include <vector>
#include <string.h>

// Defined in KingdomWeather.cpp (Weather.h and ZoneManager.h cannot be included together).
bool kingdomActiveRegion(void** area, char* seasons, int n);

namespace
{
    // (Functions with __try hold no C++ objects with destructors: plain buffers only.)
    bool worldLoaded() { return ou && ou->player && ou->player->playerCharacters.size() > 0; }

    bool townRow(RootObject* o, char* out, int n)
    {
        __try
        {
            Town* t = static_cast<TownBase*>(o)->isTown();
            if (!t) return false;
            GameData* d = t->getOriginalGameData();
            Faction* f = t->getFaction();
            GameData* fd = f ? f->getData() : NULL;
            Ogre::Vector3 p = t->getPosition();
            sprintf_s(out, n, "%-28s %-24s type %d  pos (%8.0f %6.0f %8.0f)  radius %6.0f  owner %s (%s)",
                      d ? d->name.c_str() : "?", d ? d->stringID.c_str() : "?", (int)t->townType, p.x, p.y, p.z, t->getRadius(),
                      fd ? fd->name.c_str() : "none", fd ? fd->stringID.c_str() : "-");
            return true;
        }
        __except (EXCEPTION_EXECUTE_HANDLER) { return false; }
    }

    // The map area ("biome group") a town belongs to, as an opaque id.
    void* townBiome(RootObject* o)
    {
        __try { Town* t = static_cast<TownBase*>(o)->isTown(); return t ? (void*)t->getBiome() : NULL; }
        __except (EXCEPTION_EXECUTE_HANDLER) { return NULL; }
    }
    bool townName(RootObject* o, char* out, int n)
    {
        __try
        {
            Town* t = static_cast<TownBase*>(o)->isTown();
            GameData* d = t ? t->getOriginalGameData() : NULL;
            if (!d) return false;
            sprintf_s(out, n, "%s", d->name.c_str());
            return true;
        }
        __except (EXCEPTION_EXECUTE_HANDLER) { return false; }
    }
    // A faction's home territories (areas) and no-go areas, as opaque ids.
    int factionAreas(Faction* f, void** home, int cap, int* noGo)
    {
        __try
        {
            *noGo = 0;
            if (!f->warMgr) return 0;
            int n = 0;
            for (uint32_t i = 0; i < f->warMgr->biomeTerritories.size() && n < cap; ++i) home[n++] = (void*)f->warMgr->biomeTerritories[i];
            *noGo = (int)f->warMgr->biomeNoGoZones.size();
            return n;
        }
        __except (EXCEPTION_EXECUTE_HANDLER) { return 0; }
    }
    // Biomes (terrain sets) of the zone at grid coordinates (x, y).
    bool zoneBiomes(int x, int y, char* out, int n)
    {
        __try
        {
            ZoneMap* z = ou->zoneMgr ? ou->zoneMgr->getZoneMap(x, y) : NULL;
            if (!z) return false;
            out[0] = 0;
            for (uint32_t i = 0; i < z->biomes.size(); ++i)
                if (z->biomes[i] && strlen(out) + z->biomes[i]->name.size() + 2 < (size_t)n)
                { if (out[0]) strcat_s(out, n, "+"); strcat_s(out, n, z->biomes[i]->name.c_str()); }
            return true;
        }
        __except (EXCEPTION_EXECUTE_HANDLER) { return false; }
    }
    bool zoneCoords(const Ogre::Vector3& p, int* x, int* y)
    {
        __try { ZoneMap* z = ou->zoneMgr ? ou->zoneMgr->getZoneMap(p) : NULL; if (!z) return false; *x = z->coordinates.x; *y = z->coordinates.y; return true; }
        __except (EXCEPTION_EXECUTE_HANDLER) { return false; }
    }

    bool factionRow(Faction* f, Faction* mine, char* out, int n)
    {
        __try
        {
            GameData* d = f->getData();
            float rel = (mine && mine->relations) ? mine->relations->getFactionRelation(f) : 0.f;
            sprintf_s(out, n, "%-28s %-24s relation with you %6.1f%s", d ? d->name.c_str() : "?", d ? d->stringID.c_str() : "?", rel,
                      f == mine ? "  (you)" : "");
            return true;
        }
        __except (EXCEPTION_EXECUTE_HANDLER) { return false; }
    }

    bool zoneRow(const Ogre::Vector3& p, char* out, int n)
    {
        __try
        {
            ZoneMap* z = ou->zoneMgr ? ou->zoneMgr->getZoneMap(p) : NULL;
            if (!z) return false;
            sprintf_s(out, n, "zone (%d, %d)  AABB (%.0f %.0f %.0f %.0f)  centre (%.0f %.0f %.0f)  biomes %u",
                      z->coordinates.x, z->coordinates.y, z->AABB.x, z->AABB.y, z->AABB.z, z->AABB.w,
                      z->center.x, z->center.y, z->center.z, (unsigned)z->biomes.size());
            return true;
        }
        __except (EXCEPTION_EXECUTE_HANDLER) { return false; }
    }

    bool dataRow(const std::string& sid, char* out, int n)
    {
        __try
        {
            GameData* d = ou->gamedata.getData(sid);
            if (!d) { sprintf_s(out, n, "%-22s missing", sid.c_str()); return true; }
            sprintf_s(out, n, "%-22s %s", sid.c_str(), d->name.c_str());
            return true;
        }
        __except (EXCEPTION_EXECUTE_HANDLER) { return false; }
    }

    // Copies the town pointers into a plain array (returns how many).
    int townList(RootObject** out, int cap)
    {
        __try
        {
            if (!shou || !shou->townList) return 0;
            lektor<RootObject*>& all = shou->townList->getAllTowns();
            int n = 0;
            for (uint32_t i = 0; i < all.size() && n < cap; ++i) out[n++] = all[i];
            return n;
        }
        __except (EXCEPTION_EXECUTE_HANDLER) { return 0; }
    }

    // The walls and gates a player can build (names found in gamedata.base).
    const char* const WALL_IDS[] = {
        "3005-Walls.mod", "3004-Walls.mod", "2916-Walls2.mod", "2939-Walls2.mod", "2940-Walls2.mod",
        "3006-Walls.mod", "2932-Walls2.mod", "2934-Walls2.mod", "2039-gamedata.base", "2041-gamedata.base",
        "2045-gamedata.base", "3098-walls.mod"
    };

    void probe()
    {
        FILE* f = NULL;
        if (fopen_s(&f, "Kingdom_probe.txt", "w") != 0 || !f) { DebugLog("Kingdom: cannot write Kingdom_probe.txt"); return; }
        char row[512];
        fprintf(f, "Kingdom probe\n\n== where you are\n");
        Faction* mine = ou->player->getFaction();
        int zx = 0, zy = 0;
        bool haveZone = false;
        if (ou->player->playerCharacters.size())
        {
            Ogre::Vector3 p = ou->player->playerCharacters[0]->getPosition();
            fprintf(f, "first character at (%.0f %.0f %.0f)\n", p.x, p.y, p.z);
            fprintf(f, "%s\n", zoneRow(p, row, sizeof(row)) ? row : "zone: unavailable");
            haveZone = zoneCoords(p, &zx, &zy);
        }
        void* active = NULL;
        char seasons[256] = "";
        if (kingdomActiveRegion(&active, seasons, sizeof(seasons)))
            fprintf(f, "weather system: active map area %p, its season ids: %s\n", active, seasons[0] ? seasons : "-");

        // Towns, and which map area ("biome group") each one belongs to.
        fprintf(f, "\n== towns (name, id, type, position, radius, owner)\n");
        static RootObject* towns[2048];
        int count = townList(towns, 2048), shown = 0;
        std::map<void*, std::vector<std::string> > areas;
        for (int i = 0; i < count; ++i)
            if (towns[i] && townRow(towns[i], row, sizeof(row)))
            {
                char nm[128];
                void* biome = townBiome(towns[i]);
                fprintf(f, "%s  area %p\n", row, biome);
                if (townName(towns[i], nm, sizeof(nm))) areas[biome].push_back(nm);
                ++shown;
            }
        fprintf(f, "(%d towns)\n", shown);

        fprintf(f, "\n== map areas as the towns see them (%d)\n", (int)areas.size());
        for (std::map<void*, std::vector<std::string> >::iterator it = areas.begin(); it != areas.end(); ++it)
        {
            fprintf(f, "area %p%s: ", it->first, it->first == active ? "  <== you are here" : "");
            for (size_t k = 0; k < it->second.size(); ++k) fprintf(f, "%s%s", k ? ", " : "", it->second[k].c_str());
            fprintf(f, "\n");
        }

        // Terrain biomes of the zones around the first character (zone grid).
        if (haveZone)
        {
            fprintf(f, "\n== terrain biomes of the zones around you (grid %d,%d in the middle; y grows downwards)\n", zx, zy);
            for (int dy = -3; dy <= 3; ++dy)
                for (int dx = -3; dx <= 3; ++dx)
                {
                    char b[256];
                    fprintf(f, "(%d,%d) %s\n", zx + dx, zy + dy, zoneBiomes(zx + dx, zy + dy, b, sizeof(b)) ? (b[0] ? b : "-") : "not loaded");
                }
        }

        fprintf(f, "\n== factions (relation, home areas, no-go areas)\n");
        const lektor<Faction*>* fs = ou->factionMgr->getAllFactions();
        for (uint32_t i = 0; fs && i < fs->size(); ++i)
            if ((*fs)[i] && factionRow((*fs)[i], mine, row, sizeof(row)))
            {
                void* home[32]; int noGo = 0;
                int n = factionAreas((*fs)[i], home, 32, &noGo);
                fprintf(f, "%s  home areas %d, no-go %d:", row, n, noGo);
                for (int k = 0; k < n; ++k) fprintf(f, " %p", home[k]);
                fprintf(f, "\n");
            }

        fprintf(f, "\n== wall and gate data\n");
        for (size_t i = 0; i < sizeof(WALL_IDS) / sizeof(WALL_IDS[0]); ++i)
            if (dataRow(std::string(WALL_IDS[i]), row, sizeof(row))) fprintf(f, "%s\n", row);
        fclose(f);
        DebugLog("Kingdom: probe written to Kingdom_probe.txt");
    }

    bool gameFocused()
    {
        HWND w = GetForegroundWindow();
        DWORD pid = 0;
        if (w) GetWindowThreadProcessId(w, &pid);
        return pid == GetCurrentProcessId();
    }

    void (*mainLoop_orig)(GameWorld*, float) = NULL;
    void mainLoop_hook(GameWorld* self, float time)
    {
        static DWORD loadedAt = 0;
        static bool done = false, f10 = false;
        if (worldLoaded())
        {
            if (!loadedAt) loadedAt = GetTickCount();
            if (!done && GetTickCount() - loadedAt > 15000) { done = true; probe(); }
            bool down = gameFocused() && (GetAsyncKeyState(VK_F10) & 0x8000) != 0;
            if (down && !f10) probe();
            f10 = down;
        }
        else { loadedAt = 0; done = false; }
        mainLoop_orig(self, time);
    }
}

__declspec(dllexport) void startPlugin()
{
    if (KenshiLib::SUCCESS != KenshiLib::AddHook(KenshiLib::GetRealAddress(&GameWorld::_NV_mainLoop_GPUSensitiveStuff), mainLoop_hook, &mainLoop_orig))
        ErrorLog("Kingdom: could not hook the main loop");
    else DebugLog("Kingdom: plugin loaded (probe 15 s after a world loads, and on F10)");
}
