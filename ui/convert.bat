@echo off
call ..\.venv\Scripts\activate

set UI_FILE=baseui.ui
set OUT_FILE=..\Uis\baseui.py

pyuic5 %UI_FILE% -x -o %OUT_FILE%
powershell -Command "(Get-Content %OUT_FILE%) | Where-Object {$_ -notmatch 'import res_rc'} | Set-Content %OUT_FILE%"


set UI_FILE=bodyMods.ui
set OUT_FILE=..\Uis\bodyMods.py

pyuic5 %UI_FILE% -x -o %OUT_FILE%
powershell -Command "(Get-Content %OUT_FILE%) | Where-Object {$_ -notmatch 'import res_rc'} | Set-Content %OUT_FILE%"


set UI_FILE=main.ui
set OUT_FILE=..\Uis\main.py

pyuic5 %UI_FILE% -x -o %OUT_FILE%
powershell -Command "(Get-Content %OUT_FILE%) | Where-Object {$_ -notmatch 'import res_rc'} | Set-Content %OUT_FILE%"


set UI_FILE=Merchandise.ui
set OUT_FILE=..\Uis\Merchandise.py

pyuic5 %UI_FILE% -x -o %OUT_FILE%
powershell -Command "(Get-Content %OUT_FILE%) | Where-Object {$_ -notmatch 'import res_rc'} | Set-Content %OUT_FILE%"


set UI_FILE=EditStyle.ui
set OUT_FILE=..\Uis\EditStyle.py

pyuic5 %UI_FILE% -x -o %OUT_FILE%
powershell -Command "(Get-Content %OUT_FILE%) | Where-Object {$_ -notmatch 'import res_rc'} | Set-Content %OUT_FILE%"


set UI_FILE=SelectItem.ui
set OUT_FILE=..\Uis\SelectItem.py

pyuic5 %UI_FILE% -x -o %OUT_FILE%
powershell -Command "(Get-Content %OUT_FILE%) | Where-Object {$_ -notmatch 'import res_rc'} | Set-Content %OUT_FILE%"