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
related: tray-icon, the-main-window

## the-main-window
category: Using Prospero
related: global-hotkey, open-and-close-animation, window-position-and-size, window-commands, font-customization, window-shadow, remember-window-position, result-count-token

## fuzzy-search
category: Using Prospero
related: pluggable-providers, result-navigation, everything-search

## result-navigation
category: Using Prospero
related: fuzzy-search, running-a-result, scroll-to-the-focused-result, focused-result-bar, suggestions-and-autofill, vim-mode

## running-a-result
category: Using Prospero
related: result-navigation, pluggable-providers, terminal-mode, vim-mode

## terminal-mode
category: Using Prospero
related: running-a-result, custom-shell-tokens, terminal-shell-provider, multi-command

## tray-icon
category: Using Prospero
related: global-hotkey, auto-start-on-login

## auto-start-on-login
category: Using Prospero
related: tray-icon, scheduled-startup-tasks

## pluggable-providers
category: Providers
related: threaded-search, custom-result-widgets, enable-or-disable-a-provider, fuzzy-search, running-a-result, one-dataclass-for-results-and-choices, passing-data-between-providers, maximum-results, volume-provider, color-provider, share-provider, lyrics-provider, optional-dependency-manager

## enable-or-disable-a-provider
category: Providers
related: pluggable-providers, settings-window

## one-dataclass-for-results-and-choices
category: Providers
related: pluggable-providers, custom-result-widgets

## threaded-search
category: Providers
related: pluggable-providers, loading-animation, maximum-results, lower-memory-use


## custom-result-widgets
category: Providers
related: pluggable-providers, one-dataclass-for-results-and-choices


