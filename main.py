from textual.app import App, ComposeResult
from textual.containers import Vertical, Horizontal
from textual.widgets import Static
from textual.binding import Binding
from textual.reactive import reactive
from textual.widgets import Label
import pyfiglet

class SelectablePanel(Static):
    """A custom widget that displays an icon and text."""
    selected = reactive(False)

    def __init__(self, label: str, **kwargs):
        super().__init__(**kwargs)
        self.label = label

    def watch_selected(self, selected: bool) -> None:
        # Update the visual state when 'selected' changes
        if(selected):        
            self.update(f">{self.label}<")
        else:
            self.update(f" {self.label} ")
        self.set_class(selected, "is-selected")

class TestApp(App):
    BINDINGS = [
        Binding("up", "move_cursor('up')", "Up", show=False),
        Binding("down", "move_cursor('down')", "Down", show=False),
        Binding("enter", "select_item", "Select"),
        Binding("ctrl+c", "quit", "Quit"),
    ]

    CSS = """
    Screen { 
        align: center middle; 
    }
    #main { 
        width: 50%;   
        height: auto;  
        border: round white;
        padding: 1 1;
        align: center middle;
    }
    
    
    .panel {
        border: none;
        width: 100%;
        height: 1;
        content-align: center middle;
        color: $text-muted;
    }
    .is-selected {
        border: none;
        width: 100%;
        height: 1;
        content-align: center middle;
        color: $text;
        text-style: bold;
    }

    #menu-title {
        width: 100%;
        content-align: center middle;
        text-style: bold;
        
        
    }
    #warning {
        width: 100%;
        height: auto;
        content-align: center middle;
        text-align: center;

        color: red;
        text-style: bold;
            
    }
    """

    # Track current position in a 2x2 grid
    cursor_Pos = reactive(0)

    def compose(self) -> ComposeResult:
        fig = pyfiglet.Figlet(font='slscript')
        header_text = fig.renderText("M E N U")

        with Vertical(id="main"):
            yield Label(header_text, id="menu-title")
            yield Label("", id="warning")
            yield SelectablePanel("item do some cool stuff p00", id="p00", classes="panel")
            yield SelectablePanel("item other stuff p01",  id="p01", classes="panel")
            yield SelectablePanel("item these are many different things of different lengths and such they are intresgint p02",  id="p02", classes="panel")
            yield SelectablePanel("item p03",  id="p03", classes="panel")

    def on_mount(self) -> None:
        self.update_highlight()
        self.checkColors()

    def checkColors(self):
        if self.app.console.color_system != "truecolor":
            warning = self.query_one("#warning", Label)
            warning.update(
                'Your terminal is restricted to 256 colors!\n'
                'This means many visual elements will not render correctly!\n'
                'You may still play, but visibility and experience may be limited.\n'
                'Recommended terminal:'
                '[bold green link="https://hyper.is/"]Hyper Terminal (https://hyper.is/)[/] '
            )

    def action_move_cursor(self, direction: str) -> None:
        panels = self.query(SelectablePanel)
        count = len(panels)
        if count > 0:
            if direction == "up": 
                self.cursor_Pos = (self.cursor_Pos - 1) % count
            if direction == "down": 
                self.cursor_Pos = (self.cursor_Pos + 1) % count
            self.update_highlight()

    def update_highlight(self) -> None:
        # Reset all panels
        for i, panel in enumerate(self.query(SelectablePanel)):
            panel.selected = (i == self.cursor_Pos)
        
    def action_select_item(self) -> None:
        active = self.query_one(".is-selected", SelectablePanel)
        self.notify(f"Selected: {active.label}")

if __name__ == "__main__":
    
    TestApp().run()
    
    app = TestApp()
    # This creates a local web server for this specific app
