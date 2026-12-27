<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/fyre-project/fyre-brand/main/svg/fyre-lockup-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/fyre-project/fyre-brand/main/svg/fyre-lockup-light.svg" />
    <img alt="fyre" src="https://raw.githubusercontent.com/fyre-project/fyre-brand/main/svg/fyre-lockup-dark.svg" height="64" />
  </picture>
</p>

# View Markup Language (VML) Specification

Authoritative specification for **View Markup Language (VML)** — a case-sensitive variant of SGML, and a language of its own, for describing **live native user interface hierarchies** driven by standard web engines (such as [Crane](https://github.com/crane-casa/crane)) and standard web frameworks (Phoenix LiveView, htmx, Livewire, Rails/Hotwire, React, Svelte) using a strictly unidirectional data flow (one-way downward DOM commits and `attr()` reads; upward DOM events only).

- **Read the full specification:** [SPEC.md](./SPEC.md)
- **Companion stylesheet specification:** [View Style Sheets (VSS)](https://github.com/fyre-project/vss-spec/blob/main/SPEC.md)
- **Shared Zig mock engine:** [`fyre-project/crane-mock`](https://github.com/fyre-project/crane-mock)
- **Client specification & generator skill:** [`fyre-project/client-spec`](https://github.com/fyre-project/client-spec)

## Two-Layer Architecture

1. **Part I — VML Core (Engine / Crane Layer):** Dialect-agnostic rules for parsing VML into a live case-sensitive DOM tree, RFC 9110 `Accept: text/<dialect>+vml` content negotiation, `<head>` metadata & 4-tier lifecycle templates, PWA Service Worker / Cache API boundary, DOM events, form control truth semantics, navigation/history, accessibility, and browser-grade error recovery.
2. **Part II — Dialect Profiles (`text/<dialect>+vml`):** Native UI vocabulary, canonical `style="..."` modifier syntax, named template slots, and platform degradation rules per target UI framework.

## Registered Dialects & Reference Clients

| Dialect | Media Type | Doctype | Reference Client |
| --- | --- | --- | --- |
| **SwiftUI** (Apple OS 26 and 27) | `text/swiftui+vml` | `<!doctype swiftui+vml>` | [`fyre-project/fyre-swiftui`](https://github.com/fyre-project/fyre-swiftui) |
| **Jetpack** (Android / Compose) | `text/jetpack+vml` | `<!doctype jetpack+vml>` | [`fyre-project/fyre-jetpack`](https://github.com/fyre-project/fyre-jetpack) ([Dialect Reference](https://github.com/fyre-project/fyre-jetpack/blob/main/docs/vml-jetpack-dialect.md)) |
| **Qt Quick** (Omarchy / Desktop) | `text/qt+vml` | `<!doctype qt+vml>` | [`fyre-project/fyre-qt`](https://github.com/fyre-project/fyre-qt) |
| **GTK 4** (GNOME / Desktop) | `text/gtk+vml` | `<!doctype gtk+vml>` | [`fyre-project/fyre-gtk`](https://github.com/fyre-project/fyre-gtk) |
| **Iced** (Rust GPU Desktop) | `text/iced+vml` | `<!doctype iced+vml>` | [`fyre-project/fyre-iced`](https://github.com/fyre-project/fyre-iced) |
| **GPUI** (Rust GPU Desktop) | `text/gpui+vml` | `<!doctype gpui+vml>` | [`fyre-project/fyre-gpui`](https://github.com/fyre-project/fyre-gpui) |
| **Dear ImGui** (C++20 GPU) | `text/dear-imgui+vml` | `<!doctype dear-imgui+vml>` | [`fyre-project/fyre-dear-imgui`](https://github.com/fyre-project/fyre-dear-imgui) |
| **LVGL** (Embedded / Kiosk) | `text/lvgl+vml` | `<!doctype lvgl+vml>` | [`fyre-project/fyre-lvgl`](https://github.com/fyre-project/fyre-lvgl) |
| **Ratatui** (Rust TUI) | `text/ratatui+vml` | `<!doctype ratatui+vml>` | [`fyre-project/fyre-ratatui`](https://github.com/fyre-project/fyre-ratatui) |
| **Bubble Tea** (Go TUI) | `text/bubbletea+vml` | `<!doctype bubbletea+vml>` | [`fyre-project/fyre-bubbletea`](https://github.com/fyre-project/fyre-bubbletea) |

## Checks

`./scripts/check-grammar.py SPEC.md` checks that every example in the specification fits its grammar. It needs Python 3.8 or newer.

## Versioning

- `SPEC.md` on `main` tracks the active specification at a stable URL (`https://github.com/fyre-project/vml-spec/blob/main/SPEC.md`).
- Frozen point-in-time releases are published via git tags.
