from textual.app import App, ComposeResult
from textual.containers import Vertical, Horizontal
from textual.widgets import Static
from textual.binding import Binding

class mainApp(App):
    BINDINGS = [
        Binding("ctrl+c", "quit", "Quit")  # Use Ctrl+C instead
    ]

    CSS = """
    #main {
        width: 100;    
        height: 30;     
        border: solid white; 
        align: center middle;
        padding: 1;
    }

    .panel {
        border: solid blue;  
        padding: 1;
    }
    """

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
