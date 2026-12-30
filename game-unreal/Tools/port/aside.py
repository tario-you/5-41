"""import aside : from this line on the program stands still while the game is open. Somebody else does it (Tools/run/aside.sh): who stands still can't start again by themselves."""
import os, subprocess
subprocess.Popen(['/bin/zsh', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'run', 'aside.sh'), str(os.getpid())], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
