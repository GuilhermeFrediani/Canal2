$ErrorActionPreference = 'Stop'
$cmd = 'reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management" /v PagingFiles /t REG_MULTI_SZ /d "C:\pagefile.sys 32768 32768|D:\pagefile_ep002.sys 49152 65536" /f'
schtasks /Create /TN "Canal2_PageFile" /TR "powershell -NoProfile -Command $cmd" /SC ONCE /ST 00:00 /F /RL HIGHEST
schtasks /Run /TN "Canal2_PageFile"
Start-Sleep 5
reg query "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management" /v PagingFiles
schtasks /Delete /TN "Canal2_PageFile" /F
