from textual.app import App, ComposeResult
from textual.containers import Vertical, Horizontal
from textual.widgets import Static
from textual.binding import Binding

class mainApp(App):
    BINDINGS = [
        Binding("ctrl+c", "quit", "Quit")  # Use Ctrl+C instead
    ]

    CSS = """
    Screen {
        align: center middle;
    }
    #main {
        width: 100;    
        height: 30;     
        border: solid white; 
    }

        /* 1. Force the horizontal rows to share the vertical space equally */
    Horizontal {
        height: 1fr; 
    }

        /* 2. Force panels to stretch and share the layout equally */
    .panel {
        border: solid blue;  
        padding: 1;
        width: 1fr;
        height: 1fr;
        content-align: center middle; /* Optional: Centers the text inside the panel */
    }    """

    def compose(self) -> ComposeResult:
        with Vertical(id="main"):
            with Horizontal():
                yield Static("Top Left", classes="panel")
                yield Static("Top Right", classes="panel")
            with Horizontal():
                yield Static("Bottom Left", classes="panel")
                yield Static("Bottom Right", classes="panel")

if __name__ == "__main__":
    mainApp().run()
