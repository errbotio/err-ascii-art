from errbot import BotPlugin, botcmd
from pyfiglet import Figlet


class AsciiArt(BotPlugin):
    """Ascii Art related commands."""

    @botcmd
    def big(self, mess, args: str) -> str:
        """Generates a big version of what you want to say."""
        if not args.strip():
            return "Please provide some text to render."
        rendered = Figlet(font="slant").renderText(args)
        return f"```\n{rendered}\n```"
