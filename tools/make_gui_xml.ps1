# Writes <package>\gui\core\core_settings.xml: how Kenshi starts Kingdom without RE_Kenshi and without
# touching the game's files (same mechanism as KenshiKin). Kenshi adds the gui\ folders of every ENABLED
# mod to MyGUI's resources; this file replaces the game's own core_settings.xml (same two settings) and adds
# a MyGUI "Plugin" list: MyGUI loads Kingdom_Loader.dll and calls its dllStartPlugin at startup.
# Limit: only one enabled mod's core_settings.xml is read. KenshiKin ships one too, so with both enabled
# only one loader starts (see DESIGN.md, "Запуск").
param([Parameter(Mandatory = $true)][string]$Dir)
$ErrorActionPreference = "Stop"
$lines = @(
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<MyGUI>',
    '	<MyGUI type="Font">',
    '		<Property key="Default" value="Kenshi_StandardFont_Medium"/>',
    '	</MyGUI>',
    '	<MyGUI type="Pointer">',
    '		<Property key="Default" value="arrow"/>',
    '		<Property key="Layer" value="Pointer"/>',
    '	</MyGUI>',
    '	<!-- Kingdom: starts the plugin (a missing path is skipped) -->',
    '	<MyGUI type="Plugin">',
    '		<path source="mods/Kingdom/Kingdom_Loader.dll"/>',
    '	</MyGUI>',
    '</MyGUI>'
)
$out = Join-Path $Dir 'gui\core'
New-Item -ItemType Directory -Force $out | Out-Null
[IO.File]::WriteAllText((Join-Path $out 'core_settings.xml'), ($lines -join "`r`n") + "`r`n", (New-Object Text.UTF8Encoding $false))
Write-Host "gui\core\core_settings.xml written"
