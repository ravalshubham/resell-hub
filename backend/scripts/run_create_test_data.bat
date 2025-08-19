@echo off
cd backend
..\venv\Scripts\python.exe manage.py shell -c "exec(open('scripts/create_test_data.py').read())"
