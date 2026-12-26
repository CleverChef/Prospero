# Prospero — Feature Reference

> Generated file. Edit `docs/ROADMAP.md` and the docstrings next to the source code instead.

This is the full list of everything Prospero does, everything it is working on, and everything that is planned.

Every feature is a collapsible entry:

1. The collapsed line shows the status emoji, title, and a one-line summary.
2. Open it for **Details** (what it does / how to use it).
3. **Developer notes** are nested inside when there are implementation details.

**Status legend**

| Status         | Meaning                                                          |
| -------------- | ---------------------------------------------------------------- |
| ✅ Implemented | Works today and is part of the main branch.                      |
| 🚧 In progress | Partly built, or built only on a development branch.             |
| 👀 In review   | Built and being tested or polished before it is considered done. |
| 📝 Planned     | Designed or wanted, but not built yet.                           |
| ❌ Canceled    | Thought about, then decided against.                             |

**Jump to a category**

- [Using Prospero](#using-prospero)
- [Providers](#providers)
- [Calculator](#calculator)
- [Applications](#applications)
- [Commands & Power](#commands--power)
- [Appearance & Themes](#appearance--themes)
- [Configuration & Settings](#configuration--settings)
- [Window & UI](#window--ui)
- [Query Box](#query-box)
- [Icons](#icons)
- [Online, Updates & Offline](#online-updates--offline)
- [Command Line](#command-line)
- [Integrations](#integrations)
- [Planned Providers](#planned-providers)
- [Performance & Internals](#performance--internals)
- [Known Issues](#known-issues)
- [Future Ideas](#future-ideas)

<p align="center">▰▰▰▰▰▰▰▰▰▰▰▰▱▱▱▱▱▱▱▱</p>
<p align="center">57/97 done · 3 in progress · 37 planned</p>

---

## Using Prospero
<p align="center">▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▱▱</p>
<p align="center">8/9 done · 0 in progress · 1 planned</p>

<a id="global-hotkey"></a>
<details>
<summary>✅ <b>Global hotkey</b>: Press `Alt + Space` from anywhere to open Prospero or select all query.</summary>

With Prospero running in the background, press `Alt + Space`. The window appears in front of whatever you are doing and the query box is focused, so you can start typing right away. Pressing `Esc` hides it.

On Linux the hotkey works on X11 out of the box. On Wayland, whether a global shortcut can be captured (and whether the key can be swallowed) depends on the compositor; if it does not work, bind a compositor shortcut that runs `prospero`.

**Related:** [Tray icon](#tray-icon), [The main window](#the-main-window)

<details>
<summary><b>Developer notes</b></summary>

The hotkey is handled by `src/hotkey_listener.py` using `pynput`. On Windows it installs a low-level event filter that watches for the left Alt key held while Space is pressed, emits a Qt signal, and suppresses the key so Windows does not also act on it. On other platforms pynput does not support suppressing events (on X11) so the plain listener is used and the key also reaches the focused window. `src/main.py` connects that signal to show or hide the main window.
</details>

<details>
<summary>Sources: <i>global-hotkey</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#global-hotkey`
- `dev` ← `src/platform_specific/hotkeys.py:3`
- `how` ← `src/platform_specific/hotkeys.py:3`
- `related` ← `roadmap:docs/ROADMAP.md#global-hotkey`
- `status` ← `src/platform_specific/hotkeys.py:3`
- `summary` ← `src/platform_specific/hotkeys.py:3`
- `title` ← `src/platform_specific/hotkeys.py:3`
</details>

---
</details>

<a id="the-main-window"></a>
<details>
<summary>✅ <b>The main window</b>: A frameless, always-on-top window with rounded corners that fades and slides in when opened.</summary>

The window holds the query box at the top and the list of results below it. It always stays above other windows so it never gets buried. Drag it by the background to move it, and if "remember position" is on, it reopens where you left it.

**Related:** [Global hotkey](#global-hotkey), [Open and close animation](#open-and-close-animation), [Window position and size](#window-position-and-size), [Window commands](#window-commands), [Font customization](#font-customization), [Window shadow](#window-shadow), [Remember window position](#remember-window-position), [Result count token](#result-count-token)

<details>
<summary><b>Developer notes</b></summary>

Implemented in `src/ui/main_window.py`. Uses `FramelessWindowHint`, `WindowStaysOnTopHint`, and a translucent background, plus a corner mask overlay (`src/ui/_corner_mas_overlay.py`) for the rounded shape. Size and position are driven by `src/configs/categories/window_geometry_category.py`. Scrolling long names/descriptions (a `ScrollingLabel` widget on a development branch) is a possible future polish.
</details>

<details>
<summary>Sources: <i>the-main-window</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#the-main-window`
- `dev` ← `src/ui/main_window.py:1`
- `how` ← `src/ui/main_window.py:1`
- `related` ← `roadmap:docs/ROADMAP.md#the-main-window`
- `status` ← `src/ui/main_window.py:1`
- `summary` ← `src/ui/main_window.py:1`
- `title` ← `src/ui/main_window.py:1`
</details>

---
</details>

<a id="fuzzy-search"></a>
<details>
<summary>✅ <b>Fuzzy search</b>: Typing part of a name finds it, even if the letters are not next to each other.</summary>

You do not need to type things exactly. Typing `vsc` can find "Visual Studio Code". The best match is selected automatically, and matched letters are highlighted in each result.

**Related:** [Pluggable providers](#pluggable-providers), [Result navigation](#result-navigation), [Everything search](#everything-search)

<details>
<summary><b>Developer notes</b></summary>

`src/fuzzy_finder.py` implements a subsequence matcher with scoring bonuses for word boundaries, camelCase, and consecutive matches, similar to the fuzzy scoring in `fzf` and VS Code. `IncrementalMatcher` keeps a shrinking candidate list, so typing one more letter only re-checks the previous survivors instead of everything.
</details>

<details>
<summary>Sources: <i>fuzzy-search</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#fuzzy-search`
- `dev` ← `src/fuzzy_finder.py:32`
- `how` ← `src/fuzzy_finder.py:32`
- `related` ← `roadmap:docs/ROADMAP.md#fuzzy-search`
- `status` ← `src/fuzzy_finder.py:32`
- `summary` ← `src/fuzzy_finder.py:32`
- `title` ← `src/fuzzy_finder.py:32`
</details>

---
</details>

<a id="result-navigation"></a>
<details>
<summary>✅ <b>Result navigation</b>: Move through results with the keyboard and run the one you want.</summary>

- `Tab` or `Down` — next result
- `Shift + Tab` or `Up` — previous result
- `Enter` — run the selected result
- `Esc` — close the window

**Related:** [Fuzzy search](#fuzzy-search), [Running a result](#running-a-result), [Scroll to the focused result](#scroll-to-the-focused-result), [Focused-result bar](#focused-result-bar), [Suggestions and autofill](#suggestions-and-autofill), [VIM mode](#vim-mode)

<details>
<summary><b>Developer notes</b></summary>

Focus is tracked in `MainWindow` (`_shadow_focused_idx`) and drawn by `src/ui/_focused_result_bar.py`. The results scroll area auto-scrolls to keep the focused item visible.
</details>

<details>
<summary>Sources: <i>result-navigation</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#result-navigation`
- `dev` ← `src/ui/main_window.py:14`
- `how` ← `src/ui/main_window.py:14`
- `related` ← `roadmap:docs/ROADMAP.md#result-navigation`
- `status` ← `src/ui/main_window.py:14`
- `summary` ← `src/ui/main_window.py:14`
- `title` ← `src/ui/main_window.py:14`
</details>

---
</details>

<a id="running-a-result"></a>
<details>
<summary>✅ <b>Running a result</b>: Each result knows what to do when it is chosen, and can offer more than one action.</summary>

Press `Enter` on a result to run its main action. For example, a calculator result copies the answer, and an application result launches the app. Some results also support an "expand" action for seeing more options in the future.

**Related:** [Result navigation](#result-navigation), [Pluggable providers](#pluggable-providers), [Terminal mode](#terminal-mode), [VIM mode](#vim-mode)

<details>
<summary><b>Developer notes</b></summary>

Results extend `BaseResult` in `src/providers/base_result.py`. The actions are `ExecutionAction.Trigger` (the main action) and `ExecutionAction.Expand` (extra options). A result can also ask the window to close after it runs, or show a suggestion in the query box.
</details>

<details>
<summary>Sources: <i>running-a-result</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#running-a-result`
- `dev` ← `src/providers/base_result.py:1`
- `how` ← `src/providers/base_result.py:1`
- `related` ← `roadmap:docs/ROADMAP.md#running-a-result`
- `status` ← `src/providers/base_result.py:1`
- `summary` ← `src/providers/base_result.py:1`
- `title` ← `src/providers/base_result.py:1`
</details>

---
</details>

<a id="terminal-mode"></a>
<details>
<summary>✅ <b>Terminal mode</b>: Run Prospero inside a terminal instead of as a window.</summary>

_This was implemented for debug and kept it for anyone needs it for some reason._

```sh
prospero --cli
```

Type a query, press Enter to run the first result, and press `Ctrl + C` to quit. Matched text is shown in green.

**Related:** [Running a result](#running-a-result), [Custom shell tokens](#custom-shell-tokens), [Terminal / Shell Provider](#terminal-shell-provider), [Multi-command](#multi-command)

<details>
<summary><b>Developer notes</b></summary>

`main.cli()` in `src/main.py` renders results to stdout using ANSI codes and reads input with `msvcrt` on Windows and `termios`/`tty` elsewhere. It reuses the same providers as the window, so both modes stay in sync.
</details>

<details>
<summary>Sources: <i>terminal-mode</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#terminal-mode`
- `dev` ← `src/main.py:1`
- `how` ← `src/main.py:1`
- `related` ← `roadmap:docs/ROADMAP.md#terminal-mode`
- `status` ← `src/main.py:1`
- `summary` ← `src/main.py:1`
- `title` ← `src/main.py:1`
</details>

---
</details>

<a id="tray-icon"></a>
<details>
<summary>✅ <b>Tray icon</b>: Prospero lives in the system tray while it is running.</summary>

Look for the Prospero icon in the notification area (Windows) or the status area (Linux). It keeps the app in the background and gives a place to interact with it without the main window being open.

**Related:** [Global hotkey](#global-hotkey), [Auto start on login](#auto-start-on-login)

<details>
<summary><b>Developer notes</b></summary>

Created in `src/main.py` alongside the `QApplication`, using the icon files in `assets/icon/`. On Linux this needs a desktop with a status-notifier host; on GNOME you may need the AppIndicator extension.
</details>

<details>
<summary>Sources: <i>tray-icon</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#tray-icon`
- `dev` ← `src/main.py:20`
- `how` ← `src/main.py:20`
- `related` ← `roadmap:docs/ROADMAP.md#tray-icon`
- `status` ← `src/main.py:20`
- `summary` ← `src/main.py:20`
- `title` ← `src/main.py:20`
</details>

---
</details>

<a id="auto-start-on-login"></a>
<details>
<summary>✅ <b>Auto start on login</b>: Ask the desktop to launch Prospero when you sign in.</summary>

Type `Add Prospero to Scheduled Tasks` and press Enter. To undo it, use `Remove Prospero from Scheduled Tasks`.
On Windows this is handled by registering a logon task.
On Linux it is handled by writing an XDG autostart entry to `~/.config/autostart/Prospero.desktop`.

**Related:** [Tray icon](#tray-icon), [Scheduled startup tasks](#scheduled-startup-tasks)

<details>
<summary><b>Developer notes</b></summary>

On Windows this is handled by `src/platform_specific/windows/startup.py`, which registers a logon task. On Linux it is handled by `src/platform_specific/linux/startup.py`, which writes an XDG autostart entry to `~/.config/autostart/Prospero.desktop`. `src/platform_specific/startup.py` picks the right module for the platform, and the commands live in the command provider. Both startup entries pass `--hidden`, so Prospero starts in the tray and shows its window only when the hotkey or tray icon is used.
</details>

<details>
<summary>Sources: <i>auto-start-on-login</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#auto-start-on-login`
- `dev` ← `src/platform_specific/startup.py:3`
- `how` ← `src/platform_specific/startup.py:3`
- `related` ← `roadmap:docs/ROADMAP.md#auto-start-on-login`
- `status` ← `src/platform_specific/startup.py:3`
- `summary` ← `src/platform_specific/startup.py:3`
- `title` ← `src/platform_specific/startup.py:3`
</details>

---
</details>

<a id="timed-commands"></a>
<details>
<summary>📝 <b>Timed commands</b>: Trigger any result after a delay.</summary>

Planned. For example, schedule a selected result to run after 5 minutes.

**Related:** [Scheduled startup tasks](#scheduled-startup-tasks), [Custom commands](#custom-commands)

<details>
<summary><b>Developer notes</b></summary>

Global feature idea (not command-provider specific): would need delay parsing/scheduling and a way to run a chosen result later.
</details>

<details>
<summary>Sources: <i>timed-commands</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#timed-commands`
- `dev` ← `roadmap:docs/ROADMAP.md#timed-commands`
- `how` ← `roadmap:docs/ROADMAP.md#timed-commands`
- `related` ← `roadmap:docs/ROADMAP.md#timed-commands`
- `summary` ← `roadmap:docs/ROADMAP.md#timed-commands`
- `title` ← `roadmap:docs/ROADMAP.md#timed-commands`
</details>

---
</details>

---

## Providers
<p align="center">▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▱▱▱</p>
<p align="center">5/6 done · 0 in progress · 1 planned</p>

Providers are the pieces that answer your query. Each one looks for a different kind of result, and they all search at the same time.

<a id="pluggable-providers"></a>
<details>
<summary>✅ <b>Pluggable providers</b>: The launcher does not hard-code what it can find. Each feature is a provider that plugs into the same system.</summary>

This is automatic. When you type, every enabled provider is asked, and all of their results are merged and sorted by score.

**Related:** [Threaded search](#threaded-search), [Custom result widgets](#custom-result-widgets), [Enable or disable a provider](#enable-or-disable-a-provider), [Fuzzy search](#fuzzy-search), [Running a result](#running-a-result), [One dataclass for results and choices](#one-dataclass-for-results-and-choices), [Passing data between providers](#passing-data-between-providers), [Maximum results](#maximum-results), [Volume Provider](#volume-provider), [Color Provider](#color-provider), [Share Provider](#share-provider), [Lyrics Provider](#lyrics-provider), [Optional dependency manager](#optional-dependency-manager)

<details>
<summary><b>Developer notes</b></summary>

`src/providers/_base_provider.py` defines `BaseProvider` with a `search()` method. The registry in `src/providers/__init__.py` keeps a list of provider classes and live instances. See `FEATURES.md` sections below for the built-in providers.
</details>

<details>
<summary>Sources: <i>pluggable-providers</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#pluggable-providers`
- `dev` ← `src/providers/__init__.py:9`
- `how` ← `src/providers/__init__.py:9`
- `related` ← `roadmap:docs/ROADMAP.md#pluggable-providers`
- `status` ← `src/providers/__init__.py:9`
- `summary` ← `src/providers/__init__.py:9`
- `title` ← `src/providers/__init__.py:9`
</details>

---
</details>

<a id="enable-or-disable-a-provider"></a>
<details>
<summary>✅ <b>Enable or disable a provider</b>: Provider enable/disable is implemented in the backend, but there is no normal settings UI for it yet.</summary>

In normal use there is no frontend control for this yet. When Prospero is started with `--debug`, the debug provider exposes `Enable Provider:` and `Disable Provider:` commands so you can toggle providers from the results list.

**Related:** [Pluggable providers](#pluggable-providers), [Settings window](#settings-window)

<details>
<summary><b>Developer notes</b></summary>

The backend lives in `src/providers/__init__.py`: `enable_provider()` and `disable_provider()` move provider classes between `PROVIDERS_I` and `DISABLED_PROVIDERS` and call `enable_hook()` / `disable_hook()`. The user-facing commands are currently registered by the debug provider (`src/providers/debug_provider.py`), so they are only available in `--debug` mode.
</details>

<details>
<summary>Sources: <i>enable-or-disable-a-provider</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#enable-or-disable-a-provider`
- `dev` ← `src/providers/__init__.py:22`
- `how` ← `src/providers/__init__.py:22`
- `related` ← `roadmap:docs/ROADMAP.md#enable-or-disable-a-provider`
- `status` ← `src/providers/__init__.py:22`
- `summary` ← `src/providers/__init__.py:22`
- `title` ← `src/providers/__init__.py:22`
</details>

---
</details>

<a id="one-dataclass-for-results-and-choices"></a>
<details>
<summary>✅ <b>One dataclass for results and choices</b>: Search results and fuzzy-matching choices are the same object, so there is less duplication.</summary>

No user-facing action; it is an internal cleanup that makes results and matching behave consistently.

**Related:** [Pluggable providers](#pluggable-providers), [Custom result widgets](#custom-result-widgets)

<details>
<summary><b>Developer notes</b></summary>

`BaseResult` doubles as a fuzzy choice: providers fill `search_targets` with every string worth searching (name, description, path), and the matcher writes `score` plus `matched` — one `(target_index, score, positions)` entry per successful target, best first. `text` remains the displayed label.
</details>

<details>
<summary>Sources: <i>one-dataclass-for-results-and-choices</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#one-dataclass-for-results-and-choices`
- `dev` ← `src/providers/base_result.py:14`
- `how` ← `src/providers/base_result.py:14`
- `related` ← `roadmap:docs/ROADMAP.md#one-dataclass-for-results-and-choices`
- `status` ← `src/providers/base_result.py:14`
- `summary` ← `src/providers/base_result.py:14`
- `title` ← `src/providers/base_result.py:14`
</details>

---
</details>

<a id="threaded-search"></a>
<details>
<summary>✅ <b>Threaded search</b>: Every provider searches on its own background thread, so a slow provider never freezes the window.</summary>

Just type. Slow providers (like loading the app list) show a loading indicator while they work, and the window stays responsive.

**Related:** [Pluggable providers](#pluggable-providers), [Loading animation](#loading-animation), [Maximum results](#maximum-results), [Lower memory use](#lower-memory-use)

<details>
<summary><b>Developer notes</b></summary>

A shared `THREAD_POOL` in `src/global_threading.py` runs the work. `BaseProvider.search_async()` submits `search()` to the pool and reports back through a callback.
</details>

<details>
<summary>Sources: <i>threaded-search</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#threaded-search`
- `dev` ← `src/providers/_base_provider.py:1`
- `how` ← `src/providers/_base_provider.py:1`
- `related` ← `roadmap:docs/ROADMAP.md#threaded-search`
- `status` ← `src/providers/_base_provider.py:1`
- `summary` ← `src/providers/_base_provider.py:1`
- `title` ← `src/providers/_base_provider.py:1`
</details>

---
</details>

<a id="custom-result-widgets"></a>
<details>
<summary>✅ <b>Custom result widgets</b>: A provider can show its results with its own widget instead of the default row.</summary>

This is automatic per provider. For example, the updater shows a custom widget with a progress display.

**Related:** [Pluggable providers](#pluggable-providers), [One dataclass for results and choices](#one-dataclass-for-results-and-choices)

<details>
<summary><b>Developer notes</b></summary>

`BaseResult` has a `result_widget_factory`. When present, the window builds that widget instead of the default `ResultBox`. Widgets should be updatable so the same one can be reused when results change.
</details>

<details>
<summary>Sources: <i>custom-result-widgets</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#custom-result-widgets`
- `dev` ← `src/ui/_results_box.py:1`
- `how` ← `src/ui/_results_box.py:1`
- `related` ← `roadmap:docs/ROADMAP.md#custom-result-widgets`
- `status` ← `src/ui/_results_box.py:1`
- `summary` ← `src/ui/_results_box.py:1`
- `title` ← `src/ui/_results_box.py:1`
</details>

---
</details>

<a id="passing-data-between-providers"></a>
<details>
<summary>📝 <b>Passing data between providers</b>: A shared "payload" so one provider can hand a value to another.</summary>

Planned. The idea is to type one query, then use a result from one provider as the input for another (for example, calculate with a file's details).

**Related:** [Pluggable providers](#pluggable-providers), [Query presets](#query-presets)

<details>
<summary><b>Developer notes</b></summary>

Designed in the project notes as a `Payload` type holding a file path, text, number with unit, color, app reference, window handle, process, URI, or a list of these. No implementation exists yet.
</details>

<details>
<summary>Sources: <i>passing-data-between-providers</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#passing-data-between-providers`
- `dev` ← `roadmap:docs/ROADMAP.md#passing-data-between-providers`
- `how` ← `roadmap:docs/ROADMAP.md#passing-data-between-providers`
- `related` ← `roadmap:docs/ROADMAP.md#passing-data-between-providers`
- `summary` ← `roadmap:docs/ROADMAP.md#passing-data-between-providers`
- `title` ← `roadmap:docs/ROADMAP.md#passing-data-between-providers`
</details>

---
</details>

---

## Calculator
<p align="center">▰▰▰▰▰▰▰▰▰▰▰▱▱▱▱▱▱▱▱▱</p>
<p align="center">8/15 done · 0 in progress · 7 planned</p>

The calculator provider evaluates math, including units, and returns an answer you can copy.

<a id="basic-arithmetic"></a>
<details>
<summary>✅ <b>Basic arithmetic</b>: Add, subtract, multiply, divide, and use parentheses.</summary>

```
2 + 2
10 * 5
(3 + 4) * 2
2 ** 10        (or 2 ^ 10)
17 % 5
12 / 4
12 x 4         (x also means multiply)
```

Supported operators: `+`, `-`, `*` or `x` (multiply), `/`, `**` or `^` (power), `%` (modulo).

**Related:** [Readable numbers](#readable-numbers), [Multiple calculations](#multiple-calculations), [Unit conversion](#unit-conversion), [Graph calculator](#graph-calculator), [Comparing values](#comparing-values), [Roman numerals](#roman-numerals)

<details>
<summary><b>Developer notes</b></summary>

Evaluation lives under `src/providers/calculator_provider/`. Numbers are represented by a `Value` object that carries a unit and supports arithmetic with other values and plain numbers.
</details>

<details>
<summary>Sources: <i>basic-arithmetic</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#basic-arithmetic`
- `dev` ← `src/providers/calculator_provider/calculator_provider.py:1`
- `how` ← `src/providers/calculator_provider/calculator_provider.py:1`
- `related` ← `roadmap:docs/ROADMAP.md#basic-arithmetic`
- `status` ← `src/providers/calculator_provider/calculator_provider.py:1`
- `summary` ← `src/providers/calculator_provider/calculator_provider.py:1`
- `title` ← `src/providers/calculator_provider/calculator_provider.py:1`
</details>

---
</details>

<a id="readable-numbers"></a>
<details>
<summary>✅ <b>Readable numbers</b>: Underscores inside numbers are ignored, so you can group digits.</summary>

```
1_000_000 + 5
```

The result is the same as typing `1000000 + 5`.

**Related:** [Basic arithmetic](#basic-arithmetic), [Scientific notation](#scientific-notation), [Friendlier output](#friendlier-output)

<details>
<summary><b>Developer notes</b></summary>

The number patterns in the calculator strip `_` characters before evaluation.
</details>

<details>
<summary>Sources: <i>readable-numbers</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#readable-numbers`
- `dev` ← `src/providers/calculator_provider/calculator_provider.py:24`
- `how` ← `src/providers/calculator_provider/calculator_provider.py:24`
- `related` ← `roadmap:docs/ROADMAP.md#readable-numbers`
- `status` ← `src/providers/calculator_provider/calculator_provider.py:24`
- `summary` ← `src/providers/calculator_provider/calculator_provider.py:24`
- `title` ← `src/providers/calculator_provider/calculator_provider.py:24`
</details>

---
</details>

<a id="scientific-notation"></a>
<details>
<summary>✅ <b>Scientific notation</b>: Numbers with exponents are understood.</summary>

```
1e3 + 2e2
```

**Related:** [Readable numbers](#readable-numbers), [Different number bases](#different-number-bases)

<details>
<summary><b>Developer notes</b></summary>

Handled by the calculator's number patterns. A known gap is that a unit cannot yet be attached to a scientific number — see [Known Issues](#known-issues).
</details>

<details>
<summary>Sources: <i>scientific-notation</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#scientific-notation`
- `dev` ← `src/providers/calculator_provider/calculator_provider.py:41`
- `how` ← `src/providers/calculator_provider/calculator_provider.py:41`
- `related` ← `roadmap:docs/ROADMAP.md#scientific-notation`
- `status` ← `src/providers/calculator_provider/calculator_provider.py:41`
- `summary` ← `src/providers/calculator_provider/calculator_provider.py:41`
- `title` ← `src/providers/calculator_provider/calculator_provider.py:41`
</details>

---
</details>

<a id="different-number-bases"></a>
<details>
<summary>✅ <b>Different number bases</b>: Binary, octal, and hexadecimal numbers are accepted, including with decimal points.</summary>

```
0b1010    (binary)
0o17      (octal)
0x1f      (hex)
```
The `0` prefix is optional.

**Related:** [Scientific notation](#scientific-notation), [Custom number bases](#custom-number-bases), [Roman numerals](#roman-numerals)

<details>
<summary><b>Developer notes</b></summary>

Base prefixes are parsed by the calculator. Custom bases beyond these three are still planned.
</details>

<details>
<summary>Sources: <i>different-number-bases</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#different-number-bases`
- `dev` ← `src/providers/calculator_provider/calculator_provider.py:56`
- `how` ← `src/providers/calculator_provider/calculator_provider.py:56`
- `related` ← `roadmap:docs/ROADMAP.md#different-number-bases`
- `status` ← `src/providers/calculator_provider/calculator_provider.py:56`
- `summary` ← `src/providers/calculator_provider/calculator_provider.py:56`
- `title` ← `src/providers/calculator_provider/calculator_provider.py:56`
</details>

---
</details>

<a id="multiple-calculations"></a>
<details>
<summary>✅ <b>Multiple calculations</b>: Run several expressions at once by separating them with a semicolon.</summary>

```
2 + 2 ; 3 * 3 ; 10 / 2
```

Each expression is evaluated, and you get all of the answers.

**Related:** [Basic arithmetic](#basic-arithmetic), [Copy the answer](#copy-the-answer)

<details>
<summary><b>Developer notes</b></summary>

The `;` split and per-part evaluation are handled in `src/providers/calculator_provider/`. This also understands simple variable assignment.
</details>

<details>
<summary>Sources: <i>multiple-calculations</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#multiple-calculations`
- `dev` ← `src/providers/calculator_provider/calculator_provider.py:74`
- `how` ← `src/providers/calculator_provider/calculator_provider.py:74`
- `related` ← `roadmap:docs/ROADMAP.md#multiple-calculations`
- `status` ← `src/providers/calculator_provider/calculator_provider.py:74`
- `summary` ← `src/providers/calculator_provider/calculator_provider.py:74`
- `title` ← `src/providers/calculator_provider/calculator_provider.py:74`
</details>

---
</details>

<a id="unit-conversion"></a>
<details>
<summary>✅ <b>Unit conversion</b>: Convert between units of the same kind.</summary>

```
10 km to miles
24 hours to days
5 kg in lb
```

Supported kinds include length, mass, volume, data, and time. Temperature units are recognized as well.

**Related:** [Basic arithmetic](#basic-arithmetic), [Custom functions, constants, and units](#custom-functions-constants-and-units)

<details>
<summary><b>Developer notes</b></summary>

Unit definitions and factors live in `src/providers/calculator_provider/nl_calc/unit_relations.py`. Conversion checks that the two units share a dimension before converting.
</details>

<details>
<summary>Sources: <i>unit-conversion</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#unit-conversion`
- `dev` ← `src/providers/calculator_provider/calculator_provider.py:91`
- `how` ← `src/providers/calculator_provider/calculator_provider.py:91`
- `related` ← `roadmap:docs/ROADMAP.md#unit-conversion`
- `status` ← `src/providers/calculator_provider/calculator_provider.py:91`
- `summary` ← `src/providers/calculator_provider/calculator_provider.py:91`
- `title` ← `src/providers/calculator_provider/calculator_provider.py:91`
</details>

---
</details>

<a id="copy-the-answer"></a>
<details>
<summary>✅ <b>Copy the answer</b>: Running a calculator result copies it to the clipboard.</summary>

Type an expression and press `Enter`. The answer is copied and can be pasted anywhere with `Ctrl + V`.

**Related:** [Multiple calculations](#multiple-calculations), [Last-answer token](#last-answer-token)

<details>
<summary><b>Developer notes</b></summary>

`CalcResult.execute()` copies its text. It uses `pyperclip` if available and falls back to the Qt clipboard.
</details>

<details>
<summary>Sources: <i>copy-the-answer</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#copy-the-answer`
- `dev` ← `src/providers/calculator_provider/calculator_provider.py:110`
- `how` ← `src/providers/calculator_provider/calculator_provider.py:110`
- `related` ← `roadmap:docs/ROADMAP.md#copy-the-answer`
- `status` ← `src/providers/calculator_provider/calculator_provider.py:110`
- `summary` ← `src/providers/calculator_provider/calculator_provider.py:110`
- `title` ← `src/providers/calculator_provider/calculator_provider.py:110`
</details>

---
</details>

<a id="custom-number-bases"></a>
<details>
<summary>📝 <b>Custom number bases</b>: Support bases beyond binary, octal, and hexadecimal, up to base 36 and possibly higher.</summary>

Planned syntax such as `36:[0-9a-z]`. Not available yet.

**Related:** [Different number bases](#different-number-bases), [Custom functions, constants, and units](#custom-functions-constants-and-units)

<details>
<summary><b>Developer notes</b></summary>

Would extend the base parsing in the calculator. Case sensitivity is an open question for bases above 36.
</details>

<details>
<summary>Sources: <i>custom-number-bases</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#custom-number-bases`
- `dev` ← `src/providers/calculator_provider/calculator_provider.py:123`
- `how` ← `src/providers/calculator_provider/calculator_provider.py:123`
- `related` ← `roadmap:docs/ROADMAP.md#custom-number-bases`
- `status` ← `src/providers/calculator_provider/calculator_provider.py:123`
- `summary` ← `src/providers/calculator_provider/calculator_provider.py:123`
- `title` ← `src/providers/calculator_provider/calculator_provider.py:123`
</details>

---
</details>

<a id="graph-calculator"></a>
<details>
<summary>📝 <b>Graph calculator</b>: Draw functions as graphs.</summary>

Not ready for everyday use yet. The plan is to show one or more graphs in a pane. The current approach using `pyqtgraph` is being evaluated because it is not yet fast and intuitive.

**Related:** [Basic arithmetic](#basic-arithmetic), [Value charts](#value-charts)

<details>
<summary><b>Developer notes</b></summary>

`pyqtgraph` is already a dependency. The graphing widget is an experiment on a development branch; the project notes include a PyQtGraph setup reference.
</details>

<details>
<summary>Sources: <i>graph-calculator</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#graph-calculator`
- `dev` ← `roadmap:docs/ROADMAP.md#graph-calculator`
- `how` ← `roadmap:docs/ROADMAP.md#graph-calculator`
- `related` ← `roadmap:docs/ROADMAP.md#graph-calculator`
- `summary` ← `roadmap:docs/ROADMAP.md#graph-calculator`
- `title` ← `roadmap:docs/ROADMAP.md#graph-calculator`
</details>

---
</details>

<a id="comparing-values"></a>
<details>
<summary>📝 <b>Comparing values</b>: Ask whether one value is bigger than another and get an explanation.</summary>

Planned. For example, `1 km > 1 cm` would answer "Yes" and explain the difference.

**Related:** [Basic arithmetic](#basic-arithmetic), [Friendlier output](#friendlier-output), [Value charts](#value-charts)

<details>
<summary><b>Developer notes</b></summary>

Would extend the operator handling in the calculator's value system.
</details>

<details>
<summary>Sources: <i>comparing-values</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#comparing-values`
- `dev` ← `src/providers/calculator_provider/calculator_provider.py:136`
- `how` ← `src/providers/calculator_provider/calculator_provider.py:136`
- `related` ← `roadmap:docs/ROADMAP.md#comparing-values`
- `status` ← `src/providers/calculator_provider/calculator_provider.py:136`
- `summary` ← `src/providers/calculator_provider/calculator_provider.py:136`
- `title` ← `src/providers/calculator_provider/calculator_provider.py:136`
</details>

---
</details>

<a id="friendlier-output"></a>
<details>
<summary>📝 <b>Friendlier output</b>: Make answers read more like everyday language.</summary>

Planned. For example, `24 + 3 hours to days` could show `1 day 3 hours` instead of a single decimal number.

**Related:** [Comparing values](#comparing-values), [Readable numbers](#readable-numbers)

<details>
<summary><b>Developer notes</b></summary>

Depends on the richer `Value` design that keeps calculation details, so the output formatter knows what units are involved.
</details>

<details>
<summary>Sources: <i>friendlier-output</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#friendlier-output`
- `dev` ← `src/providers/calculator_provider/calculator_provider.py:149`
- `how` ← `src/providers/calculator_provider/calculator_provider.py:149`
- `related` ← `roadmap:docs/ROADMAP.md#friendlier-output`
- `status` ← `src/providers/calculator_provider/calculator_provider.py:149`
- `summary` ← `src/providers/calculator_provider/calculator_provider.py:149`
- `title` ← `src/providers/calculator_provider/calculator_provider.py:149`
</details>

---
</details>

<a id="custom-functions-constants-and-units"></a>
<details>
<summary>📝 <b>Custom functions, constants, and units</b>: Add your own functions, constants, and units.</summary>

Planned. One idea is a custom function that runs a Python snippet in a subprocess.

**Related:** [Unit conversion](#unit-conversion), [Custom number bases](#custom-number-bases)

<details>
<summary><b>Developer notes</b></summary>

Needs a definition format and a loader. Related to the configurable-token work.
</details>

<details>
<summary>Sources: <i>custom-functions-constants-and-units</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#custom-functions-constants-and-units`
- `dev` ← `roadmap:docs/ROADMAP.md#custom-functions-constants-and-units`
- `how` ← `roadmap:docs/ROADMAP.md#custom-functions-constants-and-units`
- `related` ← `roadmap:docs/ROADMAP.md#custom-functions-constants-and-units`
- `summary` ← `roadmap:docs/ROADMAP.md#custom-functions-constants-and-units`
- `title` ← `roadmap:docs/ROADMAP.md#custom-functions-constants-and-units`
</details>

---
</details>

<a id="last-answer-token"></a>
<details>
<summary>✅ <b>Last-answer token</b>: Calculator placeholder tokens expose the current and previous calculation results.</summary>

Use `{provider.calc.result}` for the current calculation result and `{provider.calc.last_result}` for the previous one in the query-box placeholder. When there is no current calculation, the current-result token is empty.

**Related:** [Copy the answer](#copy-the-answer), [Provider-defined placeholder tokens](#provider-defined-placeholder-tokens)

<details>
<summary><b>Developer notes</b></summary>

`CalcProvider` registers both tokens via `register_query_placeholder_token()` in `src/providers/calculator_provider/calculator_provider.py` and updates them during `search()`. Tokens are unregistered in `disable_hook()`.
</details>

<details>
<summary>Sources: <i>last-answer-token</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#last-answer-token`
- `dev` ← `src/providers/calculator_provider/calculator_provider.py:162`
- `how` ← `src/providers/calculator_provider/calculator_provider.py:162`
- `related` ← `roadmap:docs/ROADMAP.md#last-answer-token`
- `status` ← `src/providers/calculator_provider/calculator_provider.py:162`
- `summary` ← `src/providers/calculator_provider/calculator_provider.py:162`
- `title` ← `src/providers/calculator_provider/calculator_provider.py:162`
</details>

---
</details>

<a id="roman-numerals"></a>
<details>
<summary>📝 <b>Roman numerals</b>: Support Roman numeral input and output.</summary>

Planned, not available yet.

**Related:** [Different number bases](#different-number-bases), [Basic arithmetic](#basic-arithmetic)

<details>
<summary><b>Developer notes</b></summary>

Would be added as a number annotation in the calculator.
</details>

<details>
<summary>Sources: <i>roman-numerals</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#roman-numerals`
- `dev` ← `src/providers/calculator_provider/calculator_provider.py:188`
- `how` ← `src/providers/calculator_provider/calculator_provider.py:188`
- `related` ← `roadmap:docs/ROADMAP.md#roman-numerals`
- `status` ← `src/providers/calculator_provider/calculator_provider.py:188`
- `summary` ← `src/providers/calculator_provider/calculator_provider.py:188`
- `title` ← `src/providers/calculator_provider/calculator_provider.py:188`
</details>

---
</details>

<a id="value-charts"></a>
<details>
<summary>📝 <b>Value charts</b>: Draw a small chart for functions like `min` and `max` to show the values visually.</summary>

Planned. Would only appear when the expression evaluates to those functions.

**Related:** [Graph calculator](#graph-calculator), [Comparing values](#comparing-values)

<details>
<summary><b>Developer notes</b></summary>

Depends on the graphing work and the richer value output.
</details>

<details>
<summary>Sources: <i>value-charts</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#value-charts`
- `dev` ← `roadmap:docs/ROADMAP.md#value-charts`
- `how` ← `roadmap:docs/ROADMAP.md#value-charts`
- `related` ← `roadmap:docs/ROADMAP.md#value-charts`
- `summary` ← `roadmap:docs/ROADMAP.md#value-charts`
- `title` ← `roadmap:docs/ROADMAP.md#value-charts`
</details>

---
</details>

---

## Applications
<p align="center">▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▱▱▱</p>
<p align="center">5/6 done · 0 in progress · 1 planned</p>

The application provider finds and launches programs on your computer.

<a id="launch-applications"></a>
<details>
<summary>✅ <b>Launch applications</b>: Find and open applications: Start Menu shortcuts and Microsoft Store / UWP apps on Windows, and `.desktop` entries on Linux.</summary>

Start typing an app's name, pick it from the results, and press `Enter`. On Windows both classic desktop shortcuts (`.lnk` files) and packaged apps are supported. On Linux the entries are read from the XDG data directories (`~/.local/share/applications`, `/usr/share/applications`, …).

**Related:** [App icons](#app-icons), [Recent files](#recent-files), [Search shortcuts by path](#search-shortcuts-by-path), [Deduplicate apps](#deduplicate-apps), [Open a file with an app](#open-a-file-with-an-app), [Icon caching](#icon-caching), [Tags and aliases](#tags-and-aliases), [File System Provider](#file-system-provider)

<details>
<summary><b>Developer notes</b></summary>

`src/providers/application_provider/` builds a list of `AppResult`s. On Windows desktop apps are launched with `start "" "<path>"` and UWP apps with `start shell:appsFolder\<app_id>`. On Linux `_linux.py` parses `[Desktop Entry]` sections, strips the `Exec` field codes and launches the resulting argv directly with the current `AppDetail.exec_command`. `_get_app_details._build_full_app_list()` dispatches to the right implementation.
</details>

<details>
<summary>Sources: <i>launch-applications</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#launch-applications`
- `dev` ← `src/providers/application_provider/_application_provider.py:3`
- `how` ← `src/providers/application_provider/_application_provider.py:3`
- `related` ← `roadmap:docs/ROADMAP.md#launch-applications`
- `status` ← `src/providers/application_provider/_application_provider.py:3`
- `summary` ← `src/providers/application_provider/_application_provider.py:3`
- `title` ← `src/providers/application_provider/_application_provider.py:3`
</details>

---
</details>

<a id="app-icons"></a>
<details>
<summary>✅ <b>App icons</b>: Each app result shows the program's real icon.</summary>

Just look at the result. While the icon is loading, a spinner is shown, and a default icon appears if one cannot be found.

**Related:** [Launch applications](#launch-applications), [Icon loading](#icon-loading)

<details>
<summary><b>Developer notes</b></summary>

On Windows icons are extracted with the Windows shell API in `src/platform_specific/windows/icons.py`. On Linux `_linux.py` resolves the freedesktop `Icon=` name to a real file (theme directories, then `/usr/share/pixmaps`) and it is loaded by `src/platform_specific/linux/icons.py`. `src/platform_specific/icons.py` is the platform facade; both feed `src/shared_ui_elements/icon.py`.
</details>

<details>
<summary>Sources: <i>app-icons</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#app-icons`
- `dev` ← `src/providers/application_provider/_application_provider.py:16`
- `how` ← `src/providers/application_provider/_application_provider.py:16`
- `related` ← `roadmap:docs/ROADMAP.md#app-icons`
- `status` ← `src/providers/application_provider/_application_provider.py:16`
- `summary` ← `src/providers/application_provider/_application_provider.py:16`
- `title` ← `src/providers/application_provider/_application_provider.py:16`
</details>

---
</details>

<a id="recent-files"></a>
<details>
<summary>✅ <b>Recent files</b>: Show recently used files as extra results, so you can reopen them quickly.</summary>

Recent-file results come from `recent_fetch_methods.json` in Prospero's config directory (`~/.config/Prospero` on Linux, `%USERPROFILE%\.config\Prospero` on Windows). Prospero creates this file on first use with a default method pointing to the built-in platform recent-fetch script.

Config format (a JSON list of method objects):

```json
[
  {"app": null, "mode": "pyp", "command": "/path/to/recent_script.py"}
]
```

Fields:
- `app`: app id/path this method belongs to, or `null` to return recents for all apps.
- `mode`: how `command` is executed.
- `command`: shell command, inline Python expression, or Python script path (depends on `mode`).

Modes:
- `shell`: run `command` and parse stdout as JSON. A string command is run through the shell; a list is executed directly.
- `pys`: evaluate `command` as a Python expression whose value must be JSON text.
- `pyp`: execute the Python file at `command` and parse stdout as JSON. If the file is a single expression, its evaluated string value may be returned directly.

Each method must output JSON as a list of objects with these fields:

```json
[
  {"app": "firefox", "name": "notes.txt", "file": "/home/user/notes.txt", "command": "xdg-open /home/user/notes.txt"}
]
```

- `app`: which app the file belongs to (matched to known apps when possible).
- `name`: label shown in the UI.
- `file`: file path.
- `command`: command used to open the file.

Results appear as recent-file entries in app results (for example `App Name -> file`). The parsed config and per-method results are cached unless reloaded with `use_cache=False`.

Security: `shell`, `pys`, and `pyp` execute content from the config file. Only keep trusted commands/scripts in `recent_fetch_methods.json`.

**Related:** [Launch applications](#launch-applications), [Open a file with an app](#open-a-file-with-an-app)

<details>
<summary><b>Developer notes</b></summary>

`src/providers/application_provider/_recent_fetch.py` loads/validates config via Pydantic models, executes methods (`_fetch_data_from_shell`, `_evaluate_python`, `_run_python_script`), and caches per method. Default platform scripts come from `scripts/recent_fetch/<platform>.py` and are installed to the data dir. `AppProvider`/`RecentInfoFetcher` merge recent items into app results; icons are resolved from the file MIME type when possible.
</details>

<details>
<summary>Sources: <i>recent-files</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#recent-files`
- `dev` ← `src/providers/application_provider/_recent_fetch.py:3`
- `how` ← `src/providers/application_provider/_recent_fetch.py:3`
- `related` ← `roadmap:docs/ROADMAP.md#recent-files`
- `status` ← `src/providers/application_provider/_recent_fetch.py:3`
- `summary` ← `src/providers/application_provider/_recent_fetch.py:3`
- `title` ← `src/providers/application_provider/_recent_fetch.py:3`
</details>

---
</details>

<a id="search-shortcuts-by-path"></a>
<details>
<summary>✅ <b>Search shortcuts by path</b>: Also match on the shortcut's path, not just its name.</summary>

Typing part of an app's path can match it. This works automatically because app paths are included in the searchable fields.

**Related:** [Launch applications](#launch-applications), [Deduplicate apps](#deduplicate-apps)

<details>
<summary><b>Developer notes</b></summary>

`AppProvider._update_app_details()` adds the app id/path (`d.app_id` for UWP, `d.path` otherwise) to `search_targets`, so fuzzy matching considers it alongside name/description.
</details>

<details>
<summary>Sources: <i>search-shortcuts-by-path</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#search-shortcuts-by-path`
- `dev` ← `src/providers/application_provider/_application_provider.py:29`
- `how` ← `src/providers/application_provider/_application_provider.py:29`
- `related` ← `roadmap:docs/ROADMAP.md#search-shortcuts-by-path`
- `status` ← `src/providers/application_provider/_application_provider.py:29`
- `summary` ← `src/providers/application_provider/_application_provider.py:29`
- `title` ← `src/providers/application_provider/_application_provider.py:29`
</details>

---
</details>

<a id="deduplicate-apps"></a>
<details>
<summary>✅ <b>Deduplicate apps</b>: Hide duplicate entries that point to the same program.</summary>

Automatic. Duplicate application entries are filtered during app discovery.

**Related:** [Search shortcuts by path](#search-shortcuts-by-path), [Launch applications](#launch-applications)

<details>
<summary><b>Developer notes</b></summary>

On Windows, `src/providers/application_provider/windows/apps.py` parses `.lnk` files and skips entries whose dedupe key (target/arguments/start-in/description identity) was already seen. On Linux, `src/providers/application_provider/linux/apps.py` dedupes by desktop ID across XDG data dirs (user entries take precedence).
</details>

<details>
<summary>Sources: <i>deduplicate-apps</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#deduplicate-apps`
- `dev` ← `src/providers/application_provider/_application_provider.py:42`
- `how` ← `src/providers/application_provider/_application_provider.py:42`
- `related` ← `roadmap:docs/ROADMAP.md#deduplicate-apps`
- `status` ← `src/providers/application_provider/_application_provider.py:42`
- `summary` ← `src/providers/application_provider/_application_provider.py:42`
- `title` ← `src/providers/application_provider/_application_provider.py:42`
</details>

---
</details>

<a id="open-a-file-with-an-app"></a>
<details>
<summary>📝 <b>Open a file with an app</b>: A bridge between the application provider and the planned file-system provider.</summary>

Planned. The idea is to pick a file and then pick the app to open it with.

**Related:** [Recent files](#recent-files), [Launch applications](#launch-applications)

<details>
<summary><b>Developer notes</b></summary>

Depends on the inter-provider payload design and the file-system provider.
</details>

<details>
<summary>Sources: <i>open-a-file-with-an-app</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#open-a-file-with-an-app`
- `dev` ← `roadmap:docs/ROADMAP.md#open-a-file-with-an-app`
- `how` ← `roadmap:docs/ROADMAP.md#open-a-file-with-an-app`
- `related` ← `roadmap:docs/ROADMAP.md#open-a-file-with-an-app`
- `summary` ← `roadmap:docs/ROADMAP.md#open-a-file-with-an-app`
- `title` ← `roadmap:docs/ROADMAP.md#open-a-file-with-an-app`
</details>

---
</details>

---

## Commands & Power
<p align="center">▰▰▰▰▰▰▰▰▰▰▰▰▰▰▱▱▱▱▱▱</p>
<p align="center">9/13 done · 0 in progress · 4 planned</p>

The command provider runs built-in launcher and system commands. Type the command name and press Enter.

<a id="quit"></a>
<details>
<summary>✅ <b>Quit</b>: Close Prospero.</summary>

Trigger the `Quit` result (or `q`).

**Related:** [Restart](#restart), [Shut down](#shut-down)

<details>
<summary><b>Developer notes</b></summary>

Registered in `src/providers/command_provider/command_provider.py`. Calls `sys.exit()`.
</details>

<details>
<summary>Sources: <i>quit</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#quit`
- `dev` ← `src/providers/command_provider/_power.py:3`
- `how` ← `src/providers/command_provider/_power.py:3`
- `related` ← `roadmap:docs/ROADMAP.md#quit`
- `status` ← `src/providers/command_provider/_power.py:3`
- `summary` ← `src/providers/command_provider/_power.py:3`
- `title` ← `src/providers/command_provider/_power.py:3`
</details>

---
</details>

<a id="shut-down"></a>
<details>
<summary>✅ <b>Shut down</b>: Shut down the computer.</summary>

Trigger the `Power: Shutdown` result. On Windows this respects fast startup / hybrid shutdown; on Linux it uses `systemd`/`logind`.

**Related:** [Restart](#restart), [Quit](#quit), [Goodbye message on shutdown](#goodbye-message-on-shutdown), [Logout](#logout)

<details>
<summary><b>Developer notes</b></summary>

Uses `shutdown_respect_hybrid` in `src/providers/command_provider/_shutdown.py`. On Windows it reads the `HiberbootEnabled` registry value to decide between a hybrid and a full shutdown (an earlier version was slow; that was fixed by improving how the shutdown is issued). On Linux it runs `systemctl poweroff`, falling back to `loginctl poweroff`.
</details>

<details>
<summary>Sources: <i>shut-down</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#shut-down`
- `dev` ← `src/providers/command_provider/_power.py:16`
- `how` ← `src/providers/command_provider/_power.py:16`
- `related` ← `roadmap:docs/ROADMAP.md#shut-down`
- `status` ← `src/providers/command_provider/_power.py:16`
- `summary` ← `src/providers/command_provider/_power.py:16`
- `title` ← `src/providers/command_provider/_power.py:16`
</details>

---
</details>

<a id="restart"></a>
<details>
<summary>✅ <b>Restart</b>: Restart the computer.</summary>

Trigger the `Power: Restart` result.

**Related:** [Shut down](#shut-down), [Quit](#quit), [Goodbye message on shutdown](#goodbye-message-on-shutdown)

<details>
<summary><b>Developer notes</b></summary>

Runs `shutdown /r /t 0` on Windows and `systemctl reboot` (or `loginctl reboot`) on Linux, via `src/providers/command_provider/_shutdown.py`.
</details>

<details>
<summary>Sources: <i>restart</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#restart`
- `dev` ← `src/providers/command_provider/_power.py:29`
- `how` ← `src/providers/command_provider/_power.py:29`
- `related` ← `roadmap:docs/ROADMAP.md#restart`
- `status` ← `src/providers/command_provider/_power.py:29`
- `summary` ← `src/providers/command_provider/_power.py:29`
- `title` ← `src/providers/command_provider/_power.py:29`
</details>

---
</details>

<a id="hibernate"></a>
<details>
<summary>✅ <b>Hibernate</b>: Hibernate the computer.</summary>

Trigger the `Power: Hibernate` result.

**Related:** [Sleep](#sleep), [Lock](#lock)

<details>
<summary><b>Developer notes</b></summary>

Runs `shutdown /h` on Windows and `systemctl hibernate` on Linux. On Linux the machine must have a configured swap/resume device. A planned improvement is to hide this command when hibernation is disabled in Windows.
</details>

<details>
<summary>Sources: <i>hibernate</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#hibernate`
- `dev` ← `src/providers/command_provider/_power.py:42`
- `how` ← `src/providers/command_provider/_power.py:42`
- `related` ← `roadmap:docs/ROADMAP.md#hibernate`
- `status` ← `src/providers/command_provider/_power.py:42`
- `summary` ← `src/providers/command_provider/_power.py:42`
- `title` ← `src/providers/command_provider/_power.py:42`
</details>

---
</details>

<a id="sleep"></a>
<details>
<summary>✅ <b>Sleep</b>: Put the computer to sleep.</summary>

Trigger the `Power: Sleep` result.

**Related:** [Hibernate](#hibernate), [Lock](#lock)

<details>
<summary><b>Developer notes</b></summary>

Runs `rundll32 powrprof.dll,SetSuspendState` on Windows and `systemctl suspend` on Linux, via `src/providers/command_provider/_shutdown.py`.
</details>

<details>
<summary>Sources: <i>sleep</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#sleep`
- `dev` ← `src/providers/command_provider/_power.py:55`
- `how` ← `src/providers/command_provider/_power.py:55`
- `related` ← `roadmap:docs/ROADMAP.md#sleep`
- `status` ← `src/providers/command_provider/_power.py:55`
- `summary` ← `src/providers/command_provider/_power.py:55`
- `title` ← `src/providers/command_provider/_power.py:55`
</details>

---
</details>

<a id="lock"></a>
<details>
<summary>✅ <b>Lock</b>: Lock the current user session.</summary>

Trigger the `Power: Lock` result.

**Related:** [Sleep](#sleep), [Logout](#logout), [Hibernate](#hibernate)

<details>
<summary><b>Developer notes</b></summary>

Runs `rundll32 user32.dll,LockWorkStation` on Windows. On Linux it tries `loginctl lock-session`, then `xdg-screensaver lock`.
</details>

<details>
<summary>Sources: <i>lock</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#lock`
- `dev` ← `src/providers/command_provider/_power.py:68`
- `how` ← `src/providers/command_provider/_power.py:68`
- `related` ← `roadmap:docs/ROADMAP.md#lock`
- `status` ← `src/providers/command_provider/_power.py:68`
- `summary` ← `src/providers/command_provider/_power.py:68`
- `title` ← `src/providers/command_provider/_power.py:68`
</details>

---
</details>

<a id="check-for-updates"></a>
<details>
<summary>✅ <b>Check for updates</b>: Check for and install a newer version.</summary>

Type `Updater` and use the updater result to check for and download an update.

**Related:** [Auto updater](#auto-updater), [Version](#version)

<details>
<summary><b>Developer notes</b></summary>

The command uses a custom result widget. The download and install logic is in `src/updater.py`.
</details>

<details>
<summary>Sources: <i>check-for-updates</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#check-for-updates`
- `dev` ← `src/updater.py:1`
- `how` ← `src/updater.py:1`
- `related` ← `roadmap:docs/ROADMAP.md#check-for-updates`
- `status` ← `src/updater.py:1`
- `summary` ← `src/updater.py:1`
- `title` ← `src/updater.py:1`
</details>

---
</details>

<a id="scheduled-startup-tasks"></a>
<details>
<summary>✅ <b>Scheduled startup tasks</b>: Add or remove Prospero from startup.</summary>

Type `Add Prospero to Scheduled Tasks` or `Remove Prospero from Scheduled Tasks` and press Enter.

**Related:** [Auto start on login](#auto-start-on-login), [Custom commands](#custom-commands), [Timed commands](#timed-commands)

<details>
<summary><b>Developer notes</b></summary>

Uses `src/platform_specific/windows/startup.py` on Windows and `src/platform_specific/linux/startup.py` (XDG autostart) on Linux. `src/platform_specific/startup.py` selects the one for the platform. Both pass `--hidden` so startup does not spawn a window.
</details>

<details>
<summary>Sources: <i>scheduled-startup-tasks</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#scheduled-startup-tasks`
- `dev` ← `src/platform_specific/startup.py:18`
- `how` ← `src/platform_specific/startup.py:18`
- `related` ← `roadmap:docs/ROADMAP.md#scheduled-startup-tasks`
- `status` ← `src/platform_specific/startup.py:18`
- `summary` ← `src/platform_specific/startup.py:18`
- `title` ← `src/platform_specific/startup.py:18`
</details>

---
</details>

<a id="version"></a>
<details>
<summary>✅ <b>Version</b>: See the current version.</summary>

Type `Version`; the result describes the running version.

**Related:** [Check for updates](#check-for-updates), [Changelog after update](#changelog-after-update)

<details>
<summary><b>Developer notes</b></summary>

Reads `VERSION` from `src/constants.py`.
</details>

<details>
<summary>Sources: <i>version</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#version`
- `dev` ← `src/constants.py:1`
- `how` ← `src/constants.py:1`
- `related` ← `roadmap:docs/ROADMAP.md#version`
- `status` ← `src/constants.py:1`
- `summary` ← `src/constants.py:1`
- `title` ← `src/constants.py:1`
</details>

---
</details>

<a id="goodbye-message-on-shutdown"></a>
<details>
<summary>📝 <b>Goodbye message on shutdown</b>: Show a short message when a shutdown command runs.</summary>

Planned.

**Related:** [Shut down](#shut-down), [Restart](#restart)

<details>
<summary><b>Developer notes</b></summary>

A small UI addition around the shutdown command.
</details>

<details>
<summary>Sources: <i>goodbye-message-on-shutdown</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#goodbye-message-on-shutdown`
- `dev` ← `src/providers/command_provider/_power.py:81`
- `how` ← `src/providers/command_provider/_power.py:81`
- `related` ← `roadmap:docs/ROADMAP.md#goodbye-message-on-shutdown`
- `status` ← `src/providers/command_provider/_power.py:81`
- `summary` ← `src/providers/command_provider/_power.py:81`
- `title` ← `src/providers/command_provider/_power.py:81`
</details>

---
</details>

<a id="logout"></a>
<details>
<summary>📝 <b>Logout</b>: Log the user out.</summary>

Planned; not implemented.

**Related:** [Lock](#lock), [Shut down](#shut-down)

<details>
<summary><b>Developer notes</b></summary>

Would be another power option in the command provider.
</details>

<details>
<summary>Sources: <i>logout</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#logout`
- `dev` ← `src/providers/command_provider/_power.py:94`
- `how` ← `src/providers/command_provider/_power.py:94`
- `related` ← `roadmap:docs/ROADMAP.md#logout`
- `status` ← `src/providers/command_provider/_power.py:94`
- `summary` ← `src/providers/command_provider/_power.py:94`
- `title` ← `src/providers/command_provider/_power.py:94`
</details>

---
</details>

<a id="custom-commands"></a>
<details>
<summary>📝 <b>Custom commands</b>: Add your own shell commands as results.</summary>

Planned. You would define commands in the config and they would show up as results.

**Related:** [Scheduled startup tasks](#scheduled-startup-tasks), [Window commands](#window-commands), [Timed commands](#timed-commands), [Volume Provider](#volume-provider), [Multi-command](#multi-command)

<details>
<summary><b>Developer notes</b></summary>

Would extend the command registry with user-provided entries.
</details>

<details>
<summary>Sources: <i>custom-commands</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#custom-commands`
- `dev` ← `src/providers/command_provider/command_provider.py:1`
- `how` ← `src/providers/command_provider/command_provider.py:1`
- `related` ← `roadmap:docs/ROADMAP.md#custom-commands`
- `status` ← `src/providers/command_provider/command_provider.py:1`
- `summary` ← `src/providers/command_provider/command_provider.py:1`
- `title` ← `src/providers/command_provider/command_provider.py:1`
</details>

---
</details>

<a id="window-commands"></a>
<details>
<summary>📝 <b>Window commands</b>: Control open windows from the launcher.</summary>

Planned commands like `Raise <Window>`, `Quit <Window>`, `Minimize <Window>`, `Maximize <Window>`, and `Restart <Window>`.

**Related:** [Custom commands](#custom-commands), [The main window](#the-main-window)

<details>
<summary><b>Developer notes</b></summary>

Needs a Windows window-enumeration helper and a new command source.
</details>

<details>
<summary>Sources: <i>window-commands</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#window-commands`
- `dev` ← `src/providers/command_provider/command_provider.py:14`
- `how` ← `src/providers/command_provider/command_provider.py:14`
- `related` ← `roadmap:docs/ROADMAP.md#window-commands`
- `status` ← `src/providers/command_provider/command_provider.py:14`
- `summary` ← `src/providers/command_provider/command_provider.py:14`
- `title` ← `src/providers/command_provider/command_provider.py:14`
</details>

---
</details>

---

## Appearance & Themes
<p align="center">▰▰▰▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱</p>
<p align="center">1/6 done · 1 in progress · 4 planned</p>

<a id="system-dark-light-mode"></a>
<details>
<summary>✅ <b>System / Dark / Light mode</b>: Choose how Prospero looks, or follow the system.</summary>

Set `appearance.theme_mode` to `System`, `Dark`, or `Light` in the config. `System` follows the desktop light/dark setting (on Windows and Linux) and switches automatically.

**Related:** [Custom themes](#custom-themes), [Global color calculator](#global-color-calculator)

<details>
<summary><b>Developer notes</b></summary>

Defined in `src/configs/categories/appearance_category.py`. Theme changes are applied by `src/theme/_theme.py`, which reads the system preference from `QApplication.styleHints().colorScheme()` and listens to `colorSchemeChanged`.
</details>

<details>
<summary>Sources: <i>system-dark-light-mode</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#system-dark-light-mode`
- `dev` ← `src/theme/_theme.py:1`
- `how` ← `src/theme/_theme.py:1`
- `related` ← `roadmap:docs/ROADMAP.md#system-dark-light-mode`
- `status` ← `src/theme/_theme.py:1`
- `summary` ← `src/theme/_theme.py:1`
- `title` ← `src/theme/_theme.py:1`
</details>

---
</details>

<a id="custom-themes"></a>
<details>
<summary>📝 <b>Custom themes</b>: Use your own theme files.</summary>

Planned. The intended design is to set `appearance.dark_theme` and `appearance.light_theme` to theme files (or pass `--theme` / `--dark-theme` / `--light-theme`). Themes would be TOML files describing colors, fonts, and corner radius for the main window, query bar, results area, and result rows.

**Related:** [System / Dark / Light mode](#system-dark-light-mode), [Animated theme change](#animated-theme-change), [Global color calculator](#global-color-calculator), [Font customization](#font-customization)

<details>
<summary><b>Developer notes</b></summary>

`src/theme/_theme.py` already contains theme models and loading/fallback logic for TOML theme files, but the feature is not considered complete yet.
</details>

<details>
<summary>Sources: <i>custom-themes</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#custom-themes`
- `dev` ← `src/theme/_theme.py:14`
- `how` ← `src/theme/_theme.py:14`
- `related` ← `roadmap:docs/ROADMAP.md#custom-themes`
- `status` ← `src/theme/_theme.py:14`
- `summary` ← `src/theme/_theme.py:14`
- `title` ← `src/theme/_theme.py:14`
</details>

---
</details>

<a id="global-color-calculator"></a>
<details>
<summary>🚧 <b>Global color calculator</b>: One shared color system used by both the theme and the planned color provider.</summary>

In development. The color backend exists and is usable internally, but it is not yet exposed as a complete user-facing color workflow.

**Related:** [System / Dark / Light mode](#system-dark-light-mode), [Custom themes](#custom-themes), [Color Provider](#color-provider)

<details>
<summary><b>Developer notes</b></summary>

`src/color_calculator/` provides a ColorAide-based `Color` type, named-color loading, and settings (`apply_settings()`). It is Qt-free except for a lazy `Color.to_qcolor()`.
</details>

<details>
<summary>Sources: <i>global-color-calculator</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#global-color-calculator`
- `dev` ← `src/color_calculator/__init__.py:11`
- `how` ← `src/color_calculator/__init__.py:11`
- `related` ← `roadmap:docs/ROADMAP.md#global-color-calculator`
- `status` ← `src/color_calculator/__init__.py:11`
- `summary` ← `src/color_calculator/__init__.py:11`
- `title` ← `src/color_calculator/__init__.py:11`
</details>

---
</details>

<a id="animated-theme-change"></a>
<details>
<summary>📝 <b>Animated theme change</b>: Smoothly animate a switch between themes.</summary>

Planned. The idea is a circular reveal when the theme changes.

**Related:** [Custom themes](#custom-themes), [Open and close animation](#open-and-close-animation)

<details>
<summary><b>Developer notes</b></summary>

Designed in the project notes as a `ThemeMixin` that captures the old and new themes and reveals one over the other with an expanding circle.
</details>

<details>
<summary>Sources: <i>animated-theme-change</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#animated-theme-change`
- `dev` ← `src/theme/_theme.py:40`
- `how` ← `src/theme/_theme.py:40`
- `related` ← `roadmap:docs/ROADMAP.md#animated-theme-change`
- `status` ← `src/theme/_theme.py:40`
- `summary` ← `src/theme/_theme.py:40`
- `title` ← `src/theme/_theme.py:40`
</details>

---
</details>

<a id="font-customization"></a>
<details>
<summary>📝 <b>Font customization</b>: Set fonts separately for the query box, results, and descriptions, all inheriting from a base font.</summary>

Planned through the settings window.

**Related:** [Custom themes](#custom-themes), [The main window](#the-main-window), [Nerd font icon support](#segoe-icon-support)

<details>
<summary><b>Developer notes</b></summary>

The theme model already has font config per region; the missing part is exposing it in the settings UI.
</details>

<details>
<summary>Sources: <i>font-customization</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#font-customization`
- `dev` ← `src/theme/_theme.py:27`
- `how` ← `src/theme/_theme.py:27`
- `related` ← `roadmap:docs/ROADMAP.md#font-customization`
- `status` ← `src/theme/_theme.py:27`
- `summary` ← `src/theme/_theme.py:27`
- `title` ← `src/theme/_theme.py:27`
</details>

---
</details>

<a id="window-shadow"></a>
<details>
<summary>📝 <b>Window shadow</b>: Add a drop shadow around the window.</summary>

Planned.

**Related:** [The main window](#the-main-window), [Open and close animation](#open-and-close-animation)

<details>
<summary><b>Developer notes</b></summary>

It's hard _or not possible by me_ to draw a shadow to the window with trunslucent-to-mouse-inputs with PySide.
Current plan is to place another window underneath the main window solely for the shadow.
Or try with the use of OS specific APIs.
</details>

<details>
<summary>Sources: <i>window-shadow</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#window-shadow`
- `dev` ← `src/ui/main_window.py:97`
- `how` ← `src/ui/main_window.py:97`
- `related` ← `roadmap:docs/ROADMAP.md#window-shadow`
- `status` ← `src/ui/main_window.py:97`
- `summary` ← `src/ui/main_window.py:97`
- `title` ← `src/ui/main_window.py:97`
</details>

---
</details>

---

## Configuration & Settings
<p align="center">▰▰▰▰▰▰▰▰▰▰▰▰▰▱▱▱▱▱▱▱</p>
<p align="center">5/8 done · 0 in progress · 3 planned</p>

<a id="toml-config-file"></a>
<details>
<summary>✅ <b>TOML config file</b>: All settings live in one readable file.</summary>

Settings are stored in `%USERPROFILE%\.config\Prospero\Prospero.toml` on Windows and `~/.config/Prospero/Prospero.toml` on Linux, and created with defaults on first run. Pass `--config <path>` to use a different file.

**Related:** [Per-feature config files](#per-feature-config-files), [Config auto-reload](#config-auto-reload), [Every config as a command-line argument](#every-config-as-a-command-line-argument), [Config inheritance and dependencies](#config-inheritance-and-dependencies), [Command Line](#@command_line)

<details>
<summary><b>Developer notes</b></summary>

`src/configs/_configs.py` defines the `Configs` model using `pydantic` and `pydantic-settings`, with a TOML source and `tomli-w` for writing. A singleton `CONFIGS` is created at import.
</details>

<details>
<summary>Sources: <i>toml-config-file</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#toml-config-file`
- `dev` ← `src/configs/_configs.py:1`
- `how` ← `src/configs/_configs.py:1`
- `related` ← `roadmap:docs/ROADMAP.md#toml-config-file`
- `status` ← `src/configs/_configs.py:1`
- `summary` ← `src/configs/_configs.py:1`
- `title` ← `src/configs/_configs.py:1`
</details>

---
</details>

<a id="per-feature-config-files"></a>
<details>
<summary>✅ <b>Per-feature config files</b>: Some features keep a small config file of their own next to the main `Prospero.toml`.</summary>

Feature configs live in the same config directory (`~/.config/Prospero` on Linux, `%USERPROFILE%\.config\Prospero` on Windows). Prospero creates each file with defaults the first time the feature runs and never overwrites your edits. They are plain JSON today. See [Recent files](#recent-files-implemented) for `recent_fetch_methods.json`.

**Related:** [TOML config file](#toml-config-file), [Config inheritance and dependencies](#config-inheritance-and-dependencies)

<details>
<summary><b>Developer notes</b></summary>

`src/configs/individual_configs.py` provides `register_config_file(name, default)`. It creates the file atomically through `platform_specific.paths.write_text_atomic` (including parent directories), rejects names that would escape the config directory, and returns the absolute `Path`. Registering the same name twice raises `ValueError`, so register once at module import and use `get_config_file(name)` for lookups elsewhere.
</details>

<details>
<summary>Sources: <i>per-feature-config-files</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#per-feature-config-files`
- `dev` ← `src/configs/individual_configs.py:14`
- `how` ← `src/configs/individual_configs.py:14`
- `related` ← `roadmap:docs/ROADMAP.md#per-feature-config-files`
- `status` ← `src/configs/individual_configs.py:14`
- `summary` ← `src/configs/individual_configs.py:14`
- `title` ← `src/configs/individual_configs.py:14`
</details>

---
</details>

<a id="config-auto-reload"></a>
<details>
<summary>✅ <b>Config auto-reload</b>: The app notices when the config file changes.</summary>

Edit the config file and save it; Prospero picks up the change without restarting.

**Related:** [TOML config file](#toml-config-file), [Settings window](#settings-window), [Every config as a command-line argument](#every-config-as-a-command-line-argument)

<details>
<summary><b>Developer notes</b></summary>

Config values are observable (`src/config_models/_config_value.py`). The settings layer subscribes to changes and broadcasts a `ChangeEvent` to the UI.
</details>

<details>
<summary>Sources: <i>config-auto-reload</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#config-auto-reload`
- `dev` ← `src/config_models/_config_value.py:5`
- `how` ← `src/config_models/_config_value.py:5`
- `related` ← `roadmap:docs/ROADMAP.md#config-auto-reload`
- `status` ← `src/config_models/_config_value.py:5`
- `summary` ← `src/config_models/_config_value.py:5`
- `title` ← `src/config_models/_config_value.py:5`
</details>

---
</details>

<a id="maximum-results"></a>
<details>
<summary>📝 <b>Maximum results</b>: Control how many results a provider returns.</summary>

Planned. The config field `general.results_box.maximum_results` exists (default `5`), but the limit is not wired into provider result handling yet.

**Related:** [Pluggable providers](#pluggable-providers), [Threaded search](#threaded-search)

<details>
<summary><b>Developer notes</b></summary>

Config field is defined in `src/configs/categories/general_category.py`; result limiting still needs to be applied where providers/results are collected.
</details>

<details>
<summary>Sources: <i>maximum-results</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#maximum-results`
- `dev` ← `roadmap:docs/ROADMAP.md#maximum-results`
- `how` ← `roadmap:docs/ROADMAP.md#maximum-results`
- `related` ← `roadmap:docs/ROADMAP.md#maximum-results`
- `status` ← `roadmap:docs/ROADMAP.md#maximum-results`
- `summary` ← `roadmap:docs/ROADMAP.md#maximum-results`
- `title` ← `roadmap:docs/ROADMAP.md#maximum-results`
</details>

---
</details>

<a id="window-position-and-size"></a>
<details>
<summary>✅ <b>Window position and size</b>: Remember where the window opens and how big it is, using relative or absolute values.</summary>

Set `window_geometry.position` and `window_geometry.size`. Each has a `type` of `relative` or `absolute`, a "remember" option for position, and separate values for relative (percentage) and absolute (pixel) modes.

**Related:** [Remember window position](#remember-window-position), [The main window](#the-main-window)

<details>
<summary><b>Developer notes</b></summary>

Configured in `src/configs/categories/window_geometry_category.py` (converts between relative and absolute coordinates). `MainWindow` applies it via `_update_pos()` / `_update_size()` and updates/saves position on drag when "remember" is enabled.
</details>

<details>
<summary>Sources: <i>window-position-and-size</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#window-position-and-size`
- `dev` ← `src/ui/main_window.py:112`
- `how` ← `src/ui/main_window.py:112`
- `related` ← `roadmap:docs/ROADMAP.md#window-position-and-size`
- `status` ← `src/ui/main_window.py:112`
- `summary` ← `src/ui/main_window.py:112`
- `title` ← `src/ui/main_window.py:112`
</details>

---
</details>

<a id="every-config-as-a-command-line-argument"></a>
<details>
<summary>✅ <b>Every config as a command-line argument</b>: Any setting can be given on the command line.</summary>

For example, `--general.results_box.maximum_results 10`. The config parser accepts dotted setting names.

**Related:** [TOML config file](#toml-config-file), [Config auto-reload](#config-auto-reload), [Command Line](#@command_line)

<details>
<summary><b>Developer notes</b></summary>

Enabled by `cli_parse_args` on the settings model, with unknown arguments ignored so the app's own parser still works.
</details>

<details>
<summary>Sources: <i>every-config-as-a-command-line-argument</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#every-config-as-a-command-line-argument`
- `dev` ← `src/arg_parser.py:1`
- `how` ← `src/arg_parser.py:1`
- `related` ← `roadmap:docs/ROADMAP.md#every-config-as-a-command-line-argument`
- `status` ← `src/arg_parser.py:1`
- `summary` ← `src/arg_parser.py:1`
- `title` ← `src/arg_parser.py:1`
</details>

---
</details>

<a id="settings-window"></a>
<details>
<summary>📝 <b>Settings window</b>: A proper window for editing settings instead of the file.</summary>

Not released yet. The design is a foldable category tree on the left and the active settings on the right, with live preview.

**Related:** [Config auto-reload](#config-auto-reload), [Enable or disable a provider](#enable-or-disable-a-provider), [Future Ideas](#@future_ideas)

<details>
<summary><b>Developer notes</b></summary>

Work lives on the `settings-implementation` branch. Settings widgets come in categories and value types (checkbox, combo box, line edit, spin box, color edit, file and folder pickers), and can depend on or inherit from other settings.
</details>

<details>
<summary>Sources: <i>settings-window</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#settings-window`
- `dev` ← `roadmap:docs/ROADMAP.md#settings-window`
- `how` ← `roadmap:docs/ROADMAP.md#settings-window`
- `related` ← `roadmap:docs/ROADMAP.md#settings-window`
- `summary` ← `roadmap:docs/ROADMAP.md#settings-window`
- `title` ← `roadmap:docs/ROADMAP.md#settings-window`
</details>

---
</details>

<a id="config-inheritance-and-dependencies"></a>
<details>
<summary>📝 <b>Config inheritance and dependencies</b>: Let settings inherit values and show or hide based on other settings.</summary>

Planned as part of the settings window.

**Related:** [Per-feature config files](#per-feature-config-files), [TOML config file](#toml-config-file)

<details>
<summary><b>Developer notes</b></summary>

The config UI metadata already supports a `show` condition and `changed` hooks. Deeper inheritance and dependency rules are still open questions.
</details>

<details>
<summary>Sources: <i>config-inheritance-and-dependencies</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#config-inheritance-and-dependencies`
- `dev` ← `src/configs/_ui_info.py:1`
- `how` ← `src/configs/_ui_info.py:1`
- `related` ← `roadmap:docs/ROADMAP.md#config-inheritance-and-dependencies`
- `status` ← `src/configs/_ui_info.py:1`
- `summary` ← `src/configs/_ui_info.py:1`
- `title` ← `src/configs/_ui_info.py:1`
</details>

---
</details>

---

## Window & UI
<p align="center">▰▰▰▰▰▰▰▰▰▰▰▰▰▱▱▱▱▱▱▱</p>
<p align="center">4/6 done · 1 in progress · 1 planned</p>

<a id="open-and-close-animation"></a>
<details>
<summary>✅ <b>Open and close animation</b>: The window grows in and shrinks out with easing.</summary>

Automatic when you open or close it.

**Related:** [The main window](#the-main-window), [Animated theme change](#animated-theme-change), [Window shadow](#window-shadow)

<details>
<summary><b>Developer notes</b></summary>

Width and height animations in `MainWindow`, plus an animated results layout (`src/shared_ui_elements/custom_vbox_layout.py`). Vertical-direction animation is a possible future extension.
</details>

<details>
<summary>Sources: <i>open-and-close-animation</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#open-and-close-animation`
- `dev` ← `src/ui/main_window.py:31`
- `how` ← `src/ui/main_window.py:31`
- `related` ← `roadmap:docs/ROADMAP.md#open-and-close-animation`
- `status` ← `src/ui/main_window.py:31`
- `summary` ← `src/ui/main_window.py:31`
- `title` ← `src/ui/main_window.py:31`
</details>

---
</details>

<a id="focused-result-bar"></a>
<details>
<summary>✅ <b>Focused-result bar</b>: A small vertical bar marks the currently selected result.</summary>

It follows the selected row as you move up and down.

**Related:** [Result navigation](#result-navigation), [Scroll to the focused result](#scroll-to-the-focused-result)

<details>
<summary><b>Developer notes</b></summary>

`src/ui/_focused_result_bar.py`, positioned by the main window. A more animated line in front of the selected result is a possible future polish.
</details>

<details>
<summary>Sources: <i>focused-result-bar</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#focused-result-bar`
- `dev` ← `src/ui/_focused_result_bar.py:1`
- `how` ← `src/ui/_focused_result_bar.py:1`
- `related` ← `roadmap:docs/ROADMAP.md#focused-result-bar`
- `status` ← `src/ui/_focused_result_bar.py:1`
- `summary` ← `src/ui/_focused_result_bar.py:1`
- `title` ← `src/ui/_focused_result_bar.py:1`
</details>

---
</details>

<a id="scroll-to-the-focused-result"></a>
<details>
<summary>✅ <b>Scroll to the focused result</b>: The list scrolls so the selected result is always visible.</summary>

Automatic when you navigate with the arrow keys.

**Related:** [Result navigation](#result-navigation), [Focused-result bar](#focused-result-bar)

<details>
<summary><b>Developer notes</b></summary>

`_scroll_results_if_needed()` in `src/ui/main_window.py` animates the scrollbar.
</details>

<details>
<summary>Sources: <i>scroll-to-the-focused-result</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#scroll-to-the-focused-result`
- `dev` ← `src/ui/main_window.py:44`
- `how` ← `src/ui/main_window.py:44`
- `related` ← `roadmap:docs/ROADMAP.md#scroll-to-the-focused-result`
- `status` ← `src/ui/main_window.py:44`
- `summary` ← `src/ui/main_window.py:44`
- `title` ← `src/ui/main_window.py:44`
</details>

---
</details>

<a id="remember-window-position"></a>
<details>
<summary>✅ <b>Remember window position</b>: Reopen the window where you last put it.</summary>

Enable "remember" in `window_geometry.position`.

**Related:** [Window position and size](#window-position-and-size), [The main window](#the-main-window)

<details>
<summary><b>Developer notes</b></summary>

The position config is updated on drag and saved. Smooth animation when the configured position changes is a possible future extension.
</details>

<details>
<summary>Sources: <i>remember-window-position</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#remember-window-position`
- `dev` ← `src/ui/main_window.py:57`
- `how` ← `src/ui/main_window.py:57`
- `related` ← `roadmap:docs/ROADMAP.md#remember-window-position`
- `status` ← `src/ui/main_window.py:57`
- `summary` ← `src/ui/main_window.py:57`
- `title` ← `src/ui/main_window.py:57`
</details>

---
</details>

<a id="suggestions-and-autofill"></a>
<details>
<summary>👀 <b>Suggestions and autofill</b>: Show a suggested completion in the query box for the focused result.</summary>

When a focused result provides a suggestion, the query box renders the remaining suffix as faint text. This is currently under review because the use case is still unclear and accepting the suggestion with a key (for example `Tab`) is not wired up yet.

**Related:** [Customizable placeholder](#customizable-placeholder), [Result navigation](#result-navigation), [Query presets](#query-presets)

<details>
<summary><b>Developer notes</b></summary>

`QueryBox.set_suggestion()` / `_update_suggestion()` in `src/ui/_query_box/query_box.py` render the suffix. `MainWindow` passes `result.attributes.suggestion_request` to the query box. Results can set `suggestion_request`; missing piece is an explicit accept/autofill keybinding.
</details>

<details>
<summary>Sources: <i>suggestions-and-autofill</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#suggestions-and-autofill`
- `dev` ← `src/ui/_query_box/query_box.py:14`
- `how` ← `src/ui/_query_box/query_box.py:14`
- `related` ← `roadmap:docs/ROADMAP.md#suggestions-and-autofill`
- `status` ← `src/ui/_query_box/query_box.py:14`
- `summary` ← `src/ui/_query_box/query_box.py:14`
- `title` ← `src/ui/_query_box/query_box.py:14`
</details>

---
</details>

<a id="changelog-after-update"></a>
<details>
<summary>📝 <b>Changelog after update</b>: Show what changed after an automatic update.</summary>

Planned. On first launch after an update, the changelog would be shown.

**Related:** [Auto updater](#auto-updater), [Version](#version)

<details>
<summary><b>Developer notes</b></summary>

Would use the release body already returned by the updater.
</details>

<details>
<summary>Sources: <i>changelog-after-update</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#changelog-after-update`
- `dev` ← `src/updater.py:29`
- `how` ← `src/updater.py:29`
- `related` ← `roadmap:docs/ROADMAP.md#changelog-after-update`
- `status` ← `src/updater.py:29`
- `summary` ← `src/updater.py:29`
- `title` ← `src/updater.py:29`
</details>

---
</details>

---

## Query Box
<p align="center">▰▰▰▰▰▰▰▰▰▰▰▱▱▱▱▱▱▱▱▱</p>
<p align="center">4/7 done · 0 in progress · 3 planned</p>

<a id="customizable-placeholder"></a>
<details>
<summary>✅ <b>Customizable placeholder</b>: Show live information in the empty query box using placeholder tokens.</summary>

The query box can show a placeholder when the query is empty. The placeholder is a format string with tokens wrapped in braces, for example:

```
{time:{h}:{mm}:{ss} {A}}
{time: {d}.{month}.{YYYY}} {time:{h}:{mm}:{ss} {A}}
{app.name} v{app.version}
CPU {system.cpu_usage} | RAM {system.memory_usage}
```

Token forms:
- `{token}` — insert a token value.
- `{token:arg}` — pass an argument to the token (used by some tokens).
- `{token:{inner}:{inner2}}` — nested formatting (common for time).

Available tokens:
- **Date/time:** `{time:...}` (formatted time, supports nested tokens like `{h}`, `{mm}`, `{ss}`, `{A}`, `{d}`, `{month}`, `{YYYY}`), `{YYYY}`, `{YY}`, `{M}`, `{MM}`, `{MMM}`, `{MMMM}`, `{month}`, `{D}`, `{DD}`, `{DDD}`, `{DDDD}`, `{d}`, `{dd}`, `{ddd}`, `{dddd}`, `{H}`, `{HH}`, `{h}`, `{hh}`, `{m}`, `{mm}`, `{s}`, `{ss}`, `{S}`, `{SSS}`, `{A}`, `{a}`, `{W}`, `{WW}`. Using `{SSS}` switches refresh to millisecond updates.
- **App info:** `{app.name}`, `{app.version}`, `{app.pid}`, `{app.uptime}`, `{v.major}`, `{v.minor}`, `{v.micro}`, `{v.patch}`.
- **System info:** `{system.os}`, `{system.arch}`, `{system.hostname}`, `{system.cpu_usage}`, `{system.memory_usage}`, `{system.battery}`, `{system.uptime}`, `{system.network_status}`.
- **Formatting/unit helpers:** `{size}`, `{d}` (duration), `{ff}`, `{f%}`, `{fcf}`, `{lower}`, `{upper}`, `{title}`.
- **Provider tokens:** providers can register their own tokens (for example `{provider.calc.result}`, `{provider.calc.last_result}`).

Current limitation: the placeholder format is currently set in code (`src/ui/_query_box/query_box.py`), not by a user config setting yet. Binding the format to config is planned.

**Related:** [Provider-defined placeholder tokens](#provider-defined-placeholder-tokens), [Suggestions and autofill](#suggestions-and-autofill), [Result count token](#result-count-token), [Provider count token](#provider-count-token), [Custom shell tokens](#custom-shell-tokens), [Query presets](#query-presets)

<details>
<summary><b>Developer notes</b></summary>

Implemented in `src/ui/_query_box/_placeholder_formatter.py`. Tokens are registered through `src/query_placeholder_tokens.py` via `register_query_placeholder_token()`. Each token can define update interval, fallback, and optional argument handling. `QueryBox` owns a `PlaceholderFormatter` and repaints when `updated` fires.
</details>

<details>
<summary>Sources: <i>customizable-placeholder</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#customizable-placeholder`
- `dev` ← `src/ui/_query_box/_placeholder_formatter.py:1`
- `how` ← `src/ui/_query_box/_placeholder_formatter.py:1`
- `related` ← `roadmap:docs/ROADMAP.md#customizable-placeholder`
- `status` ← `src/ui/_query_box/_placeholder_formatter.py:1`
- `summary` ← `src/ui/_query_box/_placeholder_formatter.py:1`
- `title` ← `src/ui/_query_box/_placeholder_formatter.py:1`
</details>

---
</details>

<a id="loading-animation"></a>
<details>
<summary>✅ <b>Loading animation</b>: The query box shows an animated line while providers are working.</summary>

Automatic. It appears while results are loading and disappears when they are ready.

**Related:** [Threaded search](#threaded-search), [Icon loading](#icon-loading)

<details>
<summary><b>Developer notes</b></summary>

`src/ui/_query_box/query_box.py` draws a tapered arc along the bottom edge, synced to the screen refresh rate (capped at 120 fps).
</details>

<details>
<summary>Sources: <i>loading-animation</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#loading-animation`
- `dev` ← `src/ui/_query_box/query_box.py:1`
- `how` ← `src/ui/_query_box/query_box.py:1`
- `related` ← `roadmap:docs/ROADMAP.md#loading-animation`
- `status` ← `src/ui/_query_box/query_box.py:1`
- `summary` ← `src/ui/_query_box/query_box.py:1`
- `title` ← `src/ui/_query_box/query_box.py:1`
</details>

---
</details>

<a id="result-count-token"></a>
<details>
<summary>✅ <b>Result count token</b>: Insert the number of current results.</summary>

Use `{app.result_count}` in the placeholder.

**Related:** [Customizable placeholder](#customizable-placeholder), [Provider count token](#provider-count-token), [The main window](#the-main-window)

<details>
<summary><b>Developer notes</b></summary>

Registered by the main window and updated whenever results change.
</details>

<details>
<summary>Sources: <i>result-count-token</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#result-count-token`
- `dev` ← `src/ui/main_window.py:70`
- `how` ← `src/ui/main_window.py:70`
- `related` ← `roadmap:docs/ROADMAP.md#result-count-token; src/ui/main_window.py:70`
- `status` ← `src/ui/main_window.py:70`
- `summary` ← `src/ui/main_window.py:70`
- `title` ← `src/ui/main_window.py:70`
</details>

---
</details>

<a id="provider-count-token"></a>
<details>
<summary>📝 <b>Provider count token</b>: Insert the number of providers that returned results.</summary>

Planned.

**Related:** [Result count token](#result-count-token), [Customizable placeholder](#customizable-placeholder)

<details>
<summary><b>Developer notes</b></summary>

Would be a sibling of `app.result_count`.
</details>

<details>
<summary>Sources: <i>provider-count-token</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#provider-count-token`
- `dev` ← `src/ui/main_window.py:84`
- `how` ← `src/ui/main_window.py:84`
- `related` ← `roadmap:docs/ROADMAP.md#provider-count-token`
- `status` ← `src/ui/main_window.py:84`
- `summary` ← `src/ui/main_window.py:84`
- `title` ← `src/ui/main_window.py:84`
</details>

---
</details>

<a id="custom-shell-tokens"></a>
<details>
<summary>📝 <b>Custom shell tokens</b>: Fetch a token's value by running a shell command.</summary>

Planned. A token could run a command and show its output.

**Related:** [Customizable placeholder](#customizable-placeholder), [Terminal mode](#terminal-mode), [Terminal / Shell Provider](#terminal-shell-provider)

<details>
<summary><b>Developer notes</b></summary>

Would extend the token registration API.
</details>

<details>
<summary>Sources: <i>custom-shell-tokens</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#custom-shell-tokens`
- `dev` ← `src/query_placeholder_tokens.py:19`
- `how` ← `src/query_placeholder_tokens.py:19`
- `related` ← `roadmap:docs/ROADMAP.md#custom-shell-tokens`
- `status` ← `src/query_placeholder_tokens.py:19`
- `summary` ← `src/query_placeholder_tokens.py:19`
- `title` ← `src/query_placeholder_tokens.py:19`
</details>

---
</details>

<a id="query-presets"></a>
<details>
<summary>📝 <b>Query presets</b>: Save and reuse favourite queries.</summary>

Planned.

**Related:** [Customizable placeholder](#customizable-placeholder), [Suggestions and autofill](#suggestions-and-autofill), [Passing data between providers](#passing-data-between-providers)

<details>
<summary><b>Developer notes</b></summary>

Not designed in detail yet.
</details>

<details>
<summary>Sources: <i>query-presets</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#query-presets`
- `dev` ← `roadmap:docs/ROADMAP.md#query-presets`
- `how` ← `roadmap:docs/ROADMAP.md#query-presets`
- `related` ← `roadmap:docs/ROADMAP.md#query-presets`
- `summary` ← `roadmap:docs/ROADMAP.md#query-presets`
- `title` ← `roadmap:docs/ROADMAP.md#query-presets`
</details>

---
</details>

<a id="provider-defined-placeholder-tokens"></a>
<details>
<summary>✅ <b>Provider-defined placeholder tokens</b>: Providers can register their own tokens for the query-box placeholder.</summary>

Tokens are registered by name and can be used in the placeholder format as `{token.name}`. For example, the calculator provider registers `{provider.calc.result}` and `{provider.calc.last_result}`.

**Related:** [Customizable placeholder](#customizable-placeholder), [Last-answer token](#last-answer-token)

<details>
<summary><b>Developer notes</b></summary>

`register_query_placeholder_token()` / `unregister_query_placeholder_token()` in `src/query_placeholder_tokens.py` back the token registry. `PlaceholderFormatter` reads registered tokens and updates when hooks fire.
</details>

<details>
<summary>Sources: <i>provider-defined-placeholder-tokens</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#provider-defined-placeholder-tokens`
- `dev` ← `src/query_placeholder_tokens.py:6`
- `how` ← `src/query_placeholder_tokens.py:6`
- `related` ← `roadmap:docs/ROADMAP.md#provider-defined-placeholder-tokens`
- `status` ← `src/query_placeholder_tokens.py:6`
- `summary` ← `src/query_placeholder_tokens.py:6`
- `title` ← `src/query_placeholder_tokens.py:6`
</details>

---
</details>

---

## Icons
<p align="center">▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▱▱▱▱▱</p>
<p align="center">3/4 done · 0 in progress · 1 planned</p>

<a id="icon-loading"></a>
<details>
<summary>✅ <b>Icon loading</b>: Results show real icons loaded through a platform-aware icon system.</summary>

Icons are loaded automatically for results that provide an `IconLoadMethod`. How loading works depends on platform and method:

- **Windows** (`src/platform_specific/windows/icons.py`): uses Win32 shell APIs (`SHGetFileInfoW`) to fetch file icons as `QImage` (thread-safe). Supports real file icons, generic type icons, and packaged/UWP app icons via App User Model ID.
- **Linux** (`src/platform_specific/linux/icons.py`): resolves icon names through `QIcon.fromTheme()` (freedesktop icon theme lookup) and can load icon/image files from a path. The app provider resolves `.desktop` `Icon=` names to usable icon sources.
- **Common methods** (`src/data_objects.py` `LoadMethod` / `IconLoadMethod`): `win32api`, `win32api_generic`, `win32api_windows_app`, `load_file`, `linux_find`, `q_file_icon_provider`, `from_q_mime_type`, `default`, `loading`. Results pass an `IconLoadMethod` (with optional file path / app id / icon name); the UI/icon widget handles loading state and fallback.

This is automatic for built-in app results and recent-file results (recent files use MIME-type icon lookup when possible).

**Related:** [Icon caching](#icon-caching), [Loading spinner and default icon](#loading-spinner-and-default-icon), [App icons](#app-icons), [Loading animation](#loading-animation), [Nerd font icon support](#segoe-icon-support)

<details>
<summary><b>Developer notes</b></summary>

`src/platform_specific/icons.py` is the facade that selects the platform implementation. `IconLoadMethod` is a lightweight cached descriptor in `src/data_objects.py`. `src/shared_ui_elements/icon.py` renders icon state (loading/default/loaded) and caching.
</details>

<details>
<summary>Sources: <i>icon-loading</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#icon-loading`
- `dev` ← `src/platform_specific/icons.py:3`
- `how` ← `src/platform_specific/icons.py:3`
- `related` ← `roadmap:docs/ROADMAP.md#icon-loading`
- `status` ← `src/platform_specific/icons.py:3`
- `summary` ← `src/platform_specific/icons.py:3`
- `title` ← `src/platform_specific/icons.py:3`
</details>

---
</details>

<a id="loading-spinner-and-default-icon"></a>
<details>
<summary>✅ <b>Loading spinner and default icon</b>: Show a spinner while an icon loads and a default icon if it fails.</summary>

Automatic.

**Related:** [Icon loading](#icon-loading), [Icon caching](#icon-caching)

<details>
<summary><b>Developer notes</b></summary>

`src/shared_ui_elements/icon.py` manages the icon state (default, loading, loaded) and animates the spinner. A zoom/load-change animation is a possible future polish.
</details>

<details>
<summary>Sources: <i>loading-spinner-and-default-icon</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#loading-spinner-and-default-icon`
- `dev` ← `src/shared_ui_elements/icon.py:1`
- `how` ← `src/shared_ui_elements/icon.py:1`
- `related` ← `roadmap:docs/ROADMAP.md#loading-spinner-and-default-icon`
- `status` ← `src/shared_ui_elements/icon.py:1`
- `summary` ← `src/shared_ui_elements/icon.py:1`
- `title` ← `src/shared_ui_elements/icon.py:1`
</details>

---
</details>

<a id="icon-caching"></a>
<details>
<summary>✅ <b>Icon caching</b>: Loaded icons are cached and reused.</summary>

Icons load faster the second time. Each cached icon will expire in 10 minutes. Refetches if expired.

**Related:** [Icon loading](#icon-loading), [Launch applications](#launch-applications), [Loading spinner and default icon](#loading-spinner-and-default-icon), [Lower memory use](#lower-memory-use)

<details>
<summary><b>Developer notes</b></summary>

The icon widget keeps a cache with a timeout.
</details>

<details>
<summary>Sources: <i>icon-caching</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#icon-caching`
- `dev` ← `src/shared_ui_elements/icon.py:14`
- `how` ← `src/shared_ui_elements/icon.py:14`
- `related` ← `roadmap:docs/ROADMAP.md#icon-caching`
- `status` ← `src/shared_ui_elements/icon.py:14`
- `summary` ← `src/shared_ui_elements/icon.py:14`
- `title` ← `src/shared_ui_elements/icon.py:14`
</details>

---
</details>

<a id="segoe-icon-support"></a>
<details>
<summary>📝 <b>Nerd font icon support</b>: Add a Nerd Font icon source for results and UI elements.</summary>

Planned. This would allow using Nerd Font glyphs as icons in addition to platform/file icons.

**Related:** [Icon loading](#icon-loading), [Font customization](#font-customization)

<details>
<summary><b>Developer notes</b></summary>

Would add a Nerd Font load method to `IconLoadMethod`/`LoadMethod` and render glyphs in the icon system.
</details>

<details>
<summary>Sources: <i>segoe-icon-support</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#segoe-icon-support`
- `dev` ← `src/platform_specific/icons.py:22`
- `how` ← `src/platform_specific/icons.py:22`
- `related` ← `roadmap:docs/ROADMAP.md#segoe-icon-support`
- `status` ← `src/platform_specific/icons.py:22`
- `summary` ← `src/platform_specific/icons.py:22`
- `title` ← `src/platform_specific/icons.py:22`
</details>

---
</details>

---

## Online, Updates & Offline
<p align="center">▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰▰</p>
<p align="center">4/4 done · 0 in progress · 0 planned</p>

<a id="auto-updater"></a>
<details>
<summary>✅ <b>Auto updater</b>: Check for new versions on GitHub and install them.</summary>

Use the `Updater` command. The latest release is fetched, verified, downloaded, and extracted into a new version directory. Download and extraction both show progress in the result widget, and either phase can be cancelled with Enter. Auto Install is on by default; turn it off in the result widget to install manually with Enter. After installation, press Enter to restart into the new version.

**Related:** [Check for updates](#check-for-updates), [Custom update server](#custom-update-server), [Changelog after update](#changelog-after-update), [Network client](#network-client)

<details>
<summary><b>Developer notes</b></summary>

`src/updater.py` fetches the latest release from the GitHub API and selects the preferred platform asset (`*-windows-x86_64.tar.xz` or `*-linux-x86_64.tar.xz`), with `*-windows-x86_64.zip` and `*-linux-x86_64.tar.gz` kept as legacy fallbacks. It verifies the advertised size and `sha256` digest, then extracts with traversal checks into `versions/<version>/` when the UI requests installation. Windows writes `pending.txt` and starts `ProsperoLauncher.exe --wait-pid <pid>`; the launcher waits for the old process, promotes `current.txt` and starts the new version. Linux atomically swaps the `current` symlink. The restart is user-triggered from the result widget; running from source can check for updates but refuses installation. Cleanup keeps the current and previous versions for rollback.

The Linux tarball uses a single `Prospero-<version>/` top-level directory containing `Prospero/`, `install.sh`, `uninstall.sh`, `prospero.desktop` and `VERSION`. The updater unwraps that directory before selecting the app tree, so the same asset works for both installation and updates. Installation copies `uninstall.sh` to the stable install root and records every path it used in `install-paths.env`, so custom `PROSPERO_INSTALL_ROOT`, `XDG_BIN_HOME` and `XDG_DATA_HOME` values are handled correctly. The uninstaller removes only the install root, launcher symlink, desktop entry and icon; settings and application data are preserved unless `--purge-data` is passed. The generated `.desktop` file also exposes an **Uninstall Prospero** desktop action for desktop environments that support context-menu actions.
</details>

<details>
<summary>Sources: <i>auto-updater</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#auto-updater`
- `dev` ← `src/updater.py:14`
- `how` ← `src/updater.py:14`
- `related` ← `roadmap:docs/ROADMAP.md#auto-updater`
- `status` ← `src/updater.py:14`
- `summary` ← `src/updater.py:14`
- `title` ← `src/updater.py:14`
</details>

---
</details>

<a id="custom-update-server"></a>
<details>
<summary>✅ <b>Custom update server</b>: Point updates at a mirror or different domain.</summary>

Pass `--update-domain <url>` on the command line.

**Related:** [Auto updater](#auto-updater), [Offline mode](#offline-mode)

<details>
<summary><b>Developer notes</b></summary>

The network client supports per-service base URL overrides (`set_base_url`). The updater applies the override for the `github` service.
</details>

<details>
<summary>Sources: <i>custom-update-server</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#custom-update-server`
- `dev` ← `src/network/_client.py:23`
- `how` ← `src/network/_client.py:23`
- `related` ← `roadmap:docs/ROADMAP.md#custom-update-server`
- `status` ← `src/network/_client.py:23`
- `summary` ← `src/network/_client.py:23`
- `title` ← `src/network/_client.py:23`
</details>

---
</details>

<a id="offline-mode"></a>
<details>
<summary>✅ <b>Offline mode</b>: Run without connecting to the internet.</summary>

Pass `--offline`. Fetches and downloads are refused while this is set.

**Related:** [Network client](#network-client), [Custom update server](#custom-update-server), [Optional dependency manager](#optional-dependency-manager)

<details>
<summary><b>Developer notes</b></summary>

`src/network/_client.py` checks an `offline` flag and returns an offline error instead of making requests. Some paths may still need hardening to guarantee nothing online is attempted while offline.
</details>

<details>
<summary>Sources: <i>offline-mode</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#offline-mode`
- `dev` ← `src/network/_client.py:36`
- `how` ← `src/network/_client.py:36`
- `related` ← `roadmap:docs/ROADMAP.md#offline-mode`
- `status` ← `src/network/_client.py:36`
- `summary` ← `src/network/_client.py:36`
- `title` ← `src/network/_client.py:36`
</details>

---
</details>

<a id="network-client"></a>
<details>
<summary>✅ <b>Network client</b>: One shared, safe way to make network requests.</summary>

No direct action; it powers updates and other network features.

**Related:** [Offline mode](#offline-mode), [Auto updater](#auto-updater), [Lyrics Provider](#lyrics-provider)

<details>
<summary><b>Developer notes</b></summary>

`src/network/_client.py` wraps `QNetworkAccessManager` with a User-Agent header, timeouts, safe redirects, streaming downloads, and cancellation.
</details>

<details>
<summary>Sources: <i>network-client</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#network-client`
- `dev` ← `src/network/_client.py:49`
- `how` ← `src/network/_client.py:49`
- `related` ← `roadmap:docs/ROADMAP.md#network-client`
- `status` ← `src/network/_client.py:49`
- `summary` ← `src/network/_client.py:49`
- `title` ← `src/network/_client.py:49`
</details>

---
</details>

---

## Command Line
<p align="center">▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱</p>
<p align="center">0/0 done · 0 in progress · 0 planned</p>

Prospero can be configured and launched from the command line. These arguments are implemented.

<a id="@command_line"></a>
<details>
<summary><b>Details</b></summary>

**Related:** [Every config as a command-line argument](#every-config-as-a-command-line-argument), [TOML config file](#toml-config-file)

Prospero can be configured and launched from the command line. These arguments are implemented.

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

<details>
<summary><b>Developer notes</b></summary>

Parsed with `argparse` in `src/arg_parser.py`. Unknown arguments are ignored so that the config's own command-line source can also read dotted setting names.
</details>

<details>
<summary>Sources: <i>@command_line</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#@command_line`
- `dev` ← `src/arg_parser.py:14`
- `how` ← `src/arg_parser.py:14`
- `related` ← `roadmap:docs/ROADMAP.md#@command_line`
- `status` ← `src/arg_parser.py:14`
- `summary` ← `src/arg_parser.py:14`
- `title` ← `src/arg_parser.py:14`
</details>
</details>

---

## Integrations
<p align="center">▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱</p>
<p align="center">0/3 done · 0 in progress · 3 planned</p>

These connect Prospero to other tools. They are not built yet.

<a id="everything-search"></a>
<details>
<summary>📝 <b>Everything search</b>: Use the Everything tool to search files quickly.</summary>

Planned as part of the file-system provider.

**Related:** [File System Provider](#file-system-provider), [Fuzzy search](#fuzzy-search)

<details>
<summary><b>Developer notes</b></summary>

Would talk to Everything's SDK or its command-line interface.
</details>

<details>
<summary>Sources: <i>everything-search</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#everything-search`
- `dev` ← `roadmap:docs/ROADMAP.md#everything-search`
- `how` ← `roadmap:docs/ROADMAP.md#everything-search`
- `related` ← `roadmap:docs/ROADMAP.md#everything-search`
- `summary` ← `roadmap:docs/ROADMAP.md#everything-search`
- `title` ← `roadmap:docs/ROADMAP.md#everything-search`
</details>

---
</details>

<a id="clipboard-monitoring"></a>
<details>
<summary>📝 <b>Clipboard monitoring</b>: Watch the clipboard and offer quick actions for what it holds.</summary>

Planned. Copy something, then open Prospero to see suggested actions.

**Related:** [Share Provider](#share-provider), [Tags and aliases](#tags-and-aliases)

<details>
<summary><b>Developer notes</b></summary>

Would need a clipboard watcher and a provider that reacts to changes.
</details>

<details>
<summary>Sources: <i>clipboard-monitoring</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#clipboard-monitoring`
- `dev` ← `roadmap:docs/ROADMAP.md#clipboard-monitoring`
- `how` ← `roadmap:docs/ROADMAP.md#clipboard-monitoring`
- `related` ← `roadmap:docs/ROADMAP.md#clipboard-monitoring`
- `summary` ← `roadmap:docs/ROADMAP.md#clipboard-monitoring`
- `title` ← `roadmap:docs/ROADMAP.md#clipboard-monitoring`
</details>

---
</details>

<a id="tags-and-aliases"></a>
<details>
<summary>📝 <b>Tags and aliases</b>: Search results by tag or alias instead of only by name.</summary>

Planned. Typing a tag like `Power` would show all power-related commands.

**Related:** [Launch applications](#launch-applications), [Clipboard monitoring](#clipboard-monitoring)

<details>
<summary><b>Developer notes</b></summary>

Would add tags to results and include them in matching.
</details>

<details>
<summary>Sources: <i>tags-and-aliases</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#tags-and-aliases`
- `dev` ← `roadmap:docs/ROADMAP.md#tags-and-aliases`
- `how` ← `roadmap:docs/ROADMAP.md#tags-and-aliases`
- `related` ← `roadmap:docs/ROADMAP.md#tags-and-aliases`
- `summary` ← `roadmap:docs/ROADMAP.md#tags-and-aliases`
- `title` ← `roadmap:docs/ROADMAP.md#tags-and-aliases`
</details>

---
</details>

---

## Planned Providers
<p align="center">▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱</p>
<p align="center">0/6 done · 0 in progress · 6 planned</p>

These providers are designed but not built yet (the color provider has some experimental work).

<a id="file-system-provider"></a>
<details>
<summary>📝 <b>File System Provider</b>: Browse files and folders from the launcher.</summary>

Planned: search by any part of a path, see file details, multi-select with `,`, and open a file with an app.

**Related:** [Everything search](#everything-search), [Launch applications](#launch-applications)

<details>
<summary><b>Developer notes</b></summary>

Intended to use the Everything tool for search and the Windows registry for "Open With" details.
</details>

<details>
<summary>Sources: <i>file-system-provider</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#file-system-provider`
- `dev` ← `roadmap:docs/ROADMAP.md#file-system-provider`
- `how` ← `roadmap:docs/ROADMAP.md#file-system-provider`
- `related` ← `roadmap:docs/ROADMAP.md#file-system-provider`
- `summary` ← `roadmap:docs/ROADMAP.md#file-system-provider`
- `title` ← `roadmap:docs/ROADMAP.md#file-system-provider`
</details>

---
</details>

<a id="volume-provider"></a>
<details>
<summary>📝 <b>Volume Provider</b>: Adjust system and per-app volume.</summary>

Planned syntax like `Volume 5` or `<App Name> Volume 5`.

**Related:** [Custom commands](#custom-commands), [Pluggable providers](#pluggable-providers)

<details>
<summary><b>Developer notes</b></summary>

Would show a slider widget and control the Windows audio session.
</details>

<details>
<summary>Sources: <i>volume-provider</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#volume-provider`
- `dev` ← `roadmap:docs/ROADMAP.md#volume-provider`
- `how` ← `roadmap:docs/ROADMAP.md#volume-provider`
- `related` ← `roadmap:docs/ROADMAP.md#volume-provider`
- `summary` ← `roadmap:docs/ROADMAP.md#volume-provider`
- `title` ← `roadmap:docs/ROADMAP.md#volume-provider`
</details>

---
</details>

<a id="color-provider"></a>
<details>
<summary>📝 <b>Color Provider</b>: Deal with colors: pick, convert, and mix them.</summary>

Planned features include a color wheel, mode conversion (for example hex to RGB), mixing colors, and a palette. Experimental code exists but is not on the main branch yet.

**Related:** [Global color calculator](#global-color-calculator), [Pluggable providers](#pluggable-providers)

<details>
<summary><b>Developer notes</b></summary>

Built on the shared `src/color_calculator/` module, which uses `coloraide`.
</details>

<details>
<summary>Sources: <i>color-provider</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#color-provider`
- `dev` ← `roadmap:docs/ROADMAP.md#color-provider`
- `how` ← `roadmap:docs/ROADMAP.md#color-provider`
- `related` ← `roadmap:docs/ROADMAP.md#color-provider`
- `summary` ← `roadmap:docs/ROADMAP.md#color-provider`
- `title` ← `roadmap:docs/ROADMAP.md#color-provider`
</details>

---
</details>

<a id="terminal-shell-provider"></a>
<details>
<summary>📝 <b>Terminal / Shell Provider</b>: Run commands and watch their output live.</summary>

Planned: type a command and see standard output update in the result.

**Related:** [Terminal mode](#terminal-mode), [Custom shell tokens](#custom-shell-tokens)

<details>
<summary><b>Developer notes</b></summary>

Would stream process output into a custom result widget.
</details>

<details>
<summary>Sources: <i>terminal-shell-provider</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#terminal-shell-provider`
- `dev` ← `roadmap:docs/ROADMAP.md#terminal-shell-provider`
- `how` ← `roadmap:docs/ROADMAP.md#terminal-shell-provider`
- `related` ← `roadmap:docs/ROADMAP.md#terminal-shell-provider`
- `summary` ← `roadmap:docs/ROADMAP.md#terminal-shell-provider`
- `title` ← `roadmap:docs/ROADMAP.md#terminal-shell-provider`
</details>

---
</details>

<a id="share-provider"></a>
<details>
<summary>📝 <b>Share Provider</b>: Share content to other apps, such as a messaging app.</summary>

Planned; the exact sharing targets are still being decided.

**Related:** [Clipboard monitoring](#clipboard-monitoring), [Pluggable providers](#pluggable-providers)

<details>
<summary><b>Developer notes</b></summary>

Depends on the inter-provider payload design.
</details>

<details>
<summary>Sources: <i>share-provider</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#share-provider`
- `dev` ← `roadmap:docs/ROADMAP.md#share-provider`
- `how` ← `roadmap:docs/ROADMAP.md#share-provider`
- `related` ← `roadmap:docs/ROADMAP.md#share-provider`
- `summary` ← `roadmap:docs/ROADMAP.md#share-provider`
- `title` ← `roadmap:docs/ROADMAP.md#share-provider`
</details>

---
</details>

<a id="lyrics-provider"></a>
<details>
<summary>📝 <b>Lyrics Provider</b>: Show lyrics for the song that is playing.</summary>

Planned. Would show lyrics as a result.

**Related:** [Pluggable providers](#pluggable-providers), [Network client](#network-client)

<details>
<summary><b>Developer notes</b></summary>

Would need a media-session reader and a lyrics source.
</details>

<details>
<summary>Sources: <i>lyrics-provider</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#lyrics-provider`
- `dev` ← `roadmap:docs/ROADMAP.md#lyrics-provider`
- `how` ← `roadmap:docs/ROADMAP.md#lyrics-provider`
- `related` ← `roadmap:docs/ROADMAP.md#lyrics-provider`
- `summary` ← `roadmap:docs/ROADMAP.md#lyrics-provider`
- `title` ← `roadmap:docs/ROADMAP.md#lyrics-provider`
</details>

---
</details>

---

## Performance & Internals
<p align="center">▰▰▰▰▰▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱</p>
<p align="center">1/4 done · 1 in progress · 2 planned</p>

<a id="optional-dependency-manager"></a>
<details>
<summary>✅ <b>Optional dependency manager</b>: Install optional Python packages only when needed, with allowlist and hash checks.</summary>

Not exposed as a normal user-facing workflow yet. The backend can install allowlisted optional packages at pinned versions, report download progress, verify SHA-256, unpack into an app-managed modules directory, and make them importable.

**Related:** [Offline mode](#offline-mode), [Pluggable providers](#pluggable-providers)

<details>
<summary><b>Developer notes</b></summary>

`src/package_manager/` contains the implementation: `PackageManager` (install/remove/track), allowlist/wheel selection (`_allowlist.py`), download via shared `NetworkClient`, SHA-256 verification and storage (`_storage.py`), and a custom import finder (`_finder.py`).
</details>

<details>
<summary>Sources: <i>optional-dependency-manager</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#optional-dependency-manager`
- `dev` ← `src/package_manager/__init__.py:12`
- `how` ← `src/package_manager/__init__.py:12`
- `related` ← `roadmap:docs/ROADMAP.md#optional-dependency-manager`
- `status` ← `src/package_manager/__init__.py:12`
- `summary` ← `src/package_manager/__init__.py:12`
- `title` ← `src/package_manager/__init__.py:12`
</details>

---
</details>

<a id="lower-memory-use"></a>
<details>
<summary>🚧 <b>Lower memory use</b>: Reduce how much memory the app uses.</summary>

Ongoing work. Some improvements are already in place, but memory use is still being reduced.

**Related:** [Threaded search](#threaded-search), [Icon caching](#icon-caching), [Known Issues](#@known_issues)

<details>
<summary><b>Developer notes</b></summary>

Goals include caching and reusing `QImage`/`QPixmap`, loading constants only when needed, and tracking and freeing Qt objects as soon as they are unused.
</details>

<details>
<summary>Sources: <i>lower-memory-use</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#lower-memory-use`
- `dev` ← `roadmap:docs/ROADMAP.md#lower-memory-use`
- `how` ← `roadmap:docs/ROADMAP.md#lower-memory-use`
- `related` ← `roadmap:docs/ROADMAP.md#lower-memory-use`
- `status` ← `roadmap:docs/ROADMAP.md#lower-memory-use`
- `summary` ← `roadmap:docs/ROADMAP.md#lower-memory-use`
- `title` ← `roadmap:docs/ROADMAP.md#lower-memory-use`
</details>

---
</details>

<a id="vim-mode"></a>
<details>
<summary>📝 <b>VIM mode</b>: Edit the query and select results with VIM-style keys.</summary>

Planned. Default mode would be Insert, with a Normal mode using `h`/`l`, `j`/`k`, `w`/`b`/`$`, `a`/`i`, `dd`, and more.

**Related:** [Result navigation](#result-navigation), [Running a result](#running-a-result)

<details>
<summary><b>Developer notes</b></summary>

Would add a key-handling mode layer to the query box and results list.
</details>

<details>
<summary>Sources: <i>vim-mode</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#vim-mode`
- `dev` ← `roadmap:docs/ROADMAP.md#vim-mode`
- `how` ← `roadmap:docs/ROADMAP.md#vim-mode`
- `related` ← `roadmap:docs/ROADMAP.md#vim-mode`
- `summary` ← `roadmap:docs/ROADMAP.md#vim-mode`
- `title` ← `roadmap:docs/ROADMAP.md#vim-mode`
</details>

---
</details>

<a id="multi-command"></a>
<details>
<summary>📝 <b>Multi-command</b>: Run several commands from one query.</summary>

Planned. Like the calculator's `;`, but for actions.

**Related:** [Custom commands](#custom-commands), [Terminal mode](#terminal-mode)

<details>
<summary><b>Developer notes</b></summary>

Would extend the `;` handling to non-calculator results.
</details>

<details>
<summary>Sources: <i>multi-command</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#multi-command`
- `dev` ← `src/providers/calculator_provider/calculator_provider.py:175`
- `how` ← `src/providers/calculator_provider/calculator_provider.py:175`
- `related` ← `roadmap:docs/ROADMAP.md#multi-command`
- `status` ← `src/providers/calculator_provider/calculator_provider.py:175`
- `summary` ← `src/providers/calculator_provider/calculator_provider.py:175`
- `title` ← `src/providers/calculator_provider/calculator_provider.py:175`
</details>

---
</details>

---

## Known Issues
<p align="center">▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱</p>
<p align="center">0/0 done · 0 in progress · 0 planned</p>

These are bugs or rough edges that are still open.

<a id="@known_issues"></a>
<details>
<summary><b>Open issues</b></summary>

**Related:** [Future Ideas](#@future_ideas), [Lower memory use](#lower-memory-use)

These are bugs or rough edges that are still open.

- Widgets inside layouts do not have antialiasing, so some animations look slightly rough.
- The hotkey does not trigger when an administrator application is focused on windows.
- A scientific number cannot have a unit attached.
- A percent number cannot have a unit attached.
- A constant next to a number can be misread (for example, `1pi` becomes a wrong number).

<details>
<summary>Sources: <i>@known_issues</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#@known_issues`
- `how` ← `roadmap:docs/ROADMAP.md#@known_issues`
- `label` ← `roadmap:docs/ROADMAP.md#@known_issues`
- `related` ← `roadmap:docs/ROADMAP.md#@known_issues`
- `summary` ← `roadmap:docs/ROADMAP.md#@known_issues`
- `title` ← `roadmap:docs/ROADMAP.md#@known_issues`
</details>
</details>

---

## Future Ideas
<p align="center">▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱▱</p>
<p align="center">0/0 done · 0 in progress · 0 planned</p>

Ideas that are interesting but not committed to yet.

<a id="@future_ideas"></a>
<details>
<summary><b>Open ideas</b></summary>

**Related:** [Known Issues](#@known_issues), [Settings window](#settings-window)

Ideas that are interesting but not planned yet.

- 3D graphs in the calculator (overkill, but fun).
- A small chart for `min` and `max` results.
- A share target picker.
- Color picker for Color-Provider

<details>
<summary>Sources: <i>@future_ideas</i></summary>

- `category` ← `roadmap:docs/ROADMAP.md#@future_ideas`
- `how` ← `roadmap:docs/ROADMAP.md#@future_ideas`
- `label` ← `roadmap:docs/ROADMAP.md#@future_ideas`
- `related` ← `roadmap:docs/ROADMAP.md#@future_ideas`
- `summary` ← `roadmap:docs/ROADMAP.md#@future_ideas`
- `title` ← `roadmap:docs/ROADMAP.md#@future_ideas`
</details>
</details>

---

<p align="center"><a href="#prospero--feature-reference">Back to top</a></p>
