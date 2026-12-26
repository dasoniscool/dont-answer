cd /d/Claude/projects/dont-answer/work/look
B="/d/Downloads/blender.exe -b --factory-startup -P ../../tools/monster/look.py -- D:/Claude/projects/dont-answer/work/look"
$B $@ 2>&1 | grep -iE "error|Traceback|line " | grep -v HIP; true
