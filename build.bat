@echo off
chcp 65001 >nul
echo Установка qmoney-payments для разработки...
echo.

echo Обновление pip...
python -m pip install --upgrade pip

echo.
echo Установка пакета в режиме разработки...
pip install -e ".[dev]"

echo.
echo Установка завершена!
echo.
echo Доступные команды:
echo   pytest          - запуск тестов
echo   black .         - форматирование кода  
echo   flake8 src      - проверка стиля
echo   python -m build - сборка пакета
pause