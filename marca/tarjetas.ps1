$raiz = Split-Path $PSScriptRoot
$perfil = Join-Path $env:TEMP ("tarjetas-ges-"+[guid]::NewGuid())
$edge = "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
foreach($id in 'perfil','services','agent-relay','astravital','qolqe-wallet-qa','psicogni'){
 foreach($lang in 'es','en'){
  if(($id -eq 'services' -and $lang -eq 'es') -or ($id -eq 'perfil' -and $lang -eq 'en')){continue}
  $nombre=if($id -eq 'perfil'){"granit-social"}else{"ges-$id-$lang"}
  $url=([uri](Join-Path $PSScriptRoot 'tarjeta.html')).AbsoluteUri+"#$id/$lang"
  $destino=Join-Path $raiz "img\$nombre.png"
  Start-Process -FilePath $edge -WindowStyle Hidden -Wait -ArgumentList @('--headless','--hide-scrollbars','--disable-gpu','--no-first-run','--no-default-browser-check',("--user-data-dir=`"$perfil`""),'--window-size=1200,630',("--screenshot=`"$destino`""),'--virtual-time-budget=2000',$url)
  Get-Item $destino | Select-Object Name,Length
 }
}
