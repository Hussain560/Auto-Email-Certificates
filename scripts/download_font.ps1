# Download Montserrat Bold font for certificates

$fontUrl = "https://github.com/JulietaUla/Montserrat/raw/master/fonts/ttf/Montserrat-Bold.ttf"
$templatesPath = Join-Path -Path $PSScriptRoot -ChildPath "..\templates"
$fontPath = Join-Path -Path $templatesPath -ChildPath "font.ttf"

# Create templates directory if it doesn't exist
if (-not (Test-Path $templatesPath)) {
    New-Item -Path $templatesPath -ItemType Directory -Force
}

try {
    Write-Host "Downloading Montserrat Bold font..."
    Invoke-WebRequest -Uri $fontUrl -OutFile $fontPath
    Write-Host "Font downloaded successfully to: $fontPath"
} catch {
    Write-Error "Failed to download font: $_"
    exit 1
}

# Verify file was downloaded
if (Test-Path $fontPath) {
    Write-Host "Font file verified successfully!"
} else {
    Write-Error "Font file not found after download!"
    exit 1
}