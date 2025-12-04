Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

$outputPath = "c:\Users\wasif\motivational-app\Semantic_Search\docs\screenshot.png"
$docsDir = "c:\Users\wasif\motivational-app\Semantic_Search\docs"

if (-not (Test-Path $docsDir)) {
    New-Item -ItemType Directory -Path $docsDir -Force
}

Start-Sleep -Seconds 2

$screen = [System.Windows.Forms.Screen]::PrimaryScreen
$bitmap = New-Object System.Drawing.Bitmap($screen.Bounds.Width, $screen.Bounds.Height)
$graphics = [System.Drawing.Graphics]::FromImage($bitmap)
$graphics.CopyFromScreen($screen.Bounds.Location, [System.Drawing.Point]::Empty, $screen.Bounds.Size)
$bitmap.Save($outputPath)
$graphics.Dispose()
$bitmap.Dispose()

Write-Host "Screenshot saved to $outputPath"
