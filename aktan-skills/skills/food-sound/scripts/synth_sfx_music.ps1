param([string]$Dir)
$ErrorActionPreference = "Stop"
Set-Location $Dir
New-Item -ItemType Directory -Force sfx | Out-Null
$inv = [Globalization.CultureInfo]::InvariantCulture
function Gen([string]$name, [string]$expr, [double]$dur, [string]$post = "anull") {
  $d = $dur.ToString($inv)
  & ffmpeg -hide_banner -loglevel error -y -f lavfi -i "aevalsrc='$expr':s=48000:d=$d" -af "$post,aformat=channel_layouts=stereo" "sfx\$name.wav"
  if ($LASTEXITCODE -ne 0) { throw "gen $name failed" }
}

# ---------- SFX one-shots (all synthesized) ----------
# knife chop on board: low wooden thud + short click
Gen "chop"  "0.9*sin(2*PI*(90*t+(140/45)*(1-exp(-45*t))))*exp(-38*t) + 0.5*(random(0)*2-1)*exp(-160*t)" 0.18 "highpass=f=60,lowpass=f=6000"
Gen "chop2" "0.8*sin(2*PI*(110*t+(120/50)*(1-exp(-50*t))))*exp(-42*t) + 0.45*(random(1)*2-1)*exp(-180*t)" 0.16 "highpass=f=60,lowpass=f=5500"
# whoosh: noise swelling then fading
Gen "whoosh" "(random(0)*2-1)*sin(PI*t/0.4)^3" 0.4 "bandpass=f=1400:w=1800,lowpass=f=4000,volume=0.9"
# metal tongs clink
Gen "clink" "0.35*(sin(2*PI*2630*t)+0.7*sin(2*PI*3910*t)+0.4*sin(2*PI*5240*t))*exp(-28*t)" 0.3 "highpass=f=1500"
# soft creamy squish
Gen "squish" "(random(0)*2-1)*sin(PI*t/0.28)^2*(0.6+0.4*sin(2*PI*23*t))" 0.28 "lowpass=f=900,highpass=f=120,volume=0.8"
# sprinkle: sparse crackle grains
Gen "sprinkle" "(gt(random(0),0.985))*(random(1)*2-1)*sin(PI*t/0.5)" 0.5 "highpass=f=3000,lowpass=f=7000,volume=0.8"
# final soft bell / sparkle
Gen "bell" "0.25*(sin(2*PI*1318.5*t)+0.6*sin(2*PI*1975.5*t)+0.3*sin(2*PI*2637*t))*exp(-3.2*t)*(1-exp(-200*t))" 1.6 "aecho=0.8:0.6:60|120:0.25|0.15"

# ---------- event list (seconds) ----------
$ev = @()
$ev += ,@("bell", 0.05, 0.35)
foreach ($w in 1.30, 6.60, 11.20, 12.87) { $ev += ,@("whoosh", $w, 0.55) }
$chopStarts = 1.500, 2.133, 2.767, 3.400, 3.900, 4.500, 5.000, 5.600, 6.200
$k = 0
foreach ($c in $chopStarts) { $k++; $ev += ,@("chop", ($c + 0.10), 0.9); $ev += ,@("chop2", ($c + 0.36), 0.75) }
foreach ($p in 6.800, 7.600, 8.300, 9.000, 9.700, 10.400) { $ev += ,@("clink", ($p + 0.12), 0.5); $ev += ,@("squish", ($p + 0.32), 0.7) }
foreach ($s in 11.55, 12.35) { $ev += ,@("sprinkle", $s, 0.3) }
$ev += ,@("bell", 13.10, 0.55)

$inputs = @(); $fc = ""; $labels = ""
for ($i = 0; $i -lt $ev.Count; $i++) {
  $e = $ev[$i]
  $inputs += "-i"; $inputs += "sfx\$($e[0]).wav"
  $ms = [int][math]::Round($e[1] * 1000)
  $vol = ([double]$e[2]).ToString($inv)
  $fc += "[$i]adelay=$ms|$ms,volume=$vol[e$i];"
  $labels += "[e$i]"
}
$fc += "${labels}amix=inputs=$($ev.Count):normalize=0:duration=longest,atrim=0:13.967[out]"
& ffmpeg -hide_banner -loglevel error -y @inputs -filter_complex $fc -map "[out]" -ar 48000 sfx_track.wav
if ($LASTEXITCODE -ne 0) { throw "sfx mix failed" }

