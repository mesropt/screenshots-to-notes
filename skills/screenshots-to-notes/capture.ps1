# Captures the screen every few seconds during a lecture and saves a PNG only when the picture has
# changed (a new slide) and then stayed the same for one more capture, so short overlays (player
# controls, the Win+Shift+S dimming, a window flashing by) are not saved.
# Stop with Ctrl+C or by creating a file named 'stop' in the session folder.
#
#   powershell -ExecutionPolicy Bypass -File capture.ps1 [-IntervalSec 1] [-MinChangedPct 2] [-Screen N] [-ScreensDir <path>] [-IdleStopMin 59]
#   powershell -ExecutionPolicy Bypass -File capture.ps1 -Identify   # monitor numbers, 10 s on / 1 s off, up to 5 min
#
# Monitors are numbered from 1, left to right (printed at start); without -Screen it captures the primary one.
# Screenshots go to <ScreensDir>\<date_time>\; -ScreensDir defaults to lecture_screenshots on the Desktop.
# If the speaker's webcam makes it save too often, raise -MinChangedPct (e.g. 15).
# With no new slide for -IdleStopMin minutes (default 59, 0 = never) it stops by itself.

param(
    [int]$IntervalSec = 1,
    [double]$MinChangedPct = 2,
    [int]$Screen = 0,
    [string]$ScreensDir = (Join-Path ([Environment]::GetFolderPath('Desktop')) 'lecture_screenshots'),
    [double]$IdleStopMin = 59,
    [switch]$Identify
)

# Without this, on a scaled display (e.g. 125%) Windows reports smaller bounds and the capture is cropped.
Add-Type 'using System; using System.Runtime.InteropServices; public static class Dpi { [DllImport("user32.dll")] public static extern bool SetProcessDpiAwarenessContext(IntPtr value); }'
[Dpi]::SetProcessDpiAwarenessContext([IntPtr]-4) | Out-Null  # per-monitor aware v2
Add-Type -AssemblyName System.Windows.Forms, System.Drawing

# Each label: @{ Bounds = <monitor bounds>; Text = '...' }, shown in the top left corner of that monitor.
function Show-ScreenLabels($labels, [int]$seconds) {
    $font = New-Object System.Drawing.Font('Segoe UI', 28, [System.Drawing.FontStyle]::Bold)
    $forms = foreach ($label in $labels) {
        $size = [System.Windows.Forms.TextRenderer]::MeasureText($label.Text, $font)
        $form = New-Object System.Windows.Forms.Form
        $form.FormBorderStyle = 'None'
        $form.StartPosition = 'Manual'
        $form.TopMost = $true
        $form.ShowInTaskbar = $false
        $form.Bounds = New-Object System.Drawing.Rectangle ($label.Bounds.X + 40), ($label.Bounds.Y + 40), ($size.Width + 40), ($size.Height + 20)
        $form.BackColor = 'Black'
        $form.Opacity = 0.8
        $text = New-Object System.Windows.Forms.Label
        $text.Dock = 'Fill'
        $text.TextAlign = 'MiddleCenter'
        $text.ForeColor = 'White'
        $text.Font = $font
        $text.Text = $label.Text
        $form.Controls.Add($text)
        $form.Show()
        $form
    }
    $until = (Get-Date).AddSeconds($seconds)
    while ((Get-Date) -lt $until) {
        [System.Windows.Forms.Application]::DoEvents()
        Start-Sleep -Milliseconds 50
    }
    $forms | ForEach-Object { $_.Close() }
}

# Numbered by position (left to right, then top to bottom), so the numbers survive reboots as long
# as the display layout stays the same.
$screens = @([System.Windows.Forms.Screen]::AllScreens | Sort-Object { $_.Bounds.X }, { $_.Bounds.Y })
for ($i = 0; $i -lt $screens.Length; $i++) {
    $b = $screens[$i].Bounds
    $primary = if ($screens[$i].Primary) { ' (primary)' } else { '' }
    Write-Host ("  -Screen {0}: {1}x{2} at x={3}, y={4}{5}" -f ($i + 1), $b.Width, $b.Height, $b.X, $b.Y, $primary)
}
if ($Identify) {
    # Number in the top left corner of every monitor: 10 s on, 1 s off, for at most 5 minutes.
    $labels = for ($i = 0; $i -lt $screens.Length; $i++) { @{ Bounds = $screens[$i].Bounds; Text = "$($i + 1)" } }
    $until = (Get-Date).AddMinutes(5)
    while ((Get-Date) -lt $until) {
        Show-ScreenLabels $labels 10
        Start-Sleep -Seconds 1
    }
    Write-Host 'identify timed out'
    exit
}
$bounds = if ($Screen -ge 1) { $screens[$Screen - 1].Bounds } else { [System.Windows.Forms.Screen]::PrimaryScreen.Bounds }
Show-ScreenLabels @(@{ Bounds = $bounds; Text = 'stn records this screen' }) 3

$OutDir = Join-Path $ScreensDir (Get-Date -Format 'yyyy-MM-dd_HHmm')
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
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
$lastSavedAt = Get-Date
while (-not (Test-Path $stopFile)) {
    if ($IdleStopMin -gt 0 -and ((Get-Date) - $lastSavedAt).TotalMinutes -ge $IdleStopMin) {
        Write-Host "No new slide for $IdleStopMin min: stopping"
        break
    }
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
        $lastSavedAt = Get-Date
        Write-Host "saved $path"
    }
    $bitmap.Dispose()
    Start-Sleep -Seconds $IntervalSec
}
Remove-Item $stopFile -ErrorAction SilentlyContinue
Write-Host "Stopped, $count screenshots in $OutDir"
Show-ScreenLabels @(@{ Bounds = $bounds; Text = 'stn stopped' }) 3
