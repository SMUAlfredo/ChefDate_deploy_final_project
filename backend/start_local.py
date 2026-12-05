"""Run Django for the local launcher until its control pipe closes."""

import sys
from _thread import interrupt_main
from threading import Thread

from manage import main


def stop_when_launcher_exits():
    # Interrupt Django when the local launcher's control pipe closes.
    sys.stdin.buffer.read()
    interrupt_main()


if __name__ == '__main__':
    Thread(target=stop_when_launcher_exits, daemon=True).start()
    main()
# VA
