<p align="center">
  <img src="docs/banner.gif" alt="Raabt" width="100%">
</p>

# Raabt

**A portable, fully offline bookmark vault for Windows.** Nested folders, subjects with statuses, tags and notes, browser import, scoped export to HTML / Excel / Word / PDF, scheduled backups, and instant search — in one ~10 MB executable with no installer and no account.

[![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?style=flat-square&logo=windows11&logoColor=white)](https://github.com/AhmedRoza/Raabt/releases)
[![Offline](https://img.shields.io/badge/offline-100%25-00e0ff?style=flat-square)](#privacy)
[![Go](https://img.shields.io/badge/Go-WebView2-00ADD8?style=flat-square&logo=go&logoColor=white)](#tech-stack)
[![Rust](https://img.shields.io/badge/Rust-WASM-000000?style=flat-square&logo=rust&logoColor=white)](#tech-stack)
[![Size](https://img.shields.io/badge/size-10%20MB-7c5cff?style=flat-square)](#tech-stack)
[![Version](https://img.shields.io/badge/version-v1.2.1-ff4d6d?style=flat-square)](https://github.com/AhmedRoza/Raabt/releases/latest)

---

## Why

Every link you saved to read later ends up in one of three places: a tab you never close, a bookmarks bar you never open, or a note you never find again. Raabt puts them in one shelf that opens instantly, is arranged the way you think, and works with the network switched off.

No server, no account, no sync, no telemetry. One folder on your disk, and it is yours.

## Features

### A vault arranged your way
- Folders inside folders, at any depth, with custom colors and artwork.
- Tags and a short note on every link, shown right under it.
- 41 built-in folder images, or add your own from your machine. Your images are grouped in collapsible per-day groups, newest first.
- Drag and drop to reorder anything.
- Eleven layouts to browse in: grid, list, tree, album, dense, Explorer (large icons), Mac (Finder), the pentagon view, large cards, small pills and wide strips.
- Right-click any item for the same menu as its three dots. Drag an item onto the up arrow to move it up one level.
- A home button next to the back and forward arrows (also `Alt + Home`) jumps to the first screen.
- Folders you open often appear as "most opened" cards at the top of each vault.
- Long lists load 200 items at a time and keep loading as you scroll.
- Full dark theme and a light theme, plus custom accent colors that are kept for both. In dark mode site logos are replaced by letters (a setting brings the logos back).
- Pick from the bundled fonts or use the ones already installed on your PC.

### Your own vaults
- Create extra vaults that behave exactly like the main one: folders, drag and drop, search, trash, their own statuses, and their own backup.
- The main vault is called "Vault 1" and can be renamed. A vault bar with a lock icon shows every vault, with a "new vault" button, in the main vault and inside each of your vaults.
- Dragging between vaults asks whether to move or copy, and can be undone.

### The bag
- Collect items from anywhere into the bag in the side panel: drag them in, press `Ctrl + Shift + B`, or use "put in bag" in the menu.
- Then move them here, copy them here, or empty the bag.

### Subjects
- Each subject (a course, a term, a project) is a section of its own with folders and links inside.
- Statuses out of the box — *to enroll*, *enrolled*, *finished* — and you can rename them, add new ones, or delete them.
- Any folder or link from the vault can be dropped into a subject.
- Subjects can be grouped under materials sections: add, rename or delete a section, and drag a subject onto one. Subjects without a section appear under "No section", and deleting a section never deletes its subjects.
- Every materials section has its own backup from its menu, named after the section, date and time.

### Instant search
- `Ctrl + K` or `Ctrl + F` from anywhere, searching the current section or every section.
- Filter by subject or tag, and open a result straight away.
- A tag button searches in tags only, with suggestions and counts as you type.
- The search box pulses as you type (switched off by reduced motion).

### Import from browsers
- Import the bookmarks file from Chrome, Firefox, Brave, Edge and others.
- Raabt asks whether this is a new import or an overwrite of an earlier import from the same browser, confirms before running, and can undo it afterwards.
- An overwrite keeps your edits: names, images, tags and notes.
- A mobile-app import mode reads the same HTML bookmarks file.
- Drop a folder from Explorer onto the window to import its subfolders and `.url` files as folders and links, after a confirmation.

### Export and backup
- Export to HTML that opens in any browser, plus Excel, Word and PDF.
- Export the whole vault or only the folders and links you select.
- PDF saves straight to disk without a print dialog, with a collapsible folder tree and clickable link names.
- Every section has its own backup schedule — manual, on every launch, daily, weekly, monthly, a custom interval, or off — its own destination, and its own file.
- Backups are browser-importable HTML bookmark files named after the section, date and time, and they can be restored from inside Raabt with full detail.
- One encrypted backup per section, protected by a password you choose.
- A single backup file that contains every section, restorable on its own.
- A full-program backup that also carries your settings, plus a restore button next to it.
- Nothing overwrites an older backup, and a backup is only written when something actually changed.

### Small things that matter
- Check for links that no longer open, for one folder or the whole vault.
- Open every link in a folder in one click.
- Start with Windows, tray icon, and a global hotkey (`Ctrl + Alt + R` by default) — all off until you enable them yourself in Settings.
- A PIN lock if you want the vault to yourself.
- A statistics strip on the home screen: links, folders and sections, with a per-section breakdown, plus a donut of links per vault, top sites, a 14-day activity chart and a subject-status donut. It refreshes by itself while open.
- Choose how links open: the default browser, or ask every time (a folder's own browser choice still wins).
- Click the logo for the About window.
- Reduce-motion support, and a switch in Settings to turn the animated wordmark off.

## Screenshots

<p align="center">
  <img src="docs/screenshots/01-vault.png" alt="The vault" width="100%"><br>
  <b>The vault</b><br>
  <sub>Nested folders with colors and artwork, a vault bar, tags and notes on every link.</sub>
</p>

<table>
  <tr>
    <td width="50%" align="center" valign="top">
      <img src="docs/screenshots/02-search.png" alt="Instant search" width="100%"><br>
      <b>Instant search</b><br>
      <sub>Search the current section or every section, with subject and tag filters.</sub>
    </td>
    <td width="50%" align="center" valign="top">
      <img src="docs/screenshots/09-bag.png" alt="The bag" width="100%"><br>
      <b>The bag</b><br>
      <sub>Collect items from anywhere, then move or copy them in one step.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <img src="docs/screenshots/03-subjects.png" alt="Materials sections" width="100%"><br>
      <b>Materials sections</b><br>
      <sub>Group subjects into sections, each subject with its own status.</sub>
    </td>
    <td width="50%" align="center" valign="top">
      <img src="docs/screenshots/07-statuses.png" alt="Editable statuses" width="100%"><br>
      <b>Editable statuses</b><br>
      <sub>Rename, add or remove the statuses your subjects use.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <img src="docs/screenshots/04-import.png" alt="Browser import" width="100%"><br>
      <b>Browser import</b><br>
      <sub>Import a bookmarks file as new, or overwrite an earlier import safely.</sub>
    </td>
    <td width="50%" align="center" valign="top">
      <img src="docs/screenshots/05-images.png" alt="Folder images" width="100%"><br>
      <b>Folder images</b><br>
      <sub>Your own pictures, grouped by day, next to the built-in set.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <img src="docs/screenshots/06-backup.png" alt="Backups" width="100%"><br>
      <b>Backups</b><br>
      <sub>A schedule, a destination and a restore button for every section.</sub>
    </td>
    <td width="50%" align="center" valign="top">
      <img src="docs/screenshots/08-stats.png" alt="Statistics" width="100%"><br>
      <b>Statistics</b><br>
      <sub>Links per vault, top sites, recent activity and subject status.</sub>
    </td>
  </tr>
</table>

## Run it

1. Download `Raabt.zip` from the [Releases](https://github.com/AhmedRoza/Raabt/releases) page and unzip it anywhere.
2. Run `raabt.exe`. There is no installer.
3. Raabt needs the **Microsoft Edge WebView2 Runtime**. It is already present on current Windows 10 and 11; if it is missing, the installer is available from Microsoft free of charge.

**Updating:** close the app, copy the `Raabt-data` folder somewhere safe, and replace `raabt.exe`. Do not delete `Raabt-data` — that is where everything lives.

**Moving it:** the whole program is one folder. Copy it to a USB stick and it keeps working; your data travels with it.

## Tech stack

| Part | What it is |
|---|---|
| Interface | HTML / CSS / JS in a single file, no external libraries |
| Engine | Rust compiled to WebAssembly (`src/`) — model, backups, Netscape import, export |
| Shell | Go + WebView2 (`shell/`) — window, files, global hotkey, start with Windows, tray |
| Images and fonts | Embedded in the executable, so the program stays a single portable file |

### Build from source

```bash
# 1) Engine (Rust -> WASM). Requires rustup and the wasm target.
rustup target add wasm32-unknown-unknown
cargo build --release --target wasm32-unknown-unknown
cp target/wasm32-unknown-unknown/release/raabt.wasm shell/raabt.wasm

# 2) Shell (Go -> exe). Requires Go 1.22+.
bash package.sh
```

The built `raabt.wasm` is committed, so if you are not changing the Rust engine you only need Go.

## Privacy

- **Fully offline.** No server, no account, no analytics, no tracking. The app runs with the network disabled.
- All data lives in a single `Raabt-data` folder next to the executable, under your control.
- The link checker is the only feature that touches the network, and only when you press it.

## Fonts

Raabt bundles open-licensed fonts — Cairo, Tajawal, Almarai, Amiri, IBM Plex Sans Arabic, Readex Pro, El Messiri, Playpen Sans Arabic, Inter, Poppins, Space Grotesk, JetBrains Mono, Playfair Display — with their licenses in [`LICENSES/`](LICENSES/).

## License

All rights reserved. The source is published for reading and review; no license is granted for reuse or redistribution without permission. See [LICENSE](LICENSE) for details.
