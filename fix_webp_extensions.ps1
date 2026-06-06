$root = Resolve-Path .
$docs = Join-Path $root 'docs'
$imageDir = Join-Path $docs 'assets\images'
$renames = @{}

Get-ChildItem -Path $imageDir -Recurse -File | ForEach-Object {
  $bytes = [System.IO.File]::ReadAllBytes($_.FullName)
  if ($bytes.Length -lt 12) {
    return
  }

  $sig1 = [System.Text.Encoding]::ASCII.GetString($bytes, 0, 4)
  $sig2 = [System.Text.Encoding]::ASCII.GetString($bytes, 8, 4)
  if ($sig1 -eq 'RIFF' -and $sig2 -eq 'WEBP' -and $_.Extension.ToLowerInvariant() -ne '.webp') {
    $newPath = [System.IO.Path]::ChangeExtension($_.FullName, '.webp')
    if (Test-Path -LiteralPath $newPath) {
      $newPath = $_.FullName + '.webp'
    }
    Move-Item -LiteralPath $_.FullName -Destination $newPath
    $renames[$_.Name] = [System.IO.Path]::GetFileName($newPath)
  }
}

if ($renames.Count -gt 0) {
  Get-ChildItem -Path $docs -Recurse -File -Include *.html,*.css,*.js,*.json | ForEach-Object {
    $text = [System.IO.File]::ReadAllText($_.FullName)
    $newText = $text
    foreach ($old in $renames.Keys) {
      $newText = $newText.Replace($old, $renames[$old])
    }
    if ($newText -ne $text) {
      [System.IO.File]::WriteAllText($_.FullName, $newText, [System.Text.UTF8Encoding]::new($false))
    }
  }
}

$renames.GetEnumerator() | Sort-Object Name | ForEach-Object {
  "$($_.Key) -> $($_.Value)"
}
