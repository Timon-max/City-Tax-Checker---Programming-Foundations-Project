# Start screen and menu (see Program Flow.md, Step 0)


def show_start_screen():
    pass


def ask_menu_choice():
    # Returns "1", "2" or "3", asks again on any other input
    pass


def ask_yes_no(question):
    """Return True for yes/y, False for no/n (any case), ask again otherwise."""
    while True:
        answer = input(question).strip().lower()
        if answer in ("yes", "y"):
            return True
        if answer in ("no", "n"):
            return False
        print("Please answer yes or no")
