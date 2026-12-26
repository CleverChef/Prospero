# Prospero feature roadmap

The order of entries and their categories live here; they set the order used in the generated FEATURES.md.
Entries are **planned** by default; add `canceled: <reason>` to mark one as canceled.
When a feature has relevant code, its `feature:` docstring supplies the status and details; this file keeps only its position and `category:`.
Roadmap-only entries carry their own `title`, `summary`, `how`, and `dev` fields here.

## @categories
1. Using Prospero
2. Providers — Providers are the pieces that answer your query. Each one looks for a different kind of result, and they all search at the same time.
3. Calculator — The calculator provider evaluates math, including units, and returns an answer you can copy.
4. Applications — The application provider finds and launches programs on your computer.
5. Commands & Power — The command provider runs built-in launcher and system commands. Type the command name and press Enter.
6. Appearance & Themes
7. Configuration & Settings
8. Window & UI
9. Query Box
10. Icons
11. Online, Updates & Offline
12. Command Line — Prospero can be configured and launched from the command line. These arguments are implemented.
13. Integrations — These connect Prospero to other tools. They are not built yet.
14. Planned Providers — These providers are designed but not built yet (the color provider has some experimental work).
15. Performance & Internals
16. Known Issues — These are bugs or rough edges that are still open.
17. Future Ideas — Ideas that are interesting but not committed to yet.

---

## global-hotkey
category: Using Prospero

## the-main-window
category: Using Prospero

## fuzzy-search
category: Using Prospero

## result-navigation
category: Using Prospero

## running-a-result
category: Using Prospero

## terminal-mode
category: Using Prospero

## tray-icon
category: Using Prospero

## auto-start-on-login
category: Using Prospero

## pluggable-providers
category: Providers

## enable-or-disable-a-provider
category: Providers

## one-dataclass-for-results-and-choices
category: Providers

## threaded-search
category: Providers


## custom-result-widgets
category: Providers