## passing-data-between-providers
category: Providers
related: pluggable-providers, query-presets
title: Passing data between providers
summary: A shared "payload" so one provider can hand a value to another.
how:
  Planned. The idea is to type one query, then use a result from one provider as the input for another (for example, calculate with a file's details).
dev:
  Designed in the project notes as a `Payload` type holding a file path, text, number with unit, color, app reference, window handle, process, URI, or a list of these. No implementation exists yet.

## basic-arithmetic
category: Calculator
related: readable-numbers, multiple-calculations, unit-conversion, graph-calculator, comparing-values, roman-numerals

## readable-numbers
category: Calculator
related: basic-arithmetic, scientific-notation, friendlier-output

## scientific-notation
category: Calculator
related: readable-numbers, different-number-bases

## different-number-bases
category: Calculator
related: scientific-notation, custom-number-bases, roman-numerals

## multiple-calculations
category: Calculator
related: basic-arithmetic, copy-the-answer

## unit-conversion
category: Calculator
related: basic-arithmetic, custom-functions-constants-and-units

## copy-the-answer
category: Calculator
related: multiple-calculations, last-answer-token

## custom-number-bases
category: Calculator
related: different-number-bases, custom-functions-constants-and-units

## graph-calculator
category: Calculator
related: basic-arithmetic, value-charts
title: Graph calculator
summary: Draw functions as graphs.
how:
  Not ready for everyday use yet. The plan is to show one or more graphs in a pane. The current approach using `pyqtgraph` is being evaluated because it is not yet fast and intuitive.
dev:
  `pyqtgraph` is already a dependency. The graphing widget is an experiment on a development branch; the project notes include a PyQtGraph setup reference.

## comparing-values
category: Calculator
related: basic-arithmetic, friendlier-output, value-charts

## friendlier-output
category: Calculator
related: comparing-values, readable-numbers

## custom-functions-constants-and-units
category: Calculator
related: unit-conversion, custom-number-bases
title: Custom functions, constants, and units
summary: Add your own functions, constants, and units.
how:
  Planned. One idea is a custom function that runs a Python snippet in a subprocess.
dev:
  Needs a definition format and a loader. Related to the configurable-token work.

## last-answer-token
category: Calculator
related: copy-the-answer, provider-defined-placeholder-tokens

## roman-numerals
category: Calculator
related: different-number-bases, basic-arithmetic

## value-charts
category: Calculator
related: graph-calculator, comparing-values
title: Value charts
summary: Draw a small chart for functions like `min` and `max` to show the values visually.
how:
  Planned. Would only appear when the expression evaluates to those functions.
dev:
  Depends on the graphing work and the richer value output.


## launch-applications
category: Applications
related: app-icons, recent-files, search-shortcuts-by-path, deduplicate-apps, open-a-file-with-an-app, icon-caching, tags-and-aliases, file-system-provider

## app-icons
category: Applications
related: launch-applications, icon-loading

## recent-files
category: Applications
related: launch-applications, open-a-file-with-an-app

## search-shortcuts-by-path
category: Applications
related: launch-applications, deduplicate-apps

## deduplicate-apps
category: Applications
related: search-shortcuts-by-path, launch-applications

## open-a-file-with-an-app
category: Applications
related: recent-files, launch-applications
title: Open a file with an app
summary: A bridge between the application provider and the planned file-system provider.
how:
  Planned. The idea is to pick a file and then pick the app to open it with.
dev:
  Depends on the inter-provider payload design and the file-system provider.

## quit
category: Commands & Power
related: restart, shut-down

## shut-down
category: Commands & Power
related: restart, quit, goodbye-message-on-shutdown, logout

## restart
category: Commands & Power
related: shut-down, quit, goodbye-message-on-shutdown

## hibernate
category: Commands & Power
related: sleep, lock

## sleep
category: Commands & Power
related: hibernate, lock

## lock
category: Commands & Power
related: sleep, logout, hibernate

## check-for-updates
category: Commands & Power
related: auto-updater, version

## scheduled-startup-tasks
category: Commands & Power
related: auto-start-on-login, custom-commands, timed-commands

## version
category: Commands & Power
related: check-for-updates, changelog-after-update

## timed-commands
category: Using Prospero
related: scheduled-startup-tasks, custom-commands
title: Timed commands
summary: Trigger any result after a delay.
how:
  Planned. For example, schedule a selected result to run after 5 minutes.
dev:
  Global feature idea (not command-provider specific): would need delay parsing/scheduling and a way to run a chosen result later.


## goodbye-message-on-shutdown
category: Commands & Power
related: shut-down, restart

## logout
category: Commands & Power
related: lock, shut-down

## custom-commands
category: Commands & Power
related: scheduled-startup-tasks, window-commands, timed-commands, volume-provider, multi-command

## window-commands
category: Commands & Power
related: custom-commands, the-main-window

## system-dark-light-mode
category: Appearance & Themes
related: custom-themes, global-color-calculator

## custom-themes
category: Appearance & Themes
related: system-dark-light-mode, animated-theme-change, global-color-calculator, font-customization

## global-color-calculator
category: Appearance & Themes
related: system-dark-light-mode, custom-themes, color-provider

## animated-theme-change
category: Appearance & Themes
related: custom-themes, open-and-close-animation

## font-customization
category: Appearance & Themes
related: custom-themes, the-main-window, segoe-icon-support

## window-shadow
category: Appearance & Themes
related: the-main-window, open-and-close-animation

## toml-config-file
category: Configuration & Settings
related: per-feature-config-files, config-auto-reload, every-config-as-a-command-line-argument, config-inheritance-and-dependencies, @command_line

## per-feature-config-files
category: Configuration & Settings
related: toml-config-file, config-inheritance-and-dependencies

## config-auto-reload
category: Configuration & Settings
related: toml-config-file, settings-window, every-config-as-a-command-line-argument

## maximum-results
category: Configuration & Settings
related: pluggable-providers, threaded-search
title: Maximum results
status: planned
summary: Control how many results a provider returns.
details:
  Planned. The config field `general.results_box.maximum_results` exists (default `5`), but the limit is not wired into provider result handling yet.
dev:
  Config field is defined in `src/configs/categories/general_category.py`; result limiting still needs to be applied where providers/results are collected.

## window-position-and-size
category: Configuration & Settings
related: remember-window-position, the-main-window

## every-config-as-a-command-line-argument
category: Configuration & Settings
related: toml-config-file, config-auto-reload, @command_line

## settings-window
category: Configuration & Settings
related: config-auto-reload, enable-or-disable-a-provider, @future_ideas
title: Settings window
summary: A proper window for editing settings instead of the file.
how:
  Not released yet. The design is a foldable category tree on the left and the active settings on the right, with live preview.
dev:
  Work lives on the `settings-implementation` branch. Settings widgets come in categories and value types (checkbox, combo box, line edit, spin box, color edit, file and folder pickers), and can depend on or inherit from other settings.

## config-inheritance-and-dependencies
category: Configuration & Settings
related: per-feature-config-files, toml-config-file




## open-and-close-animation
category: Window & UI
related: the-main-window, animated-theme-change, window-shadow

## focused-result-bar
category: Window & UI
related: result-navigation, scroll-to-the-focused-result

## scroll-to-the-focused-result
category: Window & UI
related: result-navigation, focused-result-bar

## remember-window-position
category: Window & UI
related: window-position-and-size, the-main-window

## suggestions-and-autofill
category: Window & UI
related: customizable-placeholder, result-navigation, query-presets




## changelog-after-update
category: Window & UI
related: auto-updater, version

## customizable-placeholder
category: Query Box
related: provider-defined-placeholder-tokens, suggestions-and-autofill, result-count-token, provider-count-token, custom-shell-tokens, query-presets





## loading-animation
category: Query Box
related: threaded-search, icon-loading

## result-count-token
category: Query Box
related: customizable-placeholder, provider-count-token

## provider-count-token
category: Query Box
related: result-count-token, customizable-placeholder


## custom-shell-tokens
category: Query Box
related: customizable-placeholder, terminal-mode, terminal-shell-provider

## query-presets
category: Query Box
related: customizable-placeholder, suggestions-and-autofill, passing-data-between-providers
title: Query presets
summary: Save and reuse favourite queries.
how:
  Planned.
dev:
  Not designed in detail yet.

## provider-defined-placeholder-tokens
category: Query Box
related: customizable-placeholder, last-answer-token


## icon-loading
category: Icons
related: icon-caching, loading-spinner-and-default-icon, app-icons, loading-animation, segoe-icon-support

## loading-spinner-and-default-icon
category: Icons
related: icon-loading, icon-caching

## icon-caching
category: Icons
related: icon-loading, launch-applications, loading-spinner-and-default-icon, lower-memory-use

## segoe-icon-support
category: Icons
related: icon-loading, font-customization


## auto-updater
category: Online, Updates & Offline
related: check-for-updates, custom-update-server, changelog-after-update, network-client

## custom-update-server
category: Online, Updates & Offline
related: auto-updater, offline-mode

## offline-mode
category: Online, Updates & Offline
related: network-client, custom-update-server, optional-dependency-manager

## network-client
category: Online, Updates & Offline
related: offline-mode, auto-updater, lyrics-provider



## @command_line
category: Command Line
related: every-config-as-a-command-line-argument, toml-config-file

## everything-search
category: Integrations
related: file-system-provider, fuzzy-search
title: Everything search
summary: Use the Everything tool to search files quickly.
how:
  Planned as part of the file-system provider.
dev:
  Would talk to Everything's SDK or its command-line interface.

## clipboard-monitoring
category: Integrations
related: share-provider, tags-and-aliases
title: Clipboard monitoring
summary: Watch the clipboard and offer quick actions for what it holds.
how:
  Planned. Copy something, then open Prospero to see suggested actions.
dev:
  Would need a clipboard watcher and a provider that reacts to changes.

## tags-and-aliases
category: Integrations
related: launch-applications, clipboard-monitoring
title: Tags and aliases
summary: Search results by tag or alias instead of only by name.
how:
  Planned. Typing a tag like `Power` would show all power-related commands.
dev:
  Would add tags to results and include them in matching.

## file-system-provider
category: Planned Providers
related: everything-search, launch-applications
title: File System Provider
summary: Browse files and folders from the launcher.
how:
  Planned: search by any part of a path, see file details, multi-select with `,`, and open a file with an app.
dev:
  Intended to use the Everything tool for search and the Windows registry for "Open With" details.

## volume-provider
category: Planned Providers
related: custom-commands, pluggable-providers
title: Volume Provider
summary: Adjust system and per-app volume.
how:
  Planned syntax like `Volume 5` or `<App Name> Volume 5`.
dev:
  Would show a slider widget and control the Windows audio session.

## color-provider
category: Planned Providers
related: global-color-calculator, pluggable-providers
title: Color Provider
summary: Deal with colors: pick, convert, and mix them.
how:
  Planned features include a color wheel, mode conversion (for example hex to RGB), mixing colors, and a palette. Experimental code exists but is not on the main branch yet.
dev:
  Built on the shared `src/color_calculator/` module, which uses `coloraide`.

## terminal-shell-provider
category: Planned Providers
related: terminal-mode, custom-shell-tokens
title: Terminal / Shell Provider
summary: Run commands and watch their output live.
how:
  Planned: type a command and see standard output update in the result.
dev:
  Would stream process output into a custom result widget.

## share-provider
category: Planned Providers
related: clipboard-monitoring, pluggable-providers
title: Share Provider
summary: Share content to other apps, such as a messaging app.
how:
  Planned; the exact sharing targets are still being decided.
dev:
  Depends on the inter-provider payload design.

## lyrics-provider
category: Planned Providers
related: pluggable-providers, network-client
title: Lyrics Provider
summary: Show lyrics for the song that is playing.
how:
  Planned. Would show lyrics as a result.
dev:
  Would need a media-session reader and a lyrics source.



## optional-dependency-manager
category: Performance & Internals
related: offline-mode, pluggable-providers

## lower-memory-use
category: Performance & Internals
related: threaded-search, icon-caching, @known_issues
title: Lower memory use
status: in progress
summary: Reduce how much memory the app uses.
how:
  Ongoing work. Some improvements are already in place, but memory use is still being reduced.
dev:
  Goals include caching and reusing `QImage`/`QPixmap`, loading constants only when needed, and tracking and freeing Qt objects as soon as they are unused.


## vim-mode
category: Performance & Internals
related: result-navigation, running-a-result
title: VIM mode
summary: Edit the query and select results with VIM-style keys.
how:
  Planned. Default mode would be Insert, with a Normal mode using `h`/`l`, `j`/`k`, `w`/`b`/`$`, `a`/`i`, `dd`, and more.
dev:
  Would add a key-handling mode layer to the query box and results list.

## multi-command
category: Performance & Internals
related: custom-commands, terminal-mode

## @known_issues
category: Known Issues
related: @future_ideas, lower-memory-use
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
related: @known_issues, settings-window
title: Future Ideas
summary: Ideas that are interesting but not planned yet.
label: Open ideas
how:
  - 3D graphs in the calculator (overkill, but fun).
  - A small chart for `min` and `max` results.
  - A share target picker.
  - Color picker for Color-Provider
