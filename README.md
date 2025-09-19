enter terminal and input this instruction：
pyinstaller --onefile --windowed --icon=icon.ico --name=King-Game --add-data "background_music.mp3;." app.py
Then you can get a exe file under dist.

在终端进入文件目录下输入命令
pyinstaller --onefile --windowed --icon=icon.ico --name=King-Game --add-data "background_music.mp3;." app.py
即可打包,在dist目录下可以找到exe文件。
