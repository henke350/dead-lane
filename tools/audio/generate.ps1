# Generates the game's sound effects with ElevenLabs into assets/audio.
# Run from the project root:  powershell -File tools/audio/generate.ps1 [-Force]
# The key is read from .env into this process only; it is never printed.
param([switch]$Force)

$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Get-Content (Join-Path $root '.env') | ForEach-Object {
    if ($_ -match '^\s*([A-Z_]+)\s*=\s*(.*)$') {
        [Environment]::SetEnvironmentVariable($Matches[1], $Matches[2].Trim('"'), 'Process')
    }
}
$out = Join-Path $root 'assets\audio'
New-Item -ItemType Directory -Force $out | Out-Null

# name, seconds, loop, prompt
$sounds = @(
    @('shot',          0.5, $false, 'Single punchy assault rifle gunshot, short tail, dry, close, game sound effect'),
    @('minigun',       1.5, $true,  'Minigun firing continuously, fast heavy rotary gun burst, seamless loop'),
    @('rocket',        1.2, $false, 'Rocket launcher firing with a whoosh followed by a short punchy explosion'),
    @('flame',         2.0, $true,  'Flamethrower roaring stream of fire, seamless loop'),
    @('explosion',     1.5, $false, 'Wet meaty explosion, a bloated zombie bursting with a deep boom and splatter'),
    @('zombie_die',    0.6, $false, 'Short zombie death grunt with a wet bullet impact, quick'),
    @('zombie_horde',  6.0, $true,  'Distant horde of zombies groaning and snarling, crowd, seamless loop'),
    @('brute_die',     1.5, $false, 'Huge monster dying with a deep guttural roar and heavy body thud'),
    @('spit',          0.8, $false, 'Disgusting wet acid spit and sizzle, monster spitting'),
    @('soldier_lost',  0.5, $false, 'Short male pain grunt cut off, soldier hit'),
    @('gate_good',     0.8, $false, 'Bright positive power-up chime with a rising synth swell, arcade reward'),
    @('gate_bad',      0.7, $false, 'Low negative buzzer with a falling tone, arcade penalty'),
    @('upgrade',       1.0, $false, 'Heavy mechanical weapon upgrade sound, metallic clank and electric power-up surge'),
    @('barrier_break', 1.0, $false, 'Metal and concrete barricade smashing apart, crash and debris'),
    @('cage_break',    1.0, $false, 'Steel chains snapping and a metal cage bursting open with a bright shimmer'),
    @('powerup',       1.2, $false, 'Epic power-up pickup, bright rising whoosh with a triumphant stinger'),
    @('airstrike',     3.0, $false, 'Jet flyover followed by a chain of large explosions, airstrike'),
    @('boss_roar',     2.5, $false, 'Gigantic monster roar, deep, terrifying, echoing in a city street'),
    @('boss_attack',   1.5, $false, 'Massive ground slam impact with a rumble and cracking asphalt'),
    @('boss_warn',     1.0, $false, 'Urgent rising alarm warning tone, danger incoming, short'),
    @('win',           3.0, $false, 'Short triumphant heroic orchestral victory fanfare'),
    @('lose',          3.0, $false, 'Dark descending orchestral defeat sting, grim'),
    @('ambience',     12.0, $true,  'Tense post-apocalyptic city ambience, wind, distant sirens and low drone, seamless loop'),
    @('rocket_launch', 0.8, $false, 'Rocket launcher firing, sharp ignition pop and fast whoosh of a missile flying away, no explosion'),
    @('rocket_boom',   1.0, $false, 'Punchy dry rocket explosion, sharp crack and deep boom with flying debris, close'),
    @('flame_ignite',  0.8, $false, 'Flamethrower igniting, short gas hiss then a sudden whoomp of fire'),
    @('minigun_spin',  0.8, $false, 'Minigun barrels spinning up, rising electric motor whine and mechanical rattle'),
    @('weapon_out',    0.7, $false, 'Heavy weapon powering down, mechanical whir slowing to a stop with a dry click')
)

foreach ($s in $sounds) {
    $file = Join-Path $out ($s[0] + '.mp3')
    if ((Test-Path $file) -and -not $Force) { Write-Output "skip  $($s[0])"; continue }
    $loop = if ($s[2]) { 'true' } else { 'false' }
    npx -y @elevenlabs/cli@latest text-to-sound-effects convert --text $s[3] `
        --model-id eleven_text_to_sound_v3 --duration-seconds $s[1] --loop $loop `
        --prompt-influence 0.5 --output $file 2>&1 | Out-Null
    if (Test-Path $file) { Write-Output "ok    $($s[0])  $((Get-Item $file).Length) bytes" }
    else { Write-Output "FAIL  $($s[0])" }
}
