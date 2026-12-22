# Records the integrity check and the test that locks the README numbers. Run from the repository root: vhs assets/demo/verify-light.tape
Output assets/demo/verify-light.gif
Set Shell "bash"
Set FontSize 16
Set Width 1100
Set Height 360
Set Padding 20
Set Theme "Github"
Set TypingSpeed 45ms
Env PS1 "$ "
Hide
Type "clear" Enter
Show
Type "python3 -I make_provenance.py --verify | tail -n 1" Sleep 500ms Enter
Sleep 3s
Type "python3 -I -m unittest discover -s tests_readme 2>&1 | tail -n 3" Sleep 500ms Enter
Sleep 5s
