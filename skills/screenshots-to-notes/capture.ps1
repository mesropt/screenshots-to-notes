# Captures the screen every few seconds during a lecture and saves a PNG only when the picture has
# changed (a new slide) and then stayed the same for one more capture, so short overlays (player
# controls, the Win+Shift+S dimming, a window flashing by) are not saved. Stop with Ctrl+C.
#
#   powershell -ExecutionPolicy Bypass -File capture.ps1 [-IntervalSec 3] [-MinChangedPct 3] [-Screen N] [-ScreensDir <path>]
#
# Without -Screen it captures the primary monitor. At start it prints all monitors with their numbers.
#
# Screenshots go to <ScreensDir>\<date_time>\; -ScreensDir defaults to lecture_screenshots on the Desktop.
# Then in Claude Code: /stn (takes the newest folder; with a custom -ScreensDir: /stn <ScreensDir>)
# If the speaker's webcam makes it save too often, raise -MinChangedPct (e.g. 15).

param(
    [int]$IntervalSec = 3,
    [double]$MinChangedPct = 3,
    [int]$Screen = -1,
    [string]$ScreensDir = (Join-Path ([Environment]::GetFolderPath('Desktop')) 'lecture_screenshots')
)

$OutDir = Join-Path $ScreensDir (Get-Date -Format 'yyyy-MM-dd_HHmm')
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$screens = [System.Windows.Forms.Screen]::AllScreens
for ($i = 0; $i -lt $screens.Length; $i++) {
    $b = $screens[$i].Bounds
    $primary = if ($screens[$i].Primary) { ' (primary)' } else { '' }
    Write-Host ("  -Screen {0}: {1}x{2} at x={3}, y={4}{5}" -f $i, $b.Width, $b.Height, $b.X, $b.Y, $primary)
}
$bounds = if ($Screen -ge 0) { $screens[$Screen].Bounds } else { [System.Windows.Forms.Screen]::PrimaryScreen.Bounds }
$thumbWidth = 64
$thumbHeight = 36

function Get-ScreenBitmap {
    $bitmap = New-Object System.Drawing.Bitmap $bounds.Width, $bounds.Height
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
    $graphics.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
    $graphics.Dispose()
    $bitmap
}

function Get-GrayThumbnail($bitmap) {
    $small = New-Object System.Drawing.Bitmap $bitmap, $thumbWidth, $thumbHeight
    $gray = New-Object 'int[]' ($thumbWidth * $thumbHeight)
    for ($y = 0; $y -lt $thumbHeight; $y++) {
        for ($x = 0; $x -lt $thumbWidth; $x++) {
            $c = $small.GetPixel($x, $y)
            $gray[$y * $thumbWidth + $x] = [int](($c.R + $c.G + $c.B) / 3)
        }
    }
    $small.Dispose()
    , $gray
}

function Get-ChangedPct($a, $b) {
    $changed = 0
    for ($i = 0; $i -lt $a.Length; $i++) {
        if ([Math]::Abs($a[$i] - $b[$i]) -gt 25) { $changed++ }
    }
    100.0 * $changed / $a.Length
}

$stopFile = Join-Path $OutDir 'stop'
Write-Host "Saving to $OutDir every $IntervalSec s when >= $MinChangedPct% of the screen changed. Ctrl+C or a file named 'stop' in that folder stops it."
$lastSaved = $null
$previous = $null
$count = 0
while (-not (Test-Path $stopFile)) {
    $bitmap = Get-ScreenBitmap
    $thumb = Get-GrayThumbnail $bitmap
    $isStable = $null -ne $previous -and (Get-ChangedPct $thumb $previous) -lt $MinChangedPct
    $isNew = $null -eq $lastSaved -or (Get-ChangedPct $thumb $lastSaved) -ge $MinChangedPct
    $previous = $thumb
    if ($isStable -and $isNew) {
        $count++
        $path = Join-Path $OutDir ("{0:D4}_{1}.png" -f $count, (Get-Date -Format 'HHmmss'))
        $bitmap.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
        $lastSaved = $thumb
        Write-Host "saved $path"
    }
    $bitmap.Dispose()
    Start-Sleep -Seconds $IntervalSec
}
Remove-Item $stopFile
Write-Host "Stopped, $count screenshots in $OutDir"