## passing-data-between-providers
category: Providers
title: Passing data between providers
summary: A shared "payload" so one provider can hand a value to another.
how:
  Planned. The idea is to type one query, then use a result from one provider as the input for another (for example, calculate with a file's details).
dev:
  Designed in the project notes as a `Payload` type holding a file path, text, number with unit, color, app reference, window handle, process, URI, or a list of these. No implementation exists yet.

## basic-arithmetic
category: Calculator

## readable-numbers
category: Calculator

## scientific-notation
category: Calculator

## different-number-bases
category: Calculator

## multiple-calculations
category: Calculator

## unit-conversion
category: Calculator

## copy-the-answer
category: Calculator

## custom-number-bases
category: Calculator

## graph-calculator
category: Calculator
title: Graph calculator
summary: Draw functions as graphs.
how:
  Not ready for everyday use yet. The plan is to show one or more graphs in a pane. The current approach using `pyqtgraph` is being evaluated because it is not yet fast and intuitive.
dev:
  `pyqtgraph` is already a dependency. The graphing widget is an experiment on a development branch; the project notes include a PyQtGraph setup reference.

## comparing-values
category: Calculator

## friendlier-output
category: Calculator

## custom-functions-constants-and-units
category: Calculator
title: Custom functions, constants, and units
summary: Add your own functions, constants, and units.
how:
  Planned. One idea is a custom function that runs a Python snippet in a subprocess.
dev:
  Needs a definition format and a loader. Related to the configurable-token work.

## last-answer-token
category: Calculator

## roman-numerals
category: Calculator

## value-charts
category: Calculator
title: Value charts
summary: Draw a small chart for functions like `min` and `max` to show the values visually.
how:
  Planned. Would only appear when the expression evaluates to those functions.
dev:
  Depends on the graphing work and the richer value output.


## launch-applications
category: Applications

## app-icons
category: Applications

## recent-files
category: Applications

## search-shortcuts-by-path
category: Applications

## deduplicate-apps
category: Applications

## open-a-file-with-an-app
category: Applications
title: Open a file with an app
summary: A bridge between the application provider and the planned file-system provider.
how:
  Planned. The idea is to pick a file and then pick the app to open it with.
dev:
  Depends on the inter-provider payload design and the file-system provider.

## quit
category: Commands & Power

## shut-down
category: Commands & Power

## restart
category: Commands & Power

## hibernate
category: Commands & Power

## sleep
category: Commands & Power

## lock
category: Commands & Power

## check-for-updates
category: Commands & Power

## scheduled-startup-tasks
category: Commands & Power

## version
category: Commands & Power

## timed-commands
category: Using Prospero
title: Timed commands
summary: Trigger any result after a delay.
how:
  Planned. For example, schedule a selected result to run after 5 minutes.
dev:
  Global feature idea (not command-provider specific): would need delay parsing/scheduling and a way to run a chosen result later.


## goodbye-message-on-shutdown
category: Commands & Power

## logout
category: Commands & Power

## custom-commands
category: Commands & Power

## window-commands
category: Commands & Power

## system-dark-light-mode
category: Appearance & Themes

## custom-themes
category: Appearance & Themes

## global-color-calculator
category: Appearance & Themes

## animated-theme-change
category: Appearance & Themes

## font-customization
category: Appearance & Themes

## window-shadow
category: Appearance & Themes

## toml-config-file
category: Configuration & Settings

## per-feature-config-files
category: Configuration & Settings

## config-auto-reload
category: Configuration & Settings

## maximum-results
category: Configuration & Settings
title: Maximum results
status: planned
summary: Control how many results a provider returns.
details:
  Planned. The config field `general.results_box.maximum_results` exists (default `5`), but the limit is not wired into provider result handling yet.
dev:
  Config field is defined in `src/configs/categories/general_category.py`; result limiting still needs to be applied where providers/results are collected.

## window-position-and-size
category: Configuration & Settings

## every-config-as-a-command-line-argument
category: Configuration & Settings

## settings-window
category: Configuration & Settings
title: Settings window
summary: A proper window for editing settings instead of the file.
how:
  Not released yet. The design is a foldable category tree on the left and the active settings on the right, with live preview.
dev:
  Work lives on the `settings-implementation` branch. Settings widgets come in categories and value types (checkbox, combo box, line edit, spin box, color edit, file and folder pickers), and can depend on or inherit from other settings.

## config-inheritance-and-dependencies
category: Configuration & Settings




## open-and-close-animation
category: Window & UI

## focused-result-bar
category: Window & UI

## scroll-to-the-focused-result
category: Window & UI

## remember-window-position
category: Window & UI

## suggestions-and-autofill
category: Window & UI




## changelog-after-update
category: Window & UI

## customizable-placeholder
category: Query Box





## loading-animation
category: Query Box

## result-count-token
category: Query Box

## provider-count-token
category: Query Box


## custom-shell-tokens
category: Query Box

## query-presets
category: Query Box
title: Query presets
summary: Save and reuse favourite queries.
how:
  Planned.
dev:
  Not designed in detail yet.

## provider-defined-placeholder-tokens
category: Query Box


## icon-loading
category: Icons

## loading-spinner-and-default-icon
category: Icons

## icon-caching
category: Icons

## segoe-icon-support
category: Icons


## auto-updater
category: Online, Updates & Offline

## custom-update-server
category: Online, Updates & Offline

## offline-mode
category: Online, Updates & Offline

## network-client
category: Online, Updates & Offline



## @command_line
category: Command Line

## everything-search
category: Integrations
title: Everything search
summary: Use the Everything tool to search files quickly.
how:
  Planned as part of the file-system provider.
dev:
  Would talk to Everything's SDK or its command-line interface.

## clipboard-monitoring
category: Integrations
title: Clipboard monitoring
summary: Watch the clipboard and offer quick actions for what it holds.
how:
  Planned. Copy something, then open Prospero to see suggested actions.
dev:
  Would need a clipboard watcher and a provider that reacts to changes.

## tags-and-aliases
category: Integrations
title: Tags and aliases
summary: Search results by tag or alias instead of only by name.
how:
  Planned. Typing a tag like `Power` would show all power-related commands.
dev:
  Would add tags to results and include them in matching.

## file-system-provider
category: Planned Providers
title: File System Provider
summary: Browse files and folders from the launcher.
how:
  Planned: search by any part of a path, see file details, multi-select with `,`, and open a file with an app.
dev:
  Intended to use the Everything tool for search and the Windows registry for "Open With" details.

## volume-provider
category: Planned Providers
title: Volume Provider
summary: Adjust system and per-app volume.
how:
  Planned syntax like `Volume 5` or `<App Name> Volume 5`.
dev:
  Would show a slider widget and control the Windows audio session.

## color-provider
category: Planned Providers
title: Color Provider
summary: Deal with colors: pick, convert, and mix them.
how:
  Planned features include a color wheel, mode conversion (for example hex to RGB), mixing colors, and a palette. Experimental code exists but is not on the main branch yet.
dev:
  Built on the shared `src/color_calculator/` module, which uses `coloraide`.

## terminal-shell-provider
category: Planned Providers
title: Terminal / Shell Provider
summary: Run commands and watch their output live.
how:
  Planned: type a command and see standard output update in the result.
dev:
  Would stream process output into a custom result widget.

## share-provider
category: Planned Providers
title: Share Provider
summary: Share content to other apps, such as a messaging app.
how:
  Planned; the exact sharing targets are still being decided.
dev:
  Depends on the inter-provider payload design.

## lyrics-provider
category: Planned Providers
title: Lyrics Provider
summary: Show lyrics for the song that is playing.
how:
  Planned. Would show lyrics as a result.
dev:
  Would need a media-session reader and a lyrics source.



## optional-dependency-manager
category: Performance & Internals

## lower-memory-use
category: Performance & Internals
title: Lower memory use
status: in progress
summary: Reduce how much memory the app uses.
how:
  Ongoing work. Some improvements are already in place, but memory use is still being reduced.
dev:
  Goals include caching and reusing `QImage`/`QPixmap`, loading constants only when needed, and tracking and freeing Qt objects as soon as they are unused.


## vim-mode
category: Performance & Internals
title: VIM mode
summary: Edit the query and select results with VIM-style keys.
how:
  Planned. Default mode would be Insert, with a Normal mode using `h`/`l`, `j`/`k`, `w`/`b`/`$`, `a`/`i`, `dd`, and more.
dev:
  Would add a key-handling mode layer to the query box and results list.

## multi-command
category: Performance & Internals

## @known_issues
category: Known Issues
title: Known Issues
summary: These are bugs or rough edges that are still open.
label: Open issues
how:
  - Widgets inside layouts do not have antialiasing, so some animations look slightly rough.
  - The hotkey does not trigger when an administrator application is focused on windows.
  - A scientific number cannot have a unit attached.
  - A percent number cannot have a unit attached.
  - A constant next to a number can be misread (for example, `1pi` becomes a wrong number).

## @future_ideas
category: Future Ideas
title: Future Ideas
summary: Ideas that are interesting but not planned yet.
label: Open ideas
how:
  - 3D graphs in the calculator (overkill, but fun).
  - A small chart for `min` and `max` results.
  - A share target picker.
  - Color picker for Color-Provider
