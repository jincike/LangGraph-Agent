source venv/bin/activate

venv/bin/python -m pip install -r requirements.txt --break-system-packages

export PYTHONIOENCODING=utf-8

PYTHONUTF8=1 python main.py

请输入(Utf-8)>>> 计算3*6
multiply_fun tool is called
18