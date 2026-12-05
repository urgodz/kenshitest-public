// What the weather system says about where the camera is (its own file: Weather.h clashes with ZoneManager.h).
#include <kenshi/GameWorld.h>
#include <kenshi/Globals.h>
#include <kenshi/GameData.h>
#include <kenshi/Weather.h>
#include <string.h>

bool kingdomActiveRegion(void** area, char* seasons, int n)
{
    __try
    {
        WeatherSystem* ws = WeatherSystem::getInstance();
        if (!ws) return false;
        *area = (void*)ws->ActiveRegion;
        seasons[0] = 0;
        if (ws->ActiveRegionWeather)
            for (size_t i = 0; i < ws->ActiveRegionWeather->seasons.size(); ++i)
            {
                Season* se = ws->ActiveRegionWeather->seasons[i];
                if (se && se->seasonData && strlen(seasons) + se->seasonData->stringID.size() + 2 < (size_t)n)
                { if (seasons[0]) strcat_s(seasons, n, ","); strcat_s(seasons, n, se->seasonData->stringID.c_str()); }
            }
        return true;
    }
    __except (EXCEPTION_EXECUTE_HANDLER) { return false; }
}
