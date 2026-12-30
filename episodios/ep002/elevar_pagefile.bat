@echo off
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management" /v PagingFiles /t REG_MULTI_SZ /d "C:\pagefile.sys 32768 32768|D:\pagefile_ep002.sys 49152 65536" /f
exit /b %ERRORLEVEL%
