class LogoPrinter:
    OLED_ASCII_LOGO = [
        "  _.             ._  ",
        "  \\ `-._     _.-' /  ",
        ".  `.   `-v-'   .'  .",
        " .   `-._ @ _.-'   . ",
        "         \\ /         ",
        "         | |         ",
        "         | |         ",
        "      hearttail      ",
    ]

    CONSOLE_ASCII_LOGO = r"""
_.                                             ._
\ `-.__                                   __.-' /
 \      ``--..__                 __..--''      /
  \             ``--..__v__..--''             /
o  `.                                       .'  o
     `-.             .-. .-.             .-'
 .      `-.         (   V   )         .-'      .
          `-._       `.   .'       _.-'
              `-._     `.'     _.-'
                  `.         .'
                    \       /
                     |     |
                     |     |
                     |     |
                     |     |

       _                 _   _        _ _ 
      | |_  ___ __ _ _ _| |_| |_ __ _(_) |
      | ' \/ -_) _` | '_|  _|  _/ _` | | |
      |_||_\___\__,_|_|  \__|\__\__,_|_|_|
"""

    def __init__(self, display):
        self._display = display
        return

    def print_oled_logo(self):
        self._display.fill(0)
        for idx, text in enumerate(self.OLED_ASCII_LOGO):
            x_pos = (128 - len(text) * 8) // 2
            y_pos = idx * 8
            self._display.text(text, x_pos, y_pos)
        self._display.show()

    def print_console_logo(self):
        print(self.CONSOLE_ASCII_LOGO)
