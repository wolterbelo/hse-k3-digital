# Menampilkan alamat IP laptop yang bisa dipakai HP di jaringan (WiFi) yang sama.
# Dipakai oleh jalankan.bat, siapkan-wifi.bat, dan buat-apk.bat.
$ips = Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
  Where-Object {
    $_.AddressState -eq 'Preferred' -and
    $_.IPAddress -notlike '127.*' -and $_.IPAddress -notlike '169.254.*' -and
    $_.InterfaceAlias -notlike 'vEthernet*' -and $_.InterfaceAlias -notlike '*Loopback*'
  } |
  Sort-Object { if ($_.InterfaceAlias -like 'Wi-Fi*' -or $_.InterfaceAlias -like 'WLAN*') { 0 } else { 1 } }

if (-not $ips) {
  Write-Host '  Laptop belum tersambung ke jaringan. Sambungkan ke WiFi dulu.'
  exit 1
}
foreach ($ip in $ips) {
  Write-Host ('  {0,-26} http://{1}:8000' -f $ip.InterfaceAlias, $ip.IPAddress)
}
