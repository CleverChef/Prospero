"""feature: every-config-as-a-command-line-argument
title: Every config as a command-line argument
status: implemented
summary: Any setting can be given on the command line.

## Details

For example, `--general.results_box.maximum_results 10`. The config parser accepts dotted setting names.

## Developer notes

Enabled by `cli_parse_args` on the settings model, with unknown arguments ignored so the app's own parser still works.

feature: @command_line
title: Command Line
status: planned
summary: Prospero can be configured and launched from the command line. These arguments are implemented.

## Details

```
prospero [options]

-v, --version            print the version and exit
-c, --config <path>      use a specific config file
-d, --debug              enable debug logging and the debug provider
--cli                    run in the terminal instead of the window
--hidden                 start with no window (used by autostart)
--theme <path>           use one theme file for dark and light
--dark-theme <path>      set the dark theme file
--light-theme <path>     set the light theme file
--offline                never connect to the internet
--update-domain <url>    use a custom update server
```

## Developer notes

Parsed with `argparse` in `src/arg_parser.py`. Unknown arguments are ignored so that the config's own command-line source can also read dotted setting names.


"""

import argparse
from pathlib import Path
from typing import TYPE_CHECKING, Protocol, cast

from constants import APPLICATION_NAME, VERSION

if TYPE_CHECKING:

    class ArgParserNamespace(Protocol):
        "Represents parsed arguments' Namespace. Implemented only for type checking."

        cli: bool
        debug: bool
        offline: bool
        hidden: bool
        schtasks_handler: list[str] | None
        config: list[Path] | None
        theme: list[Path] | None
        dark_theme: list[Path] | None
        light_theme: list[Path] | None
        update_domain: list[str] | None


_parser = argparse.ArgumentParser(prog=APPLICATION_NAME.title())

_ = _parser.add_argument("-v", "--version", action="version", version=str(VERSION))
_ = _parser.add_argument("-c", "--config", type=Path, nargs=1, help="Set config file.")
_ = _parser.add_argument("-d", "--debug", action="store_true", help="Set log level to debug.")
_ = _parser.add_argument("--cli", action="store_true", help="Start in cli mode.")
_ = _parser.add_argument("--theme", type=Path, nargs=1, help="Theme file for both dark and light.")
_ = _parser.add_argument("--hidden", action="store_true", help="Start with no window spawn.")
_ = _parser.add_argument("--dark-theme", type=Path, nargs=1, help="Set dark theme file.")
_ = _parser.add_argument("--light-theme", type=Path, nargs=1, help="Set light theme file.")
_ = _parser.add_argument("--offline", action="store_true", help="Never connects to internet.")
_ = _parser.add_argument("--update-domain", nargs=1, type=str, help="Set domain to fetch update.")
_ = _parser.add_argument("--schtasks-handler", nargs=2, type=str, help=argparse.SUPPRESS)

args, leftovers = cast("tuple[ArgParserNamespace, list[str]]", _parser.parse_known_args())

del _
del _parser

__all__ = ["args", "leftovers"]

# TODO: Add help for cli args for configs and themes too.