# ---------- music: lo-fi, 90 BPM, Cmaj7 - Am7 - Fmaj7 - G6 ----------
$BarLen = 2.6667
$chords = @(
  @(261.63, 329.63, 392.00, 493.88, 65.41),
  @(220.00, 261.63, 329.63, 392.00, 55.00),
  @(174.61, 220.00, 261.63, 329.63, 43.65),
  @(196.00, 246.94, 293.66, 329.63, 49.00)
)
$bars = @()
for ($bi = 0; $bi -lt 6; $bi++) {
  $c = $chords[$bi % 4]
  $f = $c | % { ([double]$_).ToString($inv) }
  $note = { param($fr) "(sin(2*PI*$fr*t+0.6*sin(2*PI*$fr*t)*exp(-3*t))+0.18*sin(4*PI*$fr*t))" }
  $pad = "0.075*(1-exp(-25*t))*(0.55*exp(-0.9*t)+0.45)*(" + (& $note $f[0]) + "+" + (& $note $f[1]) + "+" + (& $note $f[2]) + "+" + (& $note $f[3]) + ")*(1+0.08*sin(2*PI*4.5*t))"
  $fb = ([double]$c[4] * 2).ToString($inv)
  $bass = "0.30*(1-exp(-60*t))*exp(-0.6*t)*(sin(2*PI*$fb*t)+0.3*sin(4*PI*$fb*t))"
  $expr = "$pad+$bass"
  & ffmpeg -hide_banner -loglevel error -y -f lavfi -i "aevalsrc='$expr':s=48000:d=$($BarLen.ToString($inv))" -af "lowpass=f=3200,aformat=channel_layouts=stereo,afade=t=out:st=2.60:d=0.06" "sfx\bar$bi.wav"
  if ($LASTEXITCODE -ne 0) { throw "bar $bi failed" }
  $bars += "file 'bar$bi.wav'"
}
$bars | Set-Content "sfx\bars.txt" -Encoding ascii
& ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i "sfx\bars.txt" -c copy "sfx\chords.wav"

# drums (one bar, looped): soft kick on 1 & 3, rim/snare on 2 & 4, hats on eighths
Gen "kick"  "0.9*sin(2*PI*(45*t+(80/30)*(1-exp(-30*t))))*exp(-7*t)" 0.45 "lowpass=f=300"
Gen "snare" "0.5*(random(0)*2-1)*exp(-22*t)+0.25*sin(2*PI*185*t)*exp(-30*t)" 0.25 "bandpass=f=1800:w=2500,volume=0.7"
Gen "hat"   "0.35*(random(0)*2-1)*exp(-90*t)" 0.08 "highpass=f=7000"
$beat = $BarLen / 4
$dIn = @(); $dfc = ""; $dl = ""; $n = 0
$hits = @(@("kick",0),@("kick",2*$beat),@("kick",2.5*$beat),@("snare",$beat),@("snare",3*$beat))
for ($h = 0; $h -lt 8; $h++) { $hits += ,@("hat", ($h * $beat / 2)) }
foreach ($h in $hits) {
  $dIn += "-i"; $dIn += "sfx\$($h[0]).wav"
  $ms = [int][math]::Round($h[1] * 1000)
  $v = if ($h[0] -eq "hat") { if (($n % 2) -eq 0) { "0.8" } else { "0.45" } } else { "1" }
  $dfc += "[$n]adelay=$ms|$ms,volume=$v[d$n];"; $dl += "[d$n]"; $n++
}
$dfc += "${dl}amix=inputs=${n}:normalize=0:duration=longest,apad=whole_dur=$($BarLen.ToString($inv)),atrim=0:$($BarLen.ToString($inv))[bar]"
& ffmpeg -hide_banner -loglevel error -y @dIn -filter_complex $dfc -map "[bar]" -ar 48000 "sfx\drumbar.wav"
& ffmpeg -hide_banner -loglevel error -y -stream_loop 5 -i "sfx\drumbar.wav" -c copy "sfx\drums.wav"

# music mix: warm, lo-fi (lowpass, light saturation, room), fades
& ffmpeg -hide_banner -loglevel error -y -i "sfx\chords.wav" -i "sfx\drums.wav" -filter_complex "[1]volume=0.55,lowpass=f=6000[d];[0][d]amix=inputs=2:normalize=0,aecho=0.8:0.5:45|90:0.2|0.12,lowpass=f=7000,acompressor=threshold=-18dB:ratio=3,atrim=0:13.967,afade=t=in:d=0.4,afade=t=out:st=12.4:d=1.5[m]" -map "[m]" -ar 48000 music.wav
if ($LASTEXITCODE -ne 0) { throw "music failed" }
"ok events=$($ev.Count)"


