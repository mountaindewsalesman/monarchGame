from textual.app import App, ComposeResult
from textual.containers import Vertical
from textual.widgets import Static
from textual.reactive import reactive
import asyncio

class LiveTextApp(App):
    # Create a reactive variable
    counter: reactive[int] = reactive(0)

    def compose(self) -> ComposeResult:
        # Add a Static widget to display text
        yield Vertical(
            Static("Starting...", id="live_text")
        )

    async def on_mount(self) -> None:
        # Start a background task to update the counter
        self.set_interval(1, self.update_counter)

    def update_counter(self) -> None:
        # Update the reactive variable
        self.counter += 1
        # Update the text in the widget
        live_widget = self.query_one("#live_text", Static)
        live_widget.update(f"Counter: {self.counter}")

if __name__ == "__main__":
    LiveTextApp().run()
