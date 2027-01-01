# View Markup Language (VML) Specification

**Version:** 2.2.0  
**Status:** Authoritative Specification (supersedes VML 2.0 Draft & VML 1.0 of 2025-09-05)  
**Media Types:** `text/<dialect>+vml` (`text/swiftui+vml`, `text/jetpack+vml`, `text/qt+vml`, `text/gtk+vml`, `text/iced+vml`, `text/gpui+vml`, `text/dear-imgui+vml`, `text/lvgl+vml`, `text/ratatui+vml`, `text/bubbletea+vml`)  
**Namespace URI:** `https://fyre.dev/vml`  
**Companion Specifications:** [View Style Sheets (VSS) 1.2.0](https://github.com/fyre-project/vss-spec/blob/main/SPEC.md) · [Fyre Native Client Specification v2.0.0](https://github.com/fyre-project/client-spec/blob/main/SPEC.md)

---

## Abstract

View Markup Language (VML) is a case-sensitive variant of SGML for describing **live native user interface hierarchies** (SwiftUI on Apple platforms, Jetpack Compose on Android, Qt Quick, GTK 4, Iced, GPUI, Dear ImGui, LVGL, Ratatui, Bubble Tea, and future native toolkits) driven by standard web engines (such as [Crane](https://github.com/crane-casa/crane)) and standard web frameworks (Phoenix LiveView, htmx, Livewire, Rails/Hotwire, React, Svelte) using a **strictly unidirectional data flow** (one-way downward DOM commits and `attr()` reads; upward DOM events only).

VML is a language of its own. This document has all of its syntax rules (Sections 2.2, 3 and 9), and the rules of no other markup language apply.

Unlike VML 1.0 — which modeled VML as a static, snapshot-only serialization of SwiftUI — **VML** splits the specification into two clean layers:

1. **Part I — VML Core (Engine / Crane Layer):** Dialect-agnostic rules for parsing VML into a live, scriptable DOM tree, HTTP content negotiation, `<head>` metadata and lifecycle templates, PWA Service Worker / Cache API integration, DOM events, form control truth semantics, navigation/history, accessibility, and browser-grade error recovery.
2. **Part II — SwiftUI Dialect Profile (`text/swiftui+vml`):** The SwiftUI-specific view catalog (covering Apple OS 26 and 27 across iOS, iPadOS, macOS, tvOS, watchOS, and visionOS), the canonical `style="..."` modifier grammar, template slots, context-specific modifiers, and platform/OS degradation rules.

---

## Table of Contents

- [Summary of Changes](#summary-of-changes)
- **Part I — VML Core (Dialect-Agnostic Engine Specification)**
  - [1. Architecture & Layering](#1-architecture--layering)
  - [2. Conformance & Security](#2-conformance--security)
  - [3. Document Structure & Lexical Rules](#3-document-structure--lexical-rules)
  - [4. HTTP Content Negotiation & Live Environment Sync](#4-http-content-negotiation--live-environment-sync)
  - [5. Head Section, Lifecycle Templates & PWA Architecture](#5-head-section-lifecycle-templates--pwa-architecture)
  - [6. Live DOM, Scripting, Controls & Events](#6-live-dom-scripting-controls--events)
  - [7. Navigation, History, Modals & Multi-Window](#7-navigation-history-modals--multi-window)
  - [8. Accessibility, Focus & Layout Geometry Backchannel](#8-accessibility-focus--layout-geometry-backchannel)
  - [9. VML Core Document Grammar (EBNF)](#9-vml-core-document-grammar-ebnf)
- **Part II — SwiftUI Dialect Profile (`text/swiftui+vml`)**
  - [10. Elements, Attributes & Value Types](#10-elements-attributes--value-types)
  - [11. The `style` Attribute & Modifier Grammar](#11-the-style-attribute--modifier-grammar)
  - [12. Templates & Named Slots](#12-templates--named-slots)
  - [13. SwiftUI View & Modifier Catalog (OS 26 and 27)](#13-swiftui-view--modifier-catalog-os-26-and-27)
  - [14. What a Platform Does Not Have](#14-what-a-platform-does-not-have)
  - [15. Custom Extensions & Error Recovery](#15-custom-extensions--error-recovery)
  - [16. Complete Examples](#16-complete-examples)
- [Appendix A: Companion Dialect Profile — Jetpack (`text/jetpack+vml`)](#appendix-a-companion-dialect-profile--jetpack-textjetpackvml)
- [Appendix B: Current `FyreSwiftUI` Conformance Matrix](#appendix-b-current-fyreswiftui-conformance-matrix)

---

## Summary of Changes

### From VML 2.1.0 to 2.2.0

1. **Other websites** open in the browser of the system. An app shows only its own sites (§7.1).
2. **The object `fyre`:** With it, scripts of the app's own sites call the app and use the device (§6.4).
3. **Events:** A table says which events each control sends. A sheet, an alert and a search send `dismiss` when they close, never `close`. A button sends `click`, never `activate` (§6.2).
4. **Raw text:** The content of `<style>` and `<script>` needs no escaping (§2.2).
5. **`attr()`:** Without a type, a number, `true` and `false` stay what they are, and only other values become a text. The type `url` is gone (§11.3).
6. **Styles:** A line break no longer separates two modifiers in a `style` attribute. Modifiers that only exist for one type of element run first, with and without a stylesheet on the page (§11.1, §11.2).
7. **Booleans and addresses:** An unknown value of a boolean attribute counts as false or as the default (§3.4). Addresses are resolved first and checked afterwards, so `../logo.png` works (§2.3).
8. **The client profile** goes only to the app's own sites. A server whose answer depends on it sends `Vary: Accept` (§4.2).
9. **The grammars** are complete, and all examples of this document are checked against them (§9, §11.4).
10. **What a platform does not have** is unknown there, and nothing stands in for it. A page asks with `@supports` (§14).
11. **Forms:** `<WebForm>` sends the values of its controls, as a form in a browser does (§6.5).
12. **Dates** without a time zone are meant in the time zone of the user, and a control gives them to the page like that (§6.2).
13. **A page is shown** whatever its HTTP status is. The `error` template is for an error status without a page, and for an HTML page (§5.3).
14. **Leaving a page:** A page can ask with `beforeunload` before the user leaves it. The app asks in its own words, and only if the page goes off the screen (§7.4).
15. **Files:** If a server answers with a file, the user gets it, and the page stays (§7.5).
16. **Syntax:** VML is a variant of SGML and has rules of its own, all of them in this document (§2.2, §9). An attribute needs no value: `<Toggle isOn>` means the same as `isOn="true"` (§3.4). The name of an element can have letters of every language, and the name of an attribute every sign that does not end it, such as `@` (§3.2).
17. **Form controls** stand on one base, also those of an app. The attribute with the value is the one of the toolkit, such as `isOn` of a `<Toggle>`, and `value` is an alias of it. A `<Toggle>` sends `true`, and a control with a JSON value can send a field for each member (§6.2, §6.5).
18. **An attribute holds data, and no code of a dialect:** `alignment="leading"` and not `.leading`, `colors="red,blue"` and not `[.red, .blue]`, `min="0" max="1"` and not `in="0...1"`. A page writes the parts of a value as attributes of their own, or as JSON (§10.2). `attr()` has no type `*` any more (§11.3).

### From VML 1.0 to 2.1.0

| Area | VML 1.0 | VML 2.1.0 |
|---|---|---|
| **Scope & Architecture** | Static-only SwiftUI serialization (§1.3 excluded scripts, events, state). | Two-layer live-DOM specification: **Part I (VML Core for Crane)** + **Part II (Dialect Profile)** supporting live JS frameworks and PWAs. |
| **Media Type (§3.2)** | `application/swiftui+vml; target=ios\|macos\|visionos` | `text/<dialect>+vml` (RFC 6839 `+vml`, legacy alias `application/<dialect>+vml` accepted) with **19 canonical `target` tokens** and full RFC 9110 environment parameters (`color-scheme` always resolved `light` or `dark`). |
| **Document Grammar (§3, §9)** | Contradicted itself on the syntax; used proprietary `<Style url="..."/>` and forbade `<script>`, `<link>`, `<meta>`. | Strict element and attribute rules + single safe subset-free `<!doctype ...>` preamble; **9 exact lowercase reserved envelope tags** (`vml`, `head`, `body`, `title`, `meta`, `link`, `script`, `style`, `template`) matched case-sensitively (`std.mem.eql`); drops `<Style>` in favor of `<link rel="stylesheet">` / `<style>`. |
| **Lifecycle & Offline (§5)** | Listed 4 template names with no cold-start, override, PWA, or offline button rules. | Formal **4-tier cascade** (Live `<head>` → Persisted `<head>` → App-Bundled → Built-in) with strict canonical-origin (`scheme://host[:port]`) partitioning for Tiers 1 & 2, PWA Service Worker boundary, `presentation="automatic\|overlay\|replace"`, local `<Button action="retry\|reload\|back">`, and `<Text context="errorMessage\|statusCode\|failedURL">`. |
| **Modifier Separators (§11.1)** | Contradicted itself (`;` in §6.2/§13.2 vs. `,` in §7.7/§10/§14). Rejected harmless spaces. | Canonical **dot-chaining** (`.font(.title).bold()`) or **semicolons** (`font(.title); bold()`). Top-level commas `,` are non-conforming. Whitespace around punctuation is permissive. |
| **Data Flow, `attr()` & Slots (§6, §11, §12)** | Only `attr(...)` and `:slotName`. | **Data flows in one direction:** one-way downward DOM reads via `attr(name [type(<type>)][, fallback])` (8 unified types shared with VSS 1.1) and named template slots (`:slotName`); upward **DOM events only** (`input`, `change`, `click`, `dismiss`, `submit`). Two-way client-side data binding is **removed and FORBIDDEN**. |
| **Unknown Elements (§15.2)** | Contradicted itself (`Group` + modifiers in §12.3.1 vs. `skip` in Appendix B.1). | Single rule: log warning (`FYRE-TAG-001` / `FYRE-TAG-002`), render children transparently inside a `Group` without distributing parent modifiers across unrelated children; split missing-slot (`FYRE-TAG-003`) from reserved-tag collision (`FYRE-TAG-004`). |
| **SwiftUI Catalog (§13, §14)** | Pre-iOS 18 (deprecated `.tabItem`, missing Liquid Glass, `<TabSection>`, rich `TextEditor`, spatial views, declarative animations). | Updated through Apple OS 26 with explicit multi-platform degradation rules across all 6 Apple device targets. |
| **Accessibility & Navigation (§7, §8)** | Accessibility punted to Appendix D; navigation only supported static inline destinations. | Standard WAI-ARIA mapping (14 standard attributes; no non-standard roles/attributes), focus sync, URL-driven navigation/history, presentation hints, deep links, and multi-window `window.open`. |

### Key Changes from VML 2.0 Draft to VML 2.1.0

1. **Strict Unidirectional Data Flow:** Removed all two-way client-side binding syntax (`$`-prefixed bindings), optimistic client-side attribute writebacks, and synthetic attribute-change auto-writebacks. Standardized downward `attr(...)` one-way reads and upward standard DOM events (`input`, `change`, `click`, `dismiss`, `submit`) with monotonic `edit_revision` reconciliation.
2. **Exact 9 Reserved Envelope Tags:** Locked `vml`, `head`, `body`, `title`, `meta`, `link`, `script`, `style`, `template` as exact case-sensitive matches only (`std.mem.eql`), ensuring PascalCase `<Link>` and `<Title>` remain valid dialect elements; split `FYRE-TAG-003` (missing `:slot`) from `FYRE-TAG-004` (reserved envelope tag collision).
3. **Unified `target`, `attr()`, Boolean, and WAI-ARIA Contracts:** Aligned the 19 canonical `target` tokens, the canonical `attr()` types, strict presence vs. explicit boolean semantics, standard WAI-ARIA attributes, valid `<AsyncImage>` slot syntax, and canonical-origin partitioning for lifecycle templates across `vml-spec`, `vss-spec`, and `client-spec`.

---

# Part I — VML Core (Dialect-Agnostic Engine Specification)

Part I defines everything a pluggable VML parser and runtime inside a browser engine (such as Crane) MUST implement, independent of whether the native renderer is SwiftUI, Jetpack Compose, or another UI toolkit.

---

## 1. Architecture & Layering

### 1.1 Separation of Concerns

VML operates across three strictly separated layers:

```text
Server / Web Framework (Phoenix LiveView, htmx, Livewire, Hotwire, React, Svelte)
        │  HTTP (Accept: text/<dialect>+vml; ...) + WebSocket / SSE / Fetch
        ▼
Browser Engine (Crane — Part I: VML Core)
  • Pluggable VML parser → live, case-sensitive DOM tree
  • JavaScript execution (<script>, ES modules, DOM APIs, custom events)
  • Networking, cookies, auth, Service Workers, Cache API, IndexedDB (PWA)
  • Emits atomic render commits + navigation/dialog/connection events
        │  Native Bridge / Render Commits + Input & Layout Backchannel
        ▼
Native Client Renderer (Part II: SwiftUI / Jetpack Compose Dialect)
  • Mirrors DOM into real native views & modifiers
  • Pre-boot / uncached <head> lifecycle template shell
  • Native controls, accessibility tree, geometry backchannel, platform services
```

### 1.2 Core Design Principles

1. **No Invented Engine Paths:** Scripting, networking, cookies, Service Workers, caching, history traversal, `navigator.onLine`, `matchMedia`, and DOM events MUST flow through standard web-engine mechanisms. VML replaces **HTML/CSS rendering**, not the web platform.
2. **Exact Case Preservation:** Names are case-sensitive. A VML DOM MUST preserve exact case for every element tag name (`<VStack>`, `<NavigationStack>`, `<LazyColumn>`) and attribute name (`systemName`, `isOn`, `cornerRadius`).
3. **Engine-Neutral Core, Dialect-Specific Vocabulary:** Crane's VML parser MUST NOT hardcode SwiftUI or Compose tag lists. It parses any element that fits the grammar (Section 9), distinguishes the **9 exact lowercase reserved envelope tags** (`vml`, `head`, `body`, `title`, `meta`, `link`, `script`, `style`, `template`) via exact case-sensitive byte equality (`std.mem.eql`, NEVER case-insensitive — so PascalCase dialect elements like `<Link>` and `<Title>` remain valid), extracts `<head>` metadata and lifecycle templates, and delegates all dialect view/modifier semantics to the native renderer.
4. **Strict Unidirectional Data Flow (JavaScript / DOM as Single Source of Truth):** State flows **downward** exclusively from engine/DOM `RenderCommit`s and one-way `attr(...)` reads; user interactions flow **upward** exclusively via standard DOM events (`input`, `change`, `click`, `dismiss`, `submit`). **Two-way client-side data binding is FORBIDDEN in all Fyre client runtimes.** Native clients MAY maintain transient editing buffers (such as IME composition or cursor position) while reconciling deterministically against authoritative DOM commits using monotonic `edit_revision` numbers.
5. **Browser-Grade Resiliency:** A malformed modifier, unknown tag, invalid numeric attribute, or unsupported OS feature MUST NEVER crash the native application. Clients MUST degrade gracefully and emit structured diagnostics.

---

## 2. Conformance & Security

### 2.1 Conformance Keywords

The key words `MUST`, `MUST NOT`, `REQUIRED`, `SHOULD`, `SHOULD NOT`, and `MAY` in this document are to be interpreted as described in RFC 2119.

### 2.2 Document Conformance

A conforming full VML document:

- MUST be UTF-8 encoded.
- SHOULD begin with a doctype (`<!doctype swiftui+vml>`, `<!doctype jetpack+vml>` or `<!doctype vml>`).
- MUST have a single root `<vml>` element containing an optional `<head>` followed by `<body>` (Section 3.1).
- MUST follow the grammar in Section 9. In short:
  - Every element has an end tag with the same name, or closes itself (`<Spacer/>`), and elements do not overlap.
  - The value of an attribute is always in quotes (`"..."` or `'...'`). An attribute can also have no value (`<TextField required/>`, Section 3.4).
  - In text and in values, `&` and `<` are written as entities (Section 3.3).
  - The content of `<style>` and `<script>` is raw text. It ends at its own end tag, which is `</style` or `</script` followed by white space or `>`. Nothing else in it is markup, so `a < b && c` and `&:hover` need no escaping, and `&lt;` stays as it is. If a CDATA section encloses the whole content, apart from white space around it, its markers are left out. The white space stays.
- MUST NOT contain DTD internal/external subsets (`[...]`, `SYSTEM`, `PUBLIC`), `<!ENTITY>`, `<!ATTLIST>`, `<!ELEMENT>`, or `<!NOTATION>` declarations.

**Fragment Conformance:** Incremental server updates (e.g., LiveView diffs, htmx swaps, Turbo Streams, client-side `innerHTML` / `DOMParser` fragments) MAY omit `<!doctype ...>`, `<vml>`, `<head>`, and `<body>` and provide a bare view element tree (e.g., `<VStack>...</VStack>`). A parser reads every page without `<vml>` as such a part: it is the content of `<body>`.

### 2.3 Parser Security Requirements

VML parsers MUST enforce the following security invariants before or during parsing:

1. **No Entity Attacks:** Parsers MUST reject all DTD subsets (`[`), external DTD identifiers (`SYSTEM`, `PUBLIC`), and markup declarations (`<!ENTITY`, `<!ATTLIST`, `<!ELEMENT`, `<!NOTATION`). Only the five predefined entities (`&amp;`, `&lt;`, `&gt;`, `&quot;`, `&apos;` plus `&#39;`) and valid numeric character references (`&#...;`, `&#x...;`) MAY be expanded.
2. **Doctype:** Parsers MUST accept one doctype before the root element, as `DoctypeDecl` in Section 9 defines it, in upper or lower case. Every other one, such as `<!doctype html>`, a second one, and one with more text in it are errors.
3. **Bounded Recursion & Budgets:** Parsers, serializers, and renderers MUST traverse DOM trees iteratively (never risking stack overflow on deeply nested trees) and enforce bounded nesting depth and AST budgets on expression parsing.
4. **Addresses:** Clients and engines MUST parse the address with the [WHATWG URL algorithm](https://url.spec.whatwg.org/), relative to the document or the stylesheet that it is written in, and check the result, not the text. So `../logo.png` and `//cdn.example/a.png` are ordinary addresses. [Section 5.3 of the client specification](https://github.com/fyre-project/client-spec/blob/main/SPEC.md#53-safeattributes-sanitization-contract) lists the schemes that each kind of address allows. `file:`, `javascript:`, `vbscript:`, `intent:` and `data:text/html` are never allowed.

### 2.4 Client Conformance

A conforming VML client:

- MUST preserve exact tag and attribute casing in its mirrored node store.
- MUST recognize the `<vml>` / `<head>` / `<body>` envelope while remaining compatible with bare root VML fragments.
- MUST extract `<head>` lifecycle templates and metadata without rendering `<head>` inline.
- MUST implement its declared dialect's core views, modifier grammar, slot resolution, and graceful degradation rules.
- MUST isolate runtime errors per node/modifier and emit structured diagnostics rather than crashing.

---

## 3. Document Structure & Lexical Rules

### 3.1 Full Document Envelope

```vml
<!doctype swiftui+vml>
<vml>
  <head>
    <title>Dashboard</title>
    <meta name="viewport" content="width=device-width, initial-scale=1"/>
    <link rel="manifest" href="/manifest.webmanifest"/>
    <link rel="preload" href="/profile" as="document"/>
    <link rel="stylesheet" type="text/swiftui+vss" href="/styles/app.vss"/>
    <style type="text/vss">
      @font-face {
        font-family: "BrandDisplay";
        src: url("/fonts/BrandDisplay.ttf");
        font-weight: bold;
        font-style: normal;
        font-display: swap;
      }
    </style>

    <!-- Optional lifecycle templates (Section 5) -->
    <VStack template="launch" presentation="replace" spacing="16">
      <Image systemName="flame.fill" style="font(.largeTitle).foregroundStyle(.orange)"/>
      <Text style="font(.headline)">Starting Up</Text>
    </VStack>

    <script type="module" src="/assets/app.js"></script>
  </head>
  <body>
    <NavigationStack>
      <VStack spacing="16" style="padding(24)">
        <Text style='font(.custom("BrandDisplay", size: 28))'>Dashboard</Text>
      </VStack>
    </NavigationStack>
  </body>
</vml>
```

**Several Elements at the Top:** Several elements at the top of `<body>` stand one below the other, in SwiftUI as in a `VStack`, in Jetpack as in a `Column`, wherever the page opens. The `style` of `<body>` applies to all of them together. What shows nothing, such as `<style>`, `<script>`, `<template>` and everything with `hidden`, does not count.

### 3.2 Element & Attribute Naming

- **Namespace:** Elements created in a VML document belong to the VML namespace `https://fyre.dev/vml` (`document.createElementNS("https://fyre.dev/vml", tagName)`).
- **Case sensitivity:** `<Text>` and `<text>` are distinct element names; `systemName` and `systemname` are distinct attribute names.
- **Signs in names:** The name of an element has letters of every language, digits, `_`, `:`, `.` and `-` and begins with a letter, `_` or `:`, while the name of an attribute can have every sign but white space, control characters, `"`, `'`, `<`, `>`, `/` and `=`, so `@click`, `#item`, `:key` and `[title]` are names of attributes (Section 9).
- **Reserved Core Envelope Elements (9 exact lowercase tags ONLY):** `vml`, `head`, `body`, `title`, `meta`, `link`, `script`, `style`, `template`.
  - Envelope tag detection MUST use **exact case-sensitive equality** (`std.mem.eql`, NEVER ASCII case-insensitive comparison).
  - PascalCase dialect elements such as `<Link>`, `<Title>`, `<Template>`, `<Style>`, `<Body>`, `<Head>`, `<Meta>`, `<Script>`, and `<Vml>` are valid dialect elements and MUST NOT be rejected as reserved envelope tags.
  - Attempting to register any of the 9 exact lowercase reserved tags as a dialect Custom Element MUST be rejected (`FYRE-TAG-004`).
- **Dialect Elements:** Defined by the dialect profile (e.g., PascalCase SwiftUI types in Part II).
- **`<WebForm>`** (Section 6.5) comes from no toolkit, so it has the same name in every dialect.

### 3.3 Entity Encoding & Whitespace

- Required escapes in attribute values and text content: `&` → `&amp;`, `<` → `&lt;`, `>` → `&gt;`, `"` → `&quot;` (inside double-quoted attributes), `'` → `&#39;` or `&apos;` (inside single-quoted attributes).
- White space in text content is space, tab, line feed and carriage return. Every other character is drawn as it is, the non-breaking space (`&#160;`) included.
- Clients MUST draw text directly inside any element without the white space at its start and end, and each run of white space in between as one space. Text that is only white space draws nothing.
- Inside `<Text>`, text next to an inline element (`<Text>`, `<Link>`, `<Image>`) keeps one space on that side if it has white space there. A nested `<Text>` or `<Link>` keeps one space at its own start and end, unless the white space there contains a line break. White space between two inline elements is one space, or nothing if it contains a line break.
- Attribute values that hold text, such as `verbatim` on `<Text>` and `text` on `<TextField>` and `<TextEditor>`, and text that a user has edited keep every space and line break. Only a text field with one line has no line breaks (Section 6.5).
- Attribute values are NOT whitespace-normalized except where individual numeric/enum parsers explicitly trim leading/trailing ASCII whitespace.

### 3.4 Boolean Attribute Semantics

Because native toolkits distinguish presence flags from explicit boolean properties (e.g., `showsIndicators` defaults to `true` in SwiftUI), VML defines two strict boolean attribute categories. In both, an attribute without a value means `true`, and a script reads an empty text from it:

```vml
<WebForm>
  <TextField name="email" required/>
  <Toggle name="news" isOn>Send me the news</Toggle>
</WebForm>
```

1. **Presence Booleans** (e.g., `disabled`, `hidden`, `checked`, `required`, `readonly`, `multiple`, `novalidate`, `formnovalidate`, plus dialect flags such as `autofocus`, `decorative`, `rich`, `primaryAction`):
   - Absent or explicitly `"false"` or `"0"` → `false`.
   - Present without a value or with `""`, `"true"`, `"1"`, or matching attribute name (e.g., `disabled="disabled"`) → `true`.
   - Any other unrecognized value emits `FYRE-ATTR-001` and falls back to `false`. The engine reports it if the attribute holds the value of a control ([client-spec, Section 3.4](https://github.com/fyre-project/client-spec/blob/main/SPEC.md#34-normative-dialectmanifest-schema-c-abi--fyre_wire_v2-binary-format)), and the client reports all others. For selectors, the engine reads the value in the same way.
   - **`hidden`:** The element is not on the screen and takes no space, and neither does anything inside it. Assistive technology does not find it. It stays in the document: scripts can still read and change it, styles see everything but its value ([VSS, Section 8.3](https://github.com/fyre-project/vss-spec/blob/main/SPEC.md#83-attr-dom-attribute-substitution-vss-core)), its fields still belong to their form, and an event that names a row by its number counts it. When it is shown again, its view starts anew. A hidden `<TableColumn>` hides its cells, too.
2. **Explicit-Value Booleans** (e.g., `isOn`, `isPresented`, `isExpanded`, `animate`, `showsIndicators`, `aria-hidden`, `aria-disabled`, `aria-selected`, `aria-expanded`):
   - Present without a value or with `""`, `"true"` or `"1"` → `true`; `"false"` or `"0"` → `false`. Only for an `aria-` attribute, `""` means the default, as WAI-ARIA says.
   - Absent attribute uses the element's documented default; any other value emits `FYRE-ATTR-001` and falls back to the default. The engine or the client reports it, as above.
   - A dialect whose platform writes `True` and `False`, such as WinUI 3, accepts these, too.
   - Frameworks and serializers MUST emit explicit `"true"` or `"false"` when overriding the view's default value (e.g., `setAttribute("showsIndicators", "false")` rather than removing the attribute).

---

## 4. HTTP Content Negotiation & Live Environment Sync

### 4.1 Media Types (RFC 6838 / RFC 6839 / RFC 9110)

VML uses the RFC 6839 `+vml` structured syntax suffix under the `text/` top-level type for human-readable declarative markup:

- **Request `Accept` header (SwiftUI):** `text/swiftui+vml; target=...; ...`
- **Request `Accept` header (Jetpack):** `text/jetpack+vml; target=...; ...`
- **Response `Content-Type` header:** `text/swiftui+vml; charset=utf-8` (or `text/jetpack+vml; charset=utf-8`)
- **Legacy compatibility:** Servers and parsers SHOULD accept `application/swiftui+vml` (from VML 1.0) as an alias for `text/swiftui+vml`.

### 4.2 The Client Profile

A client describes the device, the window and the settings of its user with parameters in the `Accept` header, so that a server can answer with a page that fits. Values with other characters than those of a token MUST be quoted, as RFC 9110 §5.6.4 says (`tz="America/New_York"`). A client leaves out what its platform does not have.

| Parameter | Values | Can change |
|---|---|---|
| **Device** | | |
| `target` | `ios`, `ipados`, `macos`, `tvos`, `watchos`, `visionos`, `android`, `android-tv`, `wear-os`, `android-xr`, `linux`, `omarchy`, `windows`, `kiosk`, `automotive`, `watch`, `embedded`, `desktop-sim`, `terminal`. Servers MAY also accept the old names `androidtv`, `wearos` and `androidxr`. Clients MUST NOT send them. | No |
| `os` | The version, `<major>.<minor>` (`26.0`, `6.12`) | No |
| `input` | What the user mostly works with: `touch`, `pointer`, `focus`, `crown`, `gaze`, `keyboard` | Yes |
| `spatial` | `window`, `volume`, `immersive`. Only on spatial devices. | Yes |
| **Window** | | |
| `orientation` | `portrait`, `landscape` | Yes |
| `h-size`, `v-size` | `compact`, `regular` | Yes |
| `scale` | Pixels for each point, a positive decimal number (`2`) | Yes |
| `gamut` | `srgb`, `p3`, `rec2020`, as the screen of the window has it | Yes |
| **Appearance and accessibility** | | |
| `color-scheme` | `light`, `dark`. The one that the user has chosen, in the system or in the app, never `system`. What a page asks for, as with `preferredColorScheme`, does not count. | Yes |
| `contrast` | `standard`, `increased` | Yes |
| `reduced-motion`, `reduced-transparency`, `bold-text` | `true`, `false` | Yes |
| `dynamic-type` | `xSmall`, `small`, `medium`, `large`, `xLarge`, `xxLarge`, `xxxLarge`, `accessibility1` to `accessibility5`. A system that has a factor instead sends the name that comes closest: 0.82, 0.88, 0.94, 1, 1.12, 1.24, 1.35, 1.65, 1.94, 2.35, 2.76 and 3.12 | Yes |
| **Language and region** | | |
| `locale` | A BCP 47 tag (`en-US`, `ar-SA`) | Yes |
| `dir` | `ltr`, `rtl` | Yes |
| `tz` | An IANA time zone, quoted | Yes |
| `calendar` | A BCP 47 calendar (`gregorian`, `japanese`) | Yes |
| `measure` | `metric`, `us`, `uk` | Yes |
| `hour-cycle` | `h12`, `h23` | Yes |
| **Desktops with a window manager** | | |
| `compositor` | `hyprland`, `kwin`, `mutter`, `sway`, `quartz`, `dwm`, `x11` | No |
| `theme` | The theme of the desktop, in lower case (`tokyo-night`, `catppuccin`) | Yes |
| `tiling` | `true` if a window manager arranges the windows, `false` if not | Yes |
| **Terminals** | | |
| `cols`, `rows` | The size of the terminal in characters, positive integers | Yes |
| `color-depth` | `truecolor`, `256`, `ansi16`, `mono` | Yes |
| `unicode` | `true` if box drawing and Braille characters can be shown, `false` if not | Yes |
| `mouse` | `true` if the terminal reports the mouse, `false` if not | Yes |

```http
Accept: text/swiftui+vml; target=visionos; os=26.0; input=gaze; spatial=window; orientation=landscape; h-size=regular; v-size=regular; scale=2; gamut=p3; color-scheme=dark; contrast=standard; reduced-motion=false; reduced-transparency=false; dynamic-type=large; bold-text=false; locale=en-US; dir=ltr; tz="America/New_York"; calendar=gregorian; measure=us; hour-cycle=h12
```

The size of a window in points is not among them, because the header would change with every step of a resize. A page asks for it in a media query, or in a script.

**Who gets the profile.** Only the app's own sites (Section 7.1) get all of it. Together, these values can single out one device, and some of them say something about the health of the user. Every other server, for example one with a stylesheet, a font or an API, gets the media type with `target`, `locale` and the first number of `os`:

```http
Accept: text/swiftui+vml; target=visionos; os=26; locale=en-US
```

**Caches.** A server whose answer depends on the profile MUST send `Vary: Accept` with it. Otherwise a cache can show the dark page to a user who has just switched to light mode. The caches of the engine and of a Service Worker follow `Vary` like every other cache.

### 4.3 Runtime Environment Synchronization

When runtime-mutable properties change (rotation, Dark Mode toggle, Dynamic Type, Split View resize, spatial scene switch):

1. The native client MUST tell the engine the new profile of the window that has changed, so all subsequent HTTP/XHR/fetch requests of its page carry it. Two windows can have different profiles.
2. The engine MUST update standard CSS/DOM media queries (`prefers-color-scheme`, `prefers-reduced-motion`, `prefers-contrast`, `orientation`) and CSS environment variables (`safe-area-inset-*`, keyboard inset) so that a page can react without a full reload.

---

## 5. Head Section, Lifecycle Templates & PWA Architecture

### 5.1 Permitted `<head>` Elements

`<head>` is metadata-only and MUST NEVER be rendered inline into the visual view tree. `<head>` MAY contain:

| Element | Purpose |
|---|---|
| `<title>...</title>` | Document title (used for window titles, history entries, state restoration). |
| `<meta name="..." content="..."/>` | Standard document metadata (charset, viewport, theme-color, CSRF token). |
| `<link rel="..." href="..."/>` | Standard web links: `rel="stylesheet"` (external View Style Sheet governed by the [VSS Specification](https://github.com/fyre-project/vss-spec/blob/main/SPEC.md)), `rel="manifest"` (PWA Web App Manifest), `rel="preload"` (route/asset prefetching), `rel="icon"`. |
| `<style type="text/<dialect>+vss">...</style>` or `<style type="text/vss">...</style>` | Inline View Style Sheet (VSS) block, including `@font-face` web font rules (`text/vss` for dialect-neutral rules; replaces VML 1.0's dropped `<Style>` element). |
| `<script ...>` | Classic or ES module JavaScript (`src`, `type="module"`, `defer`, `async`, or inline script body). |
| **Lifecycle Template Element** | Any direct child element of `<head>` carrying `template="launch" \| "connecting" \| "disconnected" \| "error"`. |

### 5.2 Boundary Between Crane PWA Caching and Native Lifecycle Templates

VML draws a strict boundary to prevent cache duplication and keep web standards authoritative:

- **Crane (Web Engine) owns offline application content & asset caching:** Service Workers, Cache API, HTTP Cache, Web App Manifest, IndexedDB, and OPFS cache VML routes, API responses, JS bundles, VSS stylesheets, and media assets. Native clients MUST NOT build a parallel general-purpose VML page cache in Swift or Kotlin.
- **Native Client owns ONLY the pre-boot / uncached `<head>` lifecycle shell:** Native clients extract and persist *only* the four tiny `<head>` lifecycle templates per origin (bounded, e.g., ≤ 128 KB per origin) because `launch`, `disconnected`, and `error` must render **before** the browser engine / Service Worker finishes booting or when a route misses cache with no network.

### 5.3 Lifecycle Template States & Strict `<head>` Scoping

Four lifecycle template names are reserved when placed on a **direct child element of `<head>`**:

| Template Name | Meaning |
|---|---|
| `launch` | Application or tab starting up before the first connection or render completes. |
| `connecting` | Initial connection in flight, reload in flight, or a live transport, such as a WebSocket, actively reconnecting. |
| `disconnected` | No `<body>` could be loaded because the device is offline (Service Worker cache miss + no network), OR the live transport explicitly entered a disconnected state. |
| `error` | Non-offline load failure (HTTP 4xx/5xx without a page, an HTML page, such as that of a proxy, TLS failure, malformed VML, unrecoverable runtime load error). A page of the server is shown whatever its status is, as in a browser. A file is no failure (§7.5). |

**Scoping Rule:** Elements carrying `template="launch"`, `template="connecting"`, `template="disconnected"`, or `template="error"` inside `<body>` (or nested below direct children of `<head>`) MUST NOT be treated as lifecycle templates; they are ordinary ViewBuilder slots.

### 5.4 Four-Tier Resolution Cascade

When the native client needs a lifecycle template for `(kind, origin)`, it MUST partition **BOTH Tier 1 (live in-memory) AND Tier 2 (persisted disk)** strictly by canonical origin (`scheme://host[:port]`, normalizing default ports `80`/`443`) so origin transitions NEVER bleed prior-origin lifecycle UI, and MUST resolve in strict priority order:

1. **Tier 1 — Live Remote `<head>`:** From the most recent VML document committed for `origin`. The engine sends the templates together with the address of their document (never reused across distinct origins). Immediately overrides bundled templates upon first online connection.
2. **Tier 2 — Persisted Remote `<head>` Cache:** Per-canonical-origin disk snapshot of the last server-delivered `<head>` lifecycle templates. Survives app relaunch so cold `launch`/`disconnected`/`error` screens reflect the server's latest branding before network/Service Worker responds. A page whose `<head>` has no lifecycle templates leaves the saved ones alone. A page with `template="none"` on an element in its `<head>` removes them, and they expire 30 days after the site has last sent them.
3. **Tier 3 — App-Bundled VML:** Packed inside the native app bundle (`Bundle.main` / Android `assets`). Guarantees branded `launch`, `connecting`, `disconnected`, and `error` UI on a brand-new App Store / Play Store install opened with zero network.
4. **Tier 4 — Built-In Client Default:** Minimal native fallback used only when Tiers 1–3 do not define `kind`.

A template can appear before the engine has started, so no stylesheet can be read then. The engine sends each template with its finished styles, and the client saves them with it. They stay as they were at that moment, also when the user switches to dark mode later. In an app-bundled file (Tier 3), only `style` attributes count.

### 5.5 PWA-Aware Connectivity & Presentation Semantics

#### Reachability vs. Session Connection State

Device offline status (`NWPathMonitor` on Apple, `ConnectivityManager` on Android) MUST be separated from session connection state:

- Clients MUST forward OS reachability changes to the engine (`navigator.onLine`, `window` `online`/`offline` events) so Service Workers and application scripts react naturally.
- If a route is served successfully while offline from Crane's PWA cache (Service Worker / Cache API), the session state is **`connected`** (`hasRenderedBody == true`). Clients MUST NOT force a `disconnected` screen over a functioning offline PWA page, and MUST NOT blindly force-reload a healthy connected PWA page when connectivity returns (auto-retry on reconnect applies only to failed navigations or explicitly `disconnected`/`error` sessions unless opted in).

#### Cold-Start vs. Mid-Session Presentation (`presentation` attribute)

Lifecycle templates MAY declare `presentation="automatic" | "overlay" | "replace"`:

| Condition | `automatic` (default) | `overlay` | `replace` |
|---|---|---|---|
| **Cold start (`body` not yet rendered)** | Full-screen | Full-screen | Full-screen |
| **Live session (`body` already rendered)** | Non-blocking overlay (keeps `body` visible & interactive underneath) | Non-blocking overlay | Full-screen opaque cover while keeping the `body` DOM/state store alive underneath so scroll & drafts snap back on recovery |

### 5.6 Offline Local Actions & Dynamic Error Context

Because `disconnected` and `error` templates frequently render when no server or JavaScript runtime is reachable, VML defines two zero-JS declarative hooks active **exclusively inside lifecycle templates**:

1. **Local `<Button action="...">`:**
   - `action="retry"` — Retries the last failed navigation URL (or reloads/re-opens the tab if no failed URL is recorded). If this would send a form a second time, the app asks the user first (Section 6.5).
   - `action="reload"` — Reloads the active session.
   - `action="back"` — Dismisses an uncommitted navigation failure cover to reveal the intact `<body>` underneath, or traverses history backward when no `<body>` is rendered.
   - Nothing else in a lifecycle template acts on the live page: clients MUST drop every other tap, edit, focus change, in-app link and custom event from it, and report a diagnostic.
   - Outside lifecycle templates (in `<body>`), `<Button>` behaves normally and dispatches a standard DOM `click` event.
2. **Dynamic Context Text (`context="..."`):**
   - A `<Text>` element inside a lifecycle template MAY declare `context="errorMessage"`, `context="statusCode"`, or `context="failedURL"`.
   - When the corresponding runtime value is non-nil, the client substitutes that value as the `<Text>`'s rendered content; when `nil`, the element's static child text serves as the fallback. No string interpolation syntax is introduced into VML markup.

---

## 6. Live DOM, Scripting, Controls & Events

### 6.1 Live DOM Execution & Script Support

VML documents run inside a real browser engine (Crane) with a standard DOM tree:

- `<script>` elements in `<head>` or `<body>` execute with standard web semantics (classic scripts, `type="module"`, `defer`, `async`).
- Standard DOM mutation APIs (`createElementNS("https://fyre.dev/vml", tag)`, `appendChild`, `insertBefore`, `removeChild`, `setAttribute`, `removeAttribute`, `textContent`, `MutationObserver`) operate directly on VML nodes and emit atomic render commits to the native client.
- Client-side frameworks (React, Svelte, Vue, Solid, htmx, Alpine, LiveView JS) mutate the VML DOM identically to an HTML DOM, except element creation uses `createElementNS("https://fyre.dev/vml", tag)` (or a VML document's case-preserving `createElement`) so exact tag casing is preserved.
- For a script, an element of the dialect is a `VMLElement`, a subclass of `Element`. It is never an `HTMLElement`, but it has what a script needs from one, such as `click()`, `focus()` and `dataset`.

### 6.2 Form Controls & Single Source of Truth

A form control is an element with a value that the user can change, such as a field, a switch or a slider. Every control of every dialect stands on the same base, and so does a control of an app or a script. A `<WebForm>` (§6.5) checks and sends them all alike.

**What every form control has:**

- The attribute with the value. It has the name that the toolkit gives it: `isOn`, `selection` or `text` in SwiftUI, and `value` for a slider. The control shows it, and never writes it (§6.3).
- `value`, an alias of this attribute, so that a page can fill in any control without knowing its type. If an element has both, the name of the toolkit counts. A dialect MUST say for each control which attribute `value` stands for.
- `name`, `form`, `disabled`, `required` and `readonly` (§6.5).
- For a script, a property with the name of the attribute, and the property `value`: what the control shows now, as a text. Setting one of them changes what is shown, and no attribute.
- The events `input`, for each step of the user, and `change`, when the user is done.
- A role for assistive technology.

**What a type adds:**

| Type | The value | Also |
|---|---|---|
| Text | The text | `submit` (Return; not for a text that always has several lines), `focus`, `blur` and their methods. A password is a setting: no style, log or tool sees it |
| On or off | `true` or `false` | The property `checked`. A form sends `true`, and nothing when it is off |
| Number | `1234.5` | `min`, `max`, `step` |
| Choice | The `tag` of the choice, several as a JSON list | |
| Date | `2026-12-24`, `18:30` or `2026-12-24T18:30`, in the user's time zone | `min`, `max`. With or without the time is a setting |
| Several dates | A JSON list of days | `min`, `max` |
| Color | A CSS color | |
| Files | None: a page can never choose files, as in a browser | The property `files` |
| JSON | A value of the control's own, such as `{"low": 20, "high": 80}`. `null` and an empty text are no value, and what is no JSON counts as none | A form can send each member as a field of its own |

A control can also say by itself that what the user has entered is wrong, as with `setValidity()` in a browser. A form treats it as one with `setCustomValidity()`. The text goes when the page, a script or a reset changes the value.

**The controls of SwiftUI** (Part II):

| Control | Type | Attribute |
|---|---|---|
| `<TextField>`, `<SecureField>`, `<TextEditor>`, `<TextFieldLink>` | Text | `text` |
| `<Toggle>` | On or off | `isOn` |
| `<Slider>`, `<Stepper>` | Number | `value` |
| `<Picker>` | Choice | `selection` |
| `<List>`, `<Table>`, if they have the attribute | Choice | `selection` |
| `<DatePicker>` | Date | `selection` |
| `<MultiDatePicker>` | Several dates | `selection` |
| `<ColorPicker>` | Color | `selection` |
| `<PhotosPicker>` | Files | none, because only the user chooses files |

`<TabView>`, `<DisclosureGroup>` and `<Section>` have a state, too, but are no form controls: `selection` and `isExpanded` are their only words, and a form sends nothing for them.

**More about these values and events:**

- **Text:** `input` comes with each edit, and `change` with Return, or when the user leaves the control after an edit. In a form, the form hears Return instead of `submit` (§6.5). A `<TextField>` and a `<TextEditor>` also send `compositionstart`, `compositionupdate` and `compositionend` for a word that the user composes with an input method, have `selectionStart` and `selectionEnd`, and send `selectionchange` when the user selects something else. Where a platform cannot tell what is selected, the client leaves all three out of the manifest. `prompt` is the placeholder.
- **Numbers:** `change` comes when the user lets go of the thumb of a slider or the button of a stepper. Where a platform does not say when a stepper is let go, as on a Mac, each step sends it.
- **Choices:** A `<List>` or `<Table>` lets the user select several rows if `selection` is a JSON array, also an empty one, `[]`. Everything else selects one, and `multiple` says nothing about it.
- **Dates:** A value with a time zone, such as `2026-12-24T17:30:00Z`, is converted to the time zone of the user. `min` and `max` are the first and the last one that the user can choose. After a change by the user, a script gets the date in the form above, too.

**Other elements** send events, too:

| Control Concept | Authoritative Attributes | Dispatched DOM Events |
|---|---|---|
| Tabs (`<TabView>`) | `selection` | `input`, `change` |
| Disclosure (`<DisclosureGroup>`) | `isExpanded="true\|false"` | `input`, `change` |
| Buttons & Activation (`<Button>`) | `disabled`, `role` | `click`. With `type="submit"` or `type="reset"`, it then sends or resets its form (§6.5) |
| Menu with a Primary Action (`<Menu primaryAction="">`) | `primaryAction`, `disabled` | `click` for a tap or a click. Holding it, or on a Mac its arrow, opens the menu. Without `primaryAction`, a tap opens the menu, as in SwiftUI |
| Presentations (`sheet`, `fullScreenCover`, `popover`, `inspector`, `alert`, `confirmationDialog`, `fileImporter`, `photosPicker`, `searchable`, `continuityDevicePicker`) | The attribute that `attr()` names, such as `showSheet` | `dismiss` on the element with the modifier, when the user or a form with `method="dialog"` (§6.5) closes it. `onDismiss:` of a sheet or a cover, and `onCancellation:` of a file dialog, name one more event (§13.2) |
| Pull-to-Refresh (`refreshable()`) | — | `refresh`. With `event.waitUntil()`, a script says how long it needs (see below) |

[Section 4.2 of the client specification](https://github.com/fyre-project/client-spec/blob/main/SPEC.md#42-normative-wire-enumerations--payloads-fyre_wire_v2) says which message each user action sends.

**Passwords:** What a user types into a `<SecureField>` never becomes its attribute `text`. A script reads it from the property `text` or `value`. No style, no diagnostic and no developer tool shows it.

**While the user types,** answers of the page can be late. An answer to an older edit never replaces newer text. An answer to the newest edit does, so a page can correct what was typed. What the page sets by itself, such as `text=""` to clear a field, always counts. [Section 4.4 of the client specification](https://github.com/fyre-project/client-spec/blob/main/SPEC.md#44-atomic-commits-incremental-reconciliation-stack-safety-memory-pressure--application-lifecycle) says how. Text selection offsets are measured in UTF-16 code units, as in JavaScript.

**Pull to refresh:** The event of `refresh` has the method `waitUntil(promise)`. With it, the spinner stays until the page has the new data:

```js
mails.addEventListener("refresh", (event) => event.waitUntil(loadMails()));
```

- The spinner goes when the promise has ended, whether it has worked or not. A script can call `waitUntil()` several times, and also later, as long as one of these promises still runs. Then the last one counts.
- When the event is over and none of its promises runs any more, the method throws an `InvalidStateError`.
- If no script calls it, the spinner goes with the next change in the element that the user has pulled down, and after 1.5 seconds at the latest. So a page that has to wait for a server should always call it.
- This is an addition to the web. There, only the events of a service worker have this method ([`ExtendableEvent`](https://w3c.github.io/ServiceWorker/#extendableevent-interface)). The rules are the same.

### 6.3 Strictly Unidirectional Presentation & Control Events (No Two-Way Binding)

Data flows in **one direction**, whatever framework drives the page:

1. **Downward (One-Way Reads Only):** Modifiers and native views read authoritative state downward from the DOM via `RenderCommit`s and one-way `attr(name [type(<type>)][, fallback])` reads on the same element (e.g., `padding(attr(data-pad, 14))`, `sheet(isPresented: attr(showSheet), content: :details)`, `searchable(text: attr(query))`).
2. **Upward (One-Way DOM Events Only):** Native controls and framework APIs that internally accept a toolkit binding (such as SwiftUI's `Binding<Bool>` on `.sheet(isPresented:)` or `Binding<String>` on `.searchable(text:)`) MUST wrap that binding in a one-way adapter whose getter reads the authoritative DOM attribute and whose setter **MUST NEVER** mutate the DOM attribute directly. Instead, the setter ONLY dispatches a standard upward DOM event (`input`, `change`, `click`, `dismiss`, `submit`) via `InputEvent.EditControl` or `InputEvent.CustomEvent`.
   - The setter sends its event if the new value is not the one in the attribute, or if the page has last heard of another value that it has not answered yet. When the focus moves from one element to another, the page first hears of the one that loses it.
   - A text that comes from an attribute, as in `searchable(text: attr(query))`, has no edit numbers. While the user types there, the client ignores a new value of the attribute if it is a text that the user has typed before, because it answers an older edit. Every other value counts at once, but while the user composes a word with an input method, it waits until the word is finished. When the user leaves the field, it shows the attribute.
3. **Engine/JS/Server as Single Source of Truth:** The web engine, page JavaScript, or server decides whether to accept, reject, or transform the user interaction and emit the next `RenderCommit` updating the element's attributes or `ControlState`.
4. **Prohibition:** Two-way client-side data binding (including `$`-prefixed attribute bindings, client-side optimistic DOM attribute writebacks, or synthetic attribute-change auto-mutations) is **STRICTLY FORBIDDEN** in all Fyre client runtimes.

### 6.4 Calling the App From a Script

A script reaches native code through one object, `fyre`. Every call returns a promise.

```js
await fyre.call("deleteDraft", { id: 5 });      // A function that the app has registered
const { text } = await fyre.clipboard.read();   // A capability of the device
await player.pause();                           // A method of a custom element

fyre.withAnimation(".bouncy", () => {           // Animates everything that the function changes
  toast.remove();
});
```

- Only pages of the app's own sites (§7.1) can call the app. Some calls also need a tap: reading the clipboard, for example, or picking a file.
- A call that is refused or fails rejects its promise with a `DOMException`. [Section 7.4 of the client specification](https://github.com/fyre-project/client-spec/blob/main/SPEC.md#74-strict-unidirectional-data-flow-attr-customevent--nativefunction) names the errors, and section 8.2 lists the capabilities with their arguments.
- `fyre.withAnimation` takes an animation in the syntax of the dialect, as in `animation(.bouncy)`. Elements that are added or removed run their `transition` in it.

### 6.5 Forms

`<WebForm>` gathers the values of its controls and sends them to a server, as a form in a browser does. It draws nothing by itself, like `<Group>` in SwiftUI. So it can be anywhere in a page, and can have anything in it.

`<WebForm>` comes from no toolkit, so it has the same name in every dialect, and so have the attributes in this section. Everything in it is a regular view of the dialect. The `<Form>` of SwiftUI is something else: it arranges rows and sends nothing.

VML is a language of its own, but its forms work as the web knows them. Where this section says nothing else, [Section 4.10 of the HTML Standard](https://html.spec.whatwg.org/multipage/forms.html) counts: for what belongs to a form, what it sends, how it checks the values, and which events a page hears in which order. Browsers do not follow the standard everywhere. Where they do something else, a `<WebForm>` does what most of them do ([below](#where-browsers-do-not-follow-the-standard)).

```vml
<WebForm action="/profile" method="post" enctype="multipart/form-data" style="toolbar(content: :actions)">
  <Form>
    <TextField name="_csrf_token" text="b7Qx2e" hidden="true"/>
    <Section>
      <TextField name="name" text="Ada" required="true" autocomplete="name">Name</TextField>
      <TextField name="email" type="email" required="true" autocomplete="email">Email</TextField>
      <DatePicker name="birthday" selection="1990-12-10" displayedComponents="date">Birthday</DatePicker>
      <Picker name="language" selection="en">
        <Text template="label">Language</Text>
        <Text tag="en">English</Text>
        <Text tag="de">German</Text>
      </Picker>
      <Toggle name="news" isOn="true">Newsletter</Toggle>
      <Button id="photo" name="photo" choosing="false"
              style="photosPicker(isPresented: attr(choosing), selection: attr(chosen), matching: .images)">Choose a Photo</Button>
    </Section>
    <Button type="reset">Undo All Changes</Button>
  </Form>
  <ToolbarItem template="actions" placement="confirmationAction">
    <Button type="submit">Save</Button>
  </ToolbarItem>
</WebForm>
```

```js
// The page opens the photo library, and shows which photo the user has chosen.
const photo = document.querySelector("#photo");
photo.addEventListener("click", () => photo.setAttribute("choosing", "true"));
photo.addEventListener("dismiss", () => photo.setAttribute("choosing", "false"));
photo.addEventListener("change", () => { photo.textContent = photo.files[0]?.name ?? "Choose a Photo"; });
photo.form.addEventListener("reset", () => { photo.removeAttribute("chosen"); photo.textContent = "Choose a Photo"; });
```

"Save" sends this to `/profile`, as `multipart/form-data`:

```text
_csrf_token  b7Qx2e
name         Ada
email        ada@example.com
birthday     1990-12-10
language     en
news         true
photo        the photo that the user has chosen
```

#### Attributes of a Form

They mean the same as in HTML, and have the same defaults. Only the `type` of a `<Button>` is different.

| On | Attributes |
|---|---|
| `<WebForm>` | `action`, `method` (`get`, `post` or `dialog`), `enctype`, `accept-charset`, `target`, `rel`, `novalidate`, `autocomplete`, `name` |
| `<Button>` | `type` (`submit` or `reset`), `form`, `disabled` |
| `<Button type="submit">` | `name`, `value`, `formaction`, `formmethod`, `formenctype`, `formtarget`, `formnovalidate` |
| Every control | The attribute with its value (§6.2), `name`, `form`, `disabled`, `readonly` |
| Every control that can be empty | `required`. The next table says what counts as empty |
| `<TextField>`, `<SecureField>`, `<TextEditor>` | `minlength`, `maxlength`, `readonly`, `dirname`, and `autocomplete`, which says what the field is for, such as `username` or `one-time-code`, so that the system can fill it in |
| `<TextField>`, `<SecureField>` | `pattern`, and `title` with an explanation of it for the user |
| `<TextField>` | `type`: `text`, `search`, `tel`, `url`, `email` (also with `multiple`) or `number` (also with `min`, `max` and `step`). Anything else counts as `text`, so a password needs a `<SecureField>` |
| `<DatePicker>` | `readonly` |

- **Everything in the document counts,** whether it is on the screen or not: far down in a long list, in a closed sheet, or behind `hidden`. With `form="profile"`, a control or a button belongs to the form with this `id`, wherever it is in the page, for example in a toolbar. A form MUST NOT be inside another form.
- **`<Button type="submit">`** sends the form, and **`<Button type="reset">`** gives each control the value of its attributes again. Both work anywhere in the form, also in a toolbar, a menu or an alert of an element in it. If a script cancels the `click`, neither of them does anything. Without a form, they only send `click`.
- **Every other `<Button>`** only sends `click`, in a form as everywhere else. In HTML, a button without a `type` would send the form.
- **Return** in a text field with one line works like a tap on the first submit button that belongs to the form, in the order of the document. Without one, it only sends the form if no other text field with one line belongs to it. On an Apple TV, "Done" on the keyboard is how the user leaves a field. So there, it does nothing if the form has a submit button.
- **`disabled`** on any element disables all controls and buttons in it, as a `<fieldset>` does in HTML. They send nothing, and no value of them is checked.
- **`readonly`** also turns the check of a `<Toggle>`, a `<Slider>`, a `<Stepper>`, a `<ColorPicker>` and an element for files off, as for every `<input>` in HTML. The user can still change them. It means nothing for a `<Picker>`, a `<List>`, a `<Table>`, a `<MultiDatePicker>` and a button. For a control with a JSON value, `readonly` is as for a text: the user cannot change it, and it is not checked.
- **`hidden`** on a control sends a value that the user does not see: `<TextField name="step" text="2" hidden="true"/>`. As with `type="hidden"` in HTML, such a control is never checked, does not count for Return, and can have the name `_charset_`. In all else it stays what it is. So a text with several lines needs a `<TextEditor>`, or a `<TextField axis="vertical">`, which tvOS and watchOS have, too. If only an element around the control has `hidden`, the control is like any other.
- **No style can send a form or change what it sends.** `disabled(true)` in a style only changes how a control looks and feels, and its value is still sent. Only `fileImporter` and `photosPicker` count, and only in the `style` attribute of an element, not in a stylesheet.

#### What Each Control Sends

A form sends what the user sees. A control without a `name` sends nothing.

| Control | Sends | Empty for `required` |
|---|---|---|
| `<TextField>`, `<SecureField>`, `<TextEditor>` | The text. A field with one line has no line breaks in it. `email` and `url` lose the spaces around them. `number` is written like `1234.5`, whatever the number format of the user is. With a `format`, the text is the value and not its look: `0.25` for 25 %, and a date as in a `<DatePicker>` | No text, or no number where `number` wants one |
| `<Toggle>` | `true`. Nothing if it is off | Off |
| `<Picker>` | The `tag` of the choice, or its text (§10.2). Nothing without a choice | No choice, or one with `tag=""`, such as "Please choose" |
| `<List>`, `<Table>` with a `selection` | The `tag` or the `id` of each selected row, in the order of the rows | No row is selected, or only one with `tag=""` |
| `<Slider>`, `<Stepper>` | The number, like `0.5`. Without a value, the lowest one, or `0` | Never |
| `<DatePicker>` | `2026-12-24`, `18:30` or `2026-12-24T18:30`, as its `displayedComponents` say, in the time zone of the user. On Apple Watch, it is `18:30:15` with `displayedComponents="hourMinuteAndSecond"` | Never. Without a value, it has the moment when it came into the page |
| `<MultiDatePicker>` | Each day, like `2026-12-24`, the earliest first | No day is selected |
| `<ColorPicker>` | `#1a2b3c`, or `color(srgb 1 0.501961 0 / 0.4)` if the color is translucent. Black without a value | Never |
| A control of an app or a dialect with a JSON value | The JSON, or a field for each member (below) | No value |
| `<PhotosPicker>`, or an element with `fileImporter` or `photosPicker` | Each file that the user has chosen, or one empty file. Only `enctype="multipart/form-data"` sends what is in a file, and the others send its name | No file is chosen |
| The submit button that was pressed | Its `value`, if it has a `name` | |

- **Files** come from the regular dialogs of the dialect: in SwiftUI from `fileImporter`, and photos from `photosPicker` (§13.2). If an element has one of the two in its `style` attribute, and a `name`, the files belong to its form. The types, and whether there can be several, are arguments of the modifier. The element hears `input` and `change`, and with `fileImporter` also the event of `onCompletion`. A script finds the files in its property `files`, and the page shows their names itself. The modifier belongs on an element that sends nothing by itself, such as a `<Button>` without `type`. A control or a submit button with it still sends only its own value, and no files. watchOS has `photosPicker`, but no `fileImporter`, and tvOS has neither (§14).
- **A control of several values,** such as the lowest and the highest price of a shop, can have a JSON value and send each member as a field of its own. The names have brackets, as servers such as Rails, PHP and Phoenix read a structure: `price[low]` and `price[high]` for `name="price"`. A name that has brackets already gets more, as in `filter[price][low]`. For a member that is an object itself, this goes on (`price[range][low]`), and a list sends one field for each entry (`price[days][]`, and `price[0][low]` for a list of objects). `null` and a missing member send nothing. In a `multipart/form-data` form, the names are the same.
- **No values of a form** are an open `<DisclosureGroup>` or `<Section>`, the tab of a `<TabView>`, and the text in the field of `searchable`.
- A control that an app has registered stands on the same base (§6.2, [client-spec, Section 7.1](https://github.com/fyre-project/client-spec/blob/main/SPEC.md#71-custom-views--elements)), and so does one that a script has defined with `formAssociated`, as in HTML.

#### Where the Answer Goes

- **One of the app's own sites** (§7.1): The app shows the page that it answers with, as after a `<NavigationLink>`, whatever its status is (§5.3). So a server can answer with `422` and the same form, and say what is wrong.
- **A file,** such as an export: The user gets it, and the page with the form stays (§7.5).
- **Another website:** The table in §7.1 says what happens.
- **After `method="post"`,** the app never sends the data a second time without asking the user: not for a reload or a `retry`, not when the user goes back, and not when the network returns. A server that answers with a redirect (`303 See Other`) spares the user this question. When the system restores a window, the address is opened without the data.
- **`target="_blank"`** opens the answer in a new window, as `window.open` does (§7.3). With a name, such as `target="print"`, all answers come into the same window. This only works with `get`, and only if no password is sent with it. Otherwise, the answer comes in the same window.
- **`Content-Security-Policy`:** With `form-action` in this header, a server says where the forms of its page can go, as in a browser. So a button that somebody has smuggled into the page cannot send a password elsewhere.
- **`method="dialog"`** sends nothing to a server. It closes the sheet, cover, popover, inspector, alert or confirmation dialog around the form. The page hears `submit` from the form, and then `dismiss`, as if the user had closed it, with the `value` of the submit button in `detail.returnValue`.

A password belongs in a form with `post`. With `get` it becomes a part of the address, as in a browser. The app keeps such an address without its query, so that the password is not in the history, in a log or on another device.

#### Wrong Values

If a value is wrong, nothing is sent. Every wrong control hears `invalid`. The app goes to the first one, gives it the focus, and says in the language of the user what is wrong. If a script cancels `invalid`, the app shows nothing for this control. `setCustomValidity("…")` says that a value is wrong for a reason that only the page knows. `novalidate` on the form or `formnovalidate` on the submit button turns the checks off. The selectors `:invalid` and `:user-invalid` find wrong controls ([VSS, Section 5.1](https://github.com/fyre-project/vss-spec/blob/main/SPEC.md#51-supported-selector-constructs)). As on the web, a server still has to check everything itself.

The app opens nothing by itself. If all wrong controls are in a closed sheet or in another tab, the user sees nothing, and only the console says why. So the page has to open it. `invalid` does not bubble, so the listener on the form needs `true`:

```js
form.addEventListener("invalid", (event) => {
  event.target.closest("DisclosureGroup")?.setAttribute("isExpanded", "true");
}, true);
```

#### Forms in Scripts

For a script, a `<WebForm>` is a `VMLFormElement`: `form.tagName` is `WebForm`. It has the properties, methods and events of a form in HTML, such as `elements`, `submit()`, `requestSubmit()`, `reset()` and `checkValidity()`, and `document.forms` lists it. As in a browser, `requestSubmit(button)` and `new FormData(form, button)` only take a submit button of this form. Its controls have `form`, `name`, `type`, `value`, `defaultValue`, `validity`, `validationMessage`, `setCustomValidity()` and all else that a control of their kind has, such as `checked` on a `<Toggle>`.

```js
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const answer = await fetch(form.action, { method: form.method, body: new FormData(form, event.submitter) });
});
```

After `reset()`, the page hears `reset`, and can cancel it. Then the controls show the values of their attributes again. No attribute changes.

`click()` presses a button and switches a `<Toggle>`, as in HTML. The page hears `click`, and then `input` and `change` from the toggle. If a script cancels this `click`, the toggle goes back.

#### Where Browsers Do Not Follow the Standard

Pages count on what browsers do. So here, a `<WebForm>` works as in most of Chrome, Firefox and WebKit, and not as the standard says:

- **`location.reload()` in `submit`:** The form still goes out. By the standard, the page would only load again, and the data would be lost. Firefox does that now and then.
- **`history.back()` in `submit`,** if it only leads to another entry of the same page, for example to close a sheet: The page hears `popstate`, and the form still goes out. By the standard, only the step would happen. WebKit sends the form, but takes no step.
- **`history.back()` in `submit`,** if it leads to another page: The step happens, and nothing is sent, as the standard says, too. Only WebKit sends the form here, and stays on the page until the answer comes.
- **`method="post"` to the address of the page itself:** The answer is another page in the history, also if it only shows the same form with a hint about what is wrong. "Back" leads to the form as it was. By the standard, the answer would take the place of the page, but no browser does that.
- **A form that the user sends before the page has loaded completely:** The page stays in the history. By the standard, and in Firefox, the answer takes its place.
- **`autocomplete="off"`:** When the user comes back to a page that has waited, such a control still has its text. By the standard, and in WebKit, it starts anew. If the app has to build the page again (§7.1), it starts anew here, too.
- **`method="dialog"`:** The page hears no `formdata`, because nothing is sent. By the standard, and in Firefox, it does. If a script sends the form without a button, `detail.returnValue` is an empty text. By the standard, there would be none, but no browser does that.
- **`dirname=""`** sends the direction without a name. By the standard, and in Firefox, it sends nothing.
- **`submit()` on a page in a `sandbox`** that allows no forms: Nothing is sent, but the page hears `formdata`. By the standard, and in Firefox, it does not.
- **`mailto:` with `post`:** All signs in the text of the mail are encoded. By the standard, a mail app would lose everything after the first `&`, but no browser does that.

#### What Is Different From a Browser

| In a browser | In VML | Why |
|---|---|---|
| A form is an `HTMLFormElement` with the tag `FORM`. `elements` is an `HTMLFormControlsCollection` | It is a `VMLFormElement` with the tag `WebForm`. `elements` is a `VMLFormControlsCollection` | No VML element is an HTML element |
| `required="false"` means that the field is required | It means that it is not | Every boolean can say no (§3.4) |
| A `<button>` in a form sends it, unless it has another `type` | A `<Button>` only does with `type="submit"` | The buttons of a toolbar, a menu, an alert or a swipe action are children of the element that they belong to. So they are in the form, too, and "Cancel" would send it |
| There are `<label>`, `<legend>`, `<fieldset>`, `<datalist>`, `<output>`, radio buttons and image buttons | A control has its label in it, `disabled` works on every element, and a `<Picker>` takes the place of radio buttons. There is nothing for the others | A page only has the views of the dialect |
| `placeholder`, `inputmode`, `autocapitalize`, `spellcheck`, `size` and `rows` are attributes | The placeholder is `prompt`. Modifiers do the rest, such as `keyboardType` | As above |
| `checked`, `selected` and the content of a `<textarea>` say what a control starts with | `isOn`, `selection` and `text` do | As above |
| `commandfor` and `popovertarget` on a button open something. `showPicker()` opens the picker of a control | None of them is there. A page opens a sheet, the files or the photos with an attribute | Data flows in one direction (§6.3) |
| Once the user has typed something, a new attribute `value` changes nothing | The page can always change the value with it | A page changes what the user sees with attributes |
| `<input hidden>` is checked and counts for Return. `<input type="hidden">` does neither | A control with `hidden` does neither | There is no `type="hidden"`, and nobody could see what is wrong |
| A `<select>` starts with its first option. A script can read and change `options` | A `<Picker>` without a `selection` has no choice. There is no `options`. On an Apple TV, a `<Picker>` without a style has segments, and SwiftUI chooses the first one as soon as they have the focus. With `pickerStyle(.menu)`, it waits for the user. | SwiftUI shows no choice then, and only the client knows the choices |
| In an open list, a choice with the value `""` is one like any other | A row with `tag=""` means that nothing is selected, as in a `<Picker>` | `selection=""` is how a page says that no row is selected |
| `type="range"` goes from 0 to 100, starts in the middle, and moves to the next `step` | A `<Slider>` goes from 0 to 1 and starts at its lowest value. A value between two steps stays | This is what SwiftUI shows |
| A date can be empty. Outside of `min` and `max`, it is wrong | A `<DatePicker>` always has a date, and moves it to the nearest end of its range. To let the user leave a date out, the page sets `disabled` on it | SwiftUI shows no empty date, and none outside of the range |
| A date never has a time zone. There are seconds, weeks, months, and times from evening to morning | A value with a time zone is converted (§6.2). There are only days, hours and minutes, and seconds on Apple Watch, and a range never goes over midnight | Servers often have dates in another zone. The pickers of SwiftUI have nothing else |
| A date and a time can have a `step`, such as a quarter of an hour | A `<DatePicker>` has none | The picker of SwiftUI has none |
| A color is only translucent with `alpha`, and is then always written as `color(srgb …)` | It can be, unless `supportsOpacity="false"`. An opaque one is always written as `#1a2b3c` | This is the default of SwiftUI, and servers know `#1a2b3c` best |
| A color can have a `colorspace`, such as `display-p3` | There is only sRGB | Every server knows `#1a2b3c` |
| A file field has `accept`, `multiple` and a made-up path as its `value`. It shows the names of its files, and hears `cancel` | The types and the number are arguments of `fileImporter` and `photosPicker`. There is only `files`, the page shows the names itself, and the element hears `dismiss` | These dialogs are modifiers, and `dismiss` is their event (§6.2) |
| `drop` comes when the files are there | So does the event of `dropDestination` and `onDrop`. `onDropSessionUpdated` can tell earlier that something comes (§13.2). A form does not wait for the files, as in a browser | These are the modifiers of SwiftUI |
| A checkbox hears `click` before `input` | When the user switches it, a `<Toggle>` only hears `input` and `change`. After `click()` in a script, it hears `click` first, too | §6.2 |
| `aria-disabled` only tells assistive technology something | It disables the control, exactly as `disabled` does | [Client-spec, Section 10.4](https://github.com/fyre-project/client-spec/blob/main/SPEC.md#104-wai-aria-accessibility-focus-sync-scroll--live-geometry) |
| Return gives `keydown`, and then `change` | With an on-screen keyboard and in a `<SecureField>`, `change` comes first | The app only learns of this key from the field, after its text |
| `beforeinput` comes before a letter is in the field, and a script can stop it | The page only hears `input`, when the letter is already there. It can correct the text then | The field of the toolkit takes the letter by itself, and then says what is in it |
| With `wrap="hard"` and `cols`, a `<textarea>` adds line breaks where its text wraps | A `<TextEditor>` never does | The width of the window decides where the text wraps |
| A script can select text in a password field | Not in a `<SecureField>` | SwiftUI has no way to do it |
| `<form method="dialog">` closes a `<dialog>`, which hears `close` and has `returnValue` | It closes what is around the form. The element with the modifier hears `dismiss`, with `detail.returnValue`. An alert is already closed by then, so it has none | These are the dialogs of VML (§6.2) |
| Every page is shown, wherever it comes from | Only pages of the app's own sites | §7.1 |
| `target` works with every form | Not with `post`, and not with a password | A new window only gets an address |
| `post` can go to `http:` | Nothing is sent, unless the page itself comes from `http:` on the same computer, as during development | Everybody on the way could read the data |
| A window that is opened again after a restart can send a `post` again, if the user agrees | It opens the address without the data | The app never saves the data |
| After `get`, the whole address is in the history, also with a password | The app keeps the address of a form with a password without its query | A password must not be saved |
| An address can have a user name | Nothing is sent there | `https://bank.example@evil.example/` leads to `evil.example` |
| `action` can be `javascript:` or `data:` | Nothing happens | No address of a page can be one (§2.3) |
| With `mailto:` and `get`, a space in a value is a `+`, and many mail apps show it | It is a space in the mail, as the standard says | Nobody wants "Tea+and+cake" as a subject |
| With `post`, Chrome and WebKit let the page hear `formdata` twice, and what a script changes the second time is lost | It comes once, as in Firefox | The second one only belongs to their event `navigate` |
| `dirname` sends the direction that `dir` gives | The same, and without `dir` the direction of the app | This is what the user sees |
| The browser remembers what the user types, and offers it again | The system offers names, addresses, passwords and codes | The app keeps nothing of it |
| A click on a button takes the focus from the field. The field hears `change` and `blur`, and then the button hears `click` | The field hears `change` before the `click`, but no `blur` | The user is still in the field, and the keyboard stays open |

---

## 7. Navigation, History, Modals & Multi-Window

### 7.1 URL-Driven Navigation

Links and navigation triggers (`<NavigationLink destination="/orders/42">`, `window.location`, `history.pushState`, the router of a framework) navigate through the browser engine's session history:

- **The next page comes in place,** without an animation, unless the developer asks for one. That goes for `pushState`, `location.href`, a form, a redirect, a place on the page and a deep link. An element that means a push in its toolkit, such as `<NavigationLink>`, brings the animation, the back button and the back gesture of the platform. A script asks for them with `document.startViewTransition()` (§7.2). So an app never feels like a browser by accident.
- **While the next page loads,** the page in front stays, and the user can still use it. After a `<NavigationLink>` or another push, and with a sheet or a cover (§7.2), the next screen is there at once, as in a native app. It shows the element with `template="destination"` in the link, if there is one, for example with the title that the page will have and with the same transition. Otherwise it shows the `connecting` screen of the site (§5.3), or a spinner. The page then takes its place without an animation. If it cannot load, the screen shows the `error` or the `disconnected` screen, with a way to try it again. The back button leaves the screen and stops the page. If the answer is a file (§7.5) or leads to another website, the screen goes away again.
- **What is on both pages stays on the screen,** such as the tabs, a sidebar with its position, the bar, and a text field with the keyboard. That goes for elements with the same tag and `id` at the same place, and for a text field with the same `name`. Such a field shows the value of the new page, and never what the user has typed on the last one. The page itself begins at its start. An element that has to begin anew, too, gets another `id`.
- **The page hears a tap on a link** as a `click`, and a script can stop it with `preventDefault()`, as in a browser. The routers of the frameworks do that, and open the next page themselves with `pushState`. After a tap on a `<NavigationLink>`, it still comes with the animation of one, also if the router has to load something first or leads to another address, such as `/login`. `click()` of a script follows a link, too. A disabled link does nothing.
- **A link without an address,** such as `<NavigationLink value="5">`, leads nowhere by itself. A script of the page hears the `click` and opens the next page. A dialect has no form of its toolkit that needs a type of the app, such as `navigationDestination(for:)` of SwiftUI. A view of the page itself opens with `navigationDestination(isPresented:)`.
- **Same-document / History transitions** (`pushState`, `replaceState`, `popstate`) coordinate natively with the client's navigation stack (`NavigationStack` / Jetpack Navigation).
- **A link to a place on the page,** such as `<NavigationLink destination="#prices">`, leads to the element with this `id`, as in a browser: the page scrolls until it is at the top, and a text field gets the focus. `#top` leads to the start of the page. `/article#prices` opens another page at this place. In a stylesheet, [`:target`](https://github.com/fyre-project/vss-spec/blob/main/SPEC.md#51-supported-selector-constructs) finds the element.
- **The back button and a swipe** lead to the page below, over all entries that have come in place since. `history.back()` goes one entry, as in a browser. The page below is still there, so the user sees it at once, already during the swipe. A page that can ask first stays until it has been asked (§7.4).
- **A page that another one covers** stays as it is, but nothing runs in it until the user comes back. Meanwhile, its `WebSocket`, `WebTransport` and `EventSource` are closed. When it comes back, it hears `close`, and its script connects again as after any lost connection. An `EventSource` does that by itself. A request that is still running goes on, such as an upload with `fetch`, and the page gets the answer when it comes back. After `pushState`, the page is the same, so nothing is closed. [Section 9.1 of the client specification](https://github.com/fyre-project/client-spec/blob/main/SPEC.md#91-navigationcoordinator-history--covered-pages) says how long a page is kept. If the app has to build the page again, its scripts start anew, but what the user has typed or chosen is still there, as in browsers. Only passwords, files, open sections and controls with `autocomplete="off"`, on the control or on its form, start anew, too.

#### The Back Button

The client keeps one back stack around all pages of a tab. A page does not have to contain one. Each page that comes as a push gets the animation, the back button and the back gesture of the platform, as far as its toolkit has them. A page in place belongs to the same step as the one before it: the back button leaves both at once.

- **The outermost stack:** If the outermost element of a page is the stack of the dialect, such as `<NavigationStack>`, it stands for the client's stack, and there is no second one. Its title and its `style` apply to this page only. It can also be inside of a `<WebForm>`, a `<Group>` or another element that shows nothing itself. The `style` of such an element applies to this page only, too. The client decides this when the stack comes. What a script later puts next to the stack, such as a message that the data is saved, stands above or below what the stack shows, under the bar, and the stack goes on as before. So nobody who is typing loses the keyboard. After a reload, the markup counts again, and a message that is in it stands above the bar. To have it at the same place every time, put it into the stack or into an overlay. The first page has a bar only if it contains a stack, as in a native app.
- **Stacks further inside:** A page can have more of them, for example one in each `<Tab>` or in a column. Each one shows its own children.
- **A view that a link opens** from its `template="destination"`, if it has no address, or an element with `navigationDestination(isPresented:destination:)` in its `style`, is a part of its page. It is disabled with everything around the element, and it has the `lang` and `dir` of the page. From the `style` of the stack and of what is around it, or else of `<body>`, it gets what the toolkit hands to a view in a stack, for example the font, the tint and the styles of buttons. It gets no padding, no background, no title and no toolbar. For those, give the view a `style` of its own. What a sheet, a popover or a cover shows also has `disabled`, `lang` and `dir` from around its element.
- **Where the next page appears:** If it has a stack at the same place, it appears in that stack, and everything around the stack stays on the screen. Two stacks are at the same place if they have the same `id`. If one of them has none, they are if the same tags and tab values are around them. Every other page takes the whole screen, also the place of the tabs. As a push, it covers them. Nobody can use a covered page, and a screen reader does not find it. In place, it takes them off the screen, and they are there again with all their stacks when the history leads back to them.
- **Several stacks:** The one that the user has just used counts: the one with the link, otherwise the one in the selected tab, otherwise the first one. "Back" in a stack leads to the page that it showed before. The other stacks stay as they are.
- **The selected tab** stays selected, unless the next page selects another one than the page before, or does not have this tab. A script on the next page finds it selected, and hears no `change` for that. This also counts for `replace` and `popToRoot` (§7.2), and for a step through the history. But if a script or the app goes to a page in the stack of another tab, and the selected one shows another page, the tab with this page comes. If other pages are in front of it in its stack, they go off, and a step forward brings them back. If a page without tabs was there in between, the user finds the tab selected in which they have left the page.
- **A page that comes back** through the history appears where it was. If that place is gone, it takes the whole screen.
- **On a sheet or a cover,** a stack is always one of its own. Its `style` applies to the whole stack, for example a transition. A page in place stays in the sheet. As a push, it appears there if it has a stack at the same place. Otherwise the sheet closes, with all that are below it. As another sheet or cover, it opens in front of this one (§7.2).

```vml
<TabView>
  <Tab title="Inbox" value="inbox"><NavigationStack><List>…</List></NavigationStack></Tab>
  <Tab title="Settings" value="settings"><NavigationStack><Form>…</Form></NavigationStack></Tab>
</TabView>
```

If a mail opens with the same two tabs, it appears in the stack of the inbox, and the user can still go to the settings. If it opens without tabs, it covers them.

#### Links to Other Websites

An app shows only its own sites: the site of the first address that it opens, and those that its developer adds. All of them use `https`. Every other website opens in the browser of the system, where the user sees its address.

| | Leads to one of the app's own sites | Leads to another website |
|---|---|---|
| `<Link destination="…">`, also inside `<Text>` | Opens in the browser | Opens in the browser |
| `<NavigationLink destination="…">` | Stays in the app | Opens in the browser |
| A `<WebForm>` with `method="get"` | Stays in the app | Opens in the browser, but only right after a tap |
| A `<WebForm>` with `method="post"` | Stays in the app | The app sends the data. If the other website answers with a redirect to one of the app's own sites, the app shows that page. If the redirect leads elsewhere, the browser opens that address, but only right after a tap. If the other website answers with a file, the user gets it (§7.5). A page that it answers with itself is not shown, and the console says so |
| `window.location`, a redirect | Stays in the app | Opens in the browser, but only right after a tap |
| `window.open` | Opens a new window of the app, but only right after a tap | Opens in the browser, but only right after a tap |

One tap is only good for one of them. After `window.open`, a page needs another tap to open the browser, a second window, a file (§7.5), a picker for files or the share sheet (§6.4).

A link needs no attribute for this. A device without a browser, such as an Apple TV, shows the address instead.

### 7.2 Presentation Hints

The developer says how the next page opens, as in a native app. Nobody guesses it:

- none (default): in place, as a new entry of the history, without an animation (§7.1)
- `push` (a page of its own on the stack, with the animation of the platform). A `<NavigationLink>` has this one by itself
- `sheet` / `fullScreenCover` (present destination modally while syncing dismissal back to history). From a page that is on a sheet or a cover itself, the next one opens in front of that. When the user closes it, the first one is there again, with everything that they have typed on it
- `popToRoot` (the user is at the start again: all other pages go, and there is no way back to them)
- `replace` (in place, and the entry before goes from the history). `location.replace()` and `history.replaceState()` do this

A script says it with the types of a view transition, a function of the web ([CSS View Transitions, Level 2](https://drafts.csswg.org/css-view-transitions-2/)):

```js
// "New order" opens another screen
document.startViewTransition({
  types: ["push"],
  update: () => router.push("/orders/new")
});

// "Next" shows another order on this one
router.push("/orders/43");
```

- **The names** are `push`, `sheet`, `fullScreenCover` and `popToRoot`, with exactly these letters. If there are several of them, the first one counts. All other types belong to the page, for example to its stylesheet in a browser. Without one of the four, the next page comes in place.
- **It counts for the next page only:** the first one that the page opens until the promise of `update` has settled, with `pushState`, `location.href`, a form or a link. So a router can load something first. It counts more than what a link means by itself. A place on the page, such as `#prices`, is never a push.
- **A router can also call `pushState` first,** and start the transition when it has loaded the next page. [TanStack Router](https://tanstack.com/router) does that: `navigate({ to: "/orders/new", viewTransition: { types: ["push"] } })`. The page opens in the same way, unless the user has done something else on the page in the meantime.
- **In a browser,** the same code animates the change, if the stylesheet of the page says how. A native app has the animation of its platform instead, and nothing else moves.

### 7.3 Deep Links, Multi-Window & State Restoration

- **Deep Links / Universal Links:** Native clients validate incoming URLs (only the app's own sites, rejecting path traversal and dangerous schemes) before navigating the active tab.
- **Multi-Window (`window.open`):** On platforms supporting multi-window scenes (macOS, iPadOS, iOS, visionOS), `window.open(url, target, features)` SHOULD open a secondary scene/window; on single-window platforms (tvOS, watchOS), it MUST gracefully fall back to in-place navigation or a host callback. The `target` of a form works in the same way (Section 6.5). A name such as `print` means one window: the first address opens it, and all later ones with this name come into it and bring it to the front, as long as it is open. `_blank` is a new window each time. The app gets the text of `features`, such as `width=400,height=600`, exactly as the script has written it, and decides how a new window looks. A window that is there already stays as it is. `window.close()` closes a window that was opened like this, and no other one, unless the app allows it.
- **State Restoration:** The system ends an app that waits in the background when it needs the memory. When the user comes back, a window has its whole history again, as in a browser: every page is there with what the user has typed, and each scroll view is where it was. Only the page in front loads at once, and every other one when the user goes back to it. Its scripts start anew, so a page has to be able to load at any address at which it can be. For a script, `history.length`, `history.state` and `sessionStorage` are as before.
  - What the user has typed follows the rules for a page that the app builds again (Section 7.1). A password never comes back, and neither does a control whose `autocomplete` has `off`, `current-password`, `new-password`, `one-time-code` or a name that starts with `cc-`, such as `cc-number`. So `autocomplete` also keeps a secret off the disk.
  - A window saves at most 64 KB. If there is more, `sessionStorage` goes before the addresses and the states of the pages, and it goes as a whole. So a page MUST NOT count on it to be there.
  - Another device only gets the address and the title of the page in front (`NSUserActivity`). Only pages of the app's own sites come back.

### 7.4 Leaving a Page

A page can ask before the user leaves it, for example while a form is filled in but not saved. As on the web, it cancels the event `beforeunload`:

```js
const form = document.querySelector("WebForm");
const ask = (event) => event.preventDefault();

form.addEventListener("input", () => window.addEventListener("beforeunload", ask));
form.addEventListener("submit", () => window.removeEventListener("beforeunload", ask));
```

The app then asks whether to leave the page, in the language of the user. The words come from the app, and a page cannot change them, as in a browser. If the user wants to stay, nothing happens.

The app only asks if the page goes off the screen. A page that another one covers is still there below, as it was (§7.1). So unlike in a browser, a `<NavigationLink>` asks nothing:

| What happens | The app can ask |
|---|---|
| The user goes back, by one page or by several, or closes a sheet or a cover that a link has opened. A script calls `history.back()` | Yes |
| Another page comes in place of this one (§7.1): after a link or a form, after `location.href` or `location.replace()`, after a deep link, or with the hints `replace` and `popToRoot` (§7.2) | Yes |
| The user or a script loads the page again | Yes |
| The window closes, or the user quits the app | Yes, also for covered pages |
| Another page covers this one: after a `<NavigationLink>`, or with the hints `push`, `sheet` and `fullScreenCover` | No |
| The user chooses another tab | No |
| The page stays: a script calls `pushState`, also with the hint `popToRoot`, a link leads to a place on the page, or opens the browser | No |

- **What the page hears:** As in a browser, `beforeunload` comes each time before another page takes the screen, before anything is sent to the server, and before the window closes, also when nobody is asked. So a page also hears it before the server answers with a file (§7.5), and then stays. After a yes, nobody is asked again when the answer comes.
- **The way back:** After a yes, the page is still in the history. When the user comes back to it, everything is there that they have typed.
- **Not without the user:** The app only asks if the user has done something on this page, such as a tap or a key. It asks once, for all pages that would be lost. If the page does not answer within one second, the app goes on. So no page can hold the user.
- **Listen only while there is something to lose,** as in the example. While a page listens, the app has to ask it before anything moves. So on the way back, the page no longer follows the finger, and a sheet springs back. Where only the system can ask, as when a window closes on an iPad, it does so whenever the page listens.
- **A sheet that a modifier has opened is no page.** Nobody asks when the user closes it. In SwiftUI, the page holds it with `interactiveDismissDisabled(attr(isChanged, false))`, and has a button that closes it.
- **A system can end an app without a question,** as a phone does in the background. So a page that must not lose anything also saves a draft when it hears `visibilitychange`, as on the web.

[Section 9.5 of the client specification](https://github.com/fyre-project/client-spec/blob/main/SPEC.md#95-leaving-a-page) says what the engine and the client do for this.

### 7.5 Files From a Server

A server can answer with a file instead of a page. Then the user gets the file, and the page stays as it is. A link or a form needs no attribute for that:

```vml
<NavigationLink destination="/invoices/42.pdf">Invoice (PDF)</NavigationLink>

<WebForm action="/export" method="post">
  <Button type="submit">Export All Invoices</Button>
</WebForm>
```

The first row that fits counts:

| The server answers with | What happens |
|---|---|
| A status of success and `Content-Disposition: attachment`, whatever the type is, also VML or HTML | The user gets the file |
| A page in VML, whatever its status is | The app shows the page |
| An error status, or HTML, which Fyre does not show | The navigation fails (§5.3) |
| Everything else, such as a PDF, a picture, a ZIP, a text or JSON, also with an unknown type | The user gets the file |

- **What the user sees:** A browser shows a PDF, a picture or a text in its window. An app has no window for that. So the file opens in the preview of the system. On an iPhone, an iPad and a Vision Pro, the user can save or share it from there. On a Mac, a file with `attachment` opens the dialog in which the user chooses a place instead. If a file takes longer, the user sees how much of it is there, and can cancel. An Apple TV and an Apple Watch have no place for files, and only say so. An app can also show files in its own way.
- **What the page hears:** When the file comes, nothing. It has only heard `beforeunload` before the request, as before every other page (§7.4). The page does not learn whether the user has saved the file. The link does not change while the file loads.
- **Only after a tap:** A script can start a file, too, for example with `location.href = "/export.csv"`, but only right after a tap, and one for each tap.
- **The name** stands in the header, as in `Content-Disposition: attachment; filename="invoice-42.pdf"`. Without it, the last part of the address counts. The app leaves out what could deceive the user.
- **Other websites:** If a link or a redirect leads to another website, the browser opens it, also if there is a file (§7.1). To keep the user in the app, the server sends the file itself.
- **A file that a script has made** goes to the user with `fyre.files.save` (§6.4).

[Section 9.6 of the client specification](https://github.com/fyre-project/client-spec/blob/main/SPEC.md#96-files-from-a-server) says what the engine and the client do for this.

---

## 8. Accessibility, Focus & Layout Geometry Backchannel

### 8.1 WAI-ARIA Mapping

VML elements support standard WAI-ARIA attributes across all dialects:

| Attribute | Meaning |
|---|---|
| `role` | Standard WAI-ARIA semantic role (`button`, `link`, `heading`, `banner`, `navigation`, `main`, `complementary`, `contentinfo`, `img`, `alert`, `status`, `search`, `tab`, `tablist`, `tabpanel`, `dialog`, `alertdialog`, `list`, `listitem`, `menuitem`, `region`, `checkbox`, `radio`, `switch`, `slider`, `progressbar`, `textbox`, `none`/`presentation`). *(Use `role="banner"` for landmark headers or `role="heading"` for section headings.)* |
| `aria-label` | Accessible label overriding or supplementing visual text. |
| `aria-description` | Accessible extended description / help text *(standard WAI-ARIA)*. |
| `aria-hidden="true\|false"` | Hides subtree from assistive technology. |
| `aria-live="off\|polite\|assertive"` | Live-region announcement politeness (`role="alert"` implies `assertive`; `role="status"` implies `polite`). |
| `aria-level="1..6"` | Heading level when `role="heading"`. |
| `aria-checked`, `aria-selected`, `aria-expanded`, `aria-disabled` | Interactive state traits mirrored to VoiceOver / TalkBack. |
| `aria-valuenow`, `aria-valuemin`, `aria-valuemax`, `aria-valuetext` | Accessible range value reporting. |

### 8.2 Focus Management

- A script can move the focus to every control and every link with `element.focus()`, and take it away with `element.blur()`. When the user moves it, the page hears `focus` and `blur`. Where a system gives a control no focus, nothing moves on the screen, but the element is still `document.activeElement`. So it is with a button or a link on an iPhone and an iPad, and on a Mac unless the user has turned on "Keyboard navigation" in the system settings.
- `element.focus()` also moves the cursor of a screen reader to the element. The page does not hear where the user moves that cursor, because in a browser that is no focus either.
- **`autofocus`** works as in browsers: as soon as a page is there, the first element with this attribute that can have the focus gets it, and the page scrolls until it is in sight. It can also be one that a script adds later. That only happens once on each page, and not if something else has the focus already, or if the address names a place on the page, such as `/orders#today`. After "back", a page that has waited is as the user has left it. One that is built again is a new page.
- Clients MUST guard synchronous focus transfer between two inputs so an outgoing blur never clobbers an incoming focus target.

### 8.3 Renderer Geometry Backchannel

Because headless web engines like Crane do not perform native UI layout, native clients report measured layout geometry back to the engine through a lock-free snapshot:

- Per-node frame (`x`, `y`, `width`, `height`), visibility (`isRendered`), paint/z-order (for `elementFromPoint` hit testing), and flattened rendered text (for `innerText`). The client measures them when the engine asks, because a script does, and not at every scroll step.
- Scroll container metrics (`offsetX`, `offsetY`, `contentWidth`, `contentHeight`, `viewportWidth`, `viewportHeight`) plus programmatic `scrollTo` and `scrollIntoView` execution.
- Viewport dimensions, scale factor, physical CSS Environment Variables Level 1 safe-area insets (`safe-area-inset-top`, `safe-area-inset-right`, `safe-area-inset-bottom`, `safe-area-inset-left`), and `keyboard_height` (RTL-safe, exposed to CSS `env()` and `ResizeObserver` / `IntersectionObserver`).

---

## 9. VML Core Document Grammar (EBNF)

The grammar is ISO EBNF with three additions: `X?` is the same as `[ X ]`, `&( X )` says that X has to follow and is not part of the match, and `/…/` is a regular expression, in which `\p{L}` is a letter, `\p{M}` a mark on one and `\p{N}` a digit or another number, as Unicode sorts its characters. The rules that a grammar cannot say apply as well: the two tags of an element have the same name, no attribute is there twice, and text does not contain `]]>`. A page has no character below U+0020 except tab, line feed and carriage return, and an entity cannot name such a character either, nor a surrogate, U+FFFE or U+FFFF.

```ebnf
Document        = [ BOM ] , { Misc } , [ DoctypeDecl , { Misc } ] , VMLElement , { Misc } ;
Fragment        = { Misc } , Element , { Misc | Element } ;   (* An update of a part of the page, Section 2.2 *)

DoctypeDecl     = /<!doctype/i , S , DoctypeName , [ S ] , ">" ;
DoctypeName     = /([a-z][a-z0-9-]*\+)?vml/i ;         (* The dialect, unless the page fits every dialect *)

VMLElement      = "<vml" , Attributes , ">" , { Misc } , [ HeadElement , { Misc } ] ,
                  [ BodyElement , { Misc } ] , "</vml" , [ S ] , ">" ;
HeadElement     = "<head" , Attributes , ( "/>" | ">" , { HeadChild } , "</head" , [ S ] , ">" ) ;
BodyElement     = "<body" , Attributes , ( "/>" | ">" , { Node } , "</body" , [ S ] , ">" ) ;

HeadChild       = Element | RawTextElement | Misc ;   (* title, meta, link, style, script, or a lifecycle template *)
Node            = Element | RawTextElement | Text | CDATA | Misc ;

(* No markup and no entities inside *)
RawTextElement  = "<style" , Attributes , ( "/>" | ">" , /((?!<\/style[\s>]).)*/s , "</style" , [ S ] , ">" )
                | "<script" , Attributes , ( "/>" | ">" , /((?!<\/script[\s>]).)*/s , "</script" , [ S ] , ">" ) ;

Element         = "<" , Name , Attributes , ( "/>" | ">" , { Node } , "</" , Name , [ S ] , ">" ) ;
Attributes      = { S , Attribute } , [ S ] ;
Attribute       = AttributeName , [ [ S ] , "=" , [ S ] , AttrValue ] ;   (* Without a value: Section 3.4 *)
AttrValue       = '"' , { /[^<&"]+/ | EntityRef } , '"'
                | "'" , { /[^<&']+/ | EntityRef } , "'" ;
Text            = ( /[^<&]+/ | EntityRef ) , { /[^<&]+/ | EntityRef } ;

Name            = /[\p{L}_:][\p{L}\p{M}\p{N}_:.\-]*/ ;    (* Case-sensitive. A colon is a sign like the others *)
AttributeName   = /[^ \t\r\n"'<>\/=\x00-\x1f\x7f-\x9f]+/ ;   (* Every sign that does not end it *)
EntityRef       = "&amp;" | "&lt;" | "&gt;" | "&quot;" | "&apos;"
                | /&#[0-9]+;/ | /&#x[0-9A-Fa-f]+;/ ;

Comment         = "<!--" , /((?!--).)*/s , "-->" ;
CDATA           = "<![CDATA[" , /((?!]]>).)*/s , "]]>" ;
Misc            = Comment | PI | S ;
PI              = "<?" , Name , [ S , /((?!\?>).)*/s ] , "?>" ;   (* Without a declaration of a DTD *)
S               = /[ \t\r\n]+/ ;
BOM             = /\ufeff/ ;
```

A page, here with a view that the app has registered under a name of its own (Section 15.1):

```vml
<!doctype swiftui+vml>
<vml >
  <head><?print wide?></head >
  <body >
    <Profilübersicht @click="open = !open" #item :key="a" [title]="t">Grüße &#9;</Profilübersicht >
  </body >
</vml >
```

A part of a page can have several elements:

```vml
<?refresh?>
<Text>One</Text>
<Text>Two</Text>
```

Text directly in `<vml>` or `<head>` does not stop the page, although the grammar has none there. It is not shown, and the console says so, with the first words of the text.

---

# Part II — SwiftUI Dialect Profile (`text/swiftui+vml`)

Part II defines the SwiftUI vocabulary, `style="..."` modifier language, slot resolution, and multi-platform availability rules layered on top of Part I.

---

## 10. Elements, Attributes & Value Types

### 10.1 Element Naming

Element names MUST match their exact PascalCase SwiftUI type names (e.g., `<Text>`, `<VStack>`, `<NavigationStack>`, `<RoundedRectangle>`, `<GlassEffectContainer>`, `<TabSection>`, `<RealityView>`).

### 10.2 Attribute Value Types

An attribute holds data, never code: no leading dot, no call such as `.degrees(45)`, no list in brackets with Swift values, and no range such as `0...1`. So every framework can write it, and a page for one client is easy to read for another one. Only `style` and stylesheets have the syntax of SwiftUI (Section 11). A client MUST ignore a value that it cannot read, as if the attribute were missing, and SHOULD say in the console which form is right (`FYRE-ATTR-001`).

1. **Strings:** Quoted attribute values (`"..."` or `'...'`).
2. **Finite Numbers:** Decimal integers or floating-point numbers (`"12"`, `"0.5"`, `"-8.5"`). Non-finite values (`NaN`, `Infinity`, `-Infinity`) and hex floats MUST be rejected with a warning diagnostic and safe default fallback.
3. **Booleans:** Follow Section 3.4 (presence booleans vs. explicit `"true"` / `"false"`).
4. **Names:** The name of a value in SwiftUI, without a leading dot: `alignment="leading"`, `role="destructive"`. ASCII whitespace around it does not count.
5. **Several values:** Names, colors and numbers have a comma between them: `axes="horizontal,vertical"`, `colors="red,#0a84ff"`. A space after the comma is fine. Where SwiftUI has a name for all of them, it counts too: `axes="all"`.
6. **Colors:** A name (`red`, `accentColor`), or a color as CSS writes it (`#ff000080`, `rgb(255 0 0)`).
7. **Points and angles:** A point in a view is a name or two numbers, `center="topLeading"` or `center="0.5,0"`. An angle is a number of degrees, `angle="45"`.
8. **Values with parts:** Each part has an attribute of its own, with the name of the value and a colon in front: `corners="concentric" corners:minimum="8"`, `selectionRange:min="1"`, `timerInterval:start="2026-12-24T18:00"`. There is no second form without the colon.
9. **Lists of values with parts:** JSON, with the names of SwiftUI: `stops='[{"color": "red", "location": 0}]'`.
10. **Ranges:** Both ends are attributes of their own. Numeric range controls (`<Slider>`, `<Stepper>`, `<Gauge>`) and date pickers have `min` and `max`, as in HTML. Inverted bounds MUST be normalized safely with a warning diagnostic.
11. **Reserved Dialect Attributes:**
   - `id` — Stable element identity (maps to SwiftUI `.id(...)` except on `<NavigationStack>` where `.id` must not tear down navigation state).
   - `tag` — Selection identity (`.tag(...)`) for `<Picker>`, `<TabView>`, `<List>` and `<Table>`: the value that the control gets when the user picks this choice or row. Without a `tag`, a choice of a `<Picker>` has its text as its value, and a row has its `id`. A `<Tab>` has no `tag`: its value is its `value`, and without one its `id`. Only the attribute counts, and not a `tag(...)` in a style, because a style never changes what a page sends.
   - `template` — Declares the element as a named slot child (Section 12) or `<head>` lifecycle template (Section 5.3).
   - `style` — SwiftUI view modifier chain (Section 11).
   - `role` — On `<Button>` (`destructive`, `cancel`, `close`, `confirm`) and `<Tab>` (`search`, and `prominent` from OS 27 on) it is the role of SwiftUI. A `<Button>` with a role and no children has the label that the system gives the role. VoiceOver already knows that these are a button and a tab. On every other element it is the ARIA role (Section 8.1).
   - `action` — On `<Button>`, a local offline lifecycle action (`retry`, `reload`, `back`) inside `<head>` lifecycle templates only (Section 5.6). On `<WebForm>`, the address that gets the data (Section 6.5).
   - `context` — Dynamic lifecycle context binding (`errorMessage`, `statusCode`, `failedURL`) inside `<head>` lifecycle templates only (Section 5.6).

---

## 11. The `style` Attribute & Modifier Grammar

### 11.1 Canonical Modifier Separators (Resolving VML 1.0's Contradiction)

VML standardizes on **two equivalent, unambiguous top-level separators** inside `style="..."`:

1. **Dot-Chaining (Swift-native, RECOMMENDED):**
   ```vml
   <Text style="font(.title).bold().foregroundStyle(.blue).padding(.horizontal, 12)">Hello</Text>
   <Text style=".font(.title).bold().padding(8)">Leading dot also valid</Text>
   ```
2. **Semicolon Separation (CSS-familiar):**
   ```vml
   <Text style="font(.title); bold(); foregroundStyle(.blue); padding(.horizontal, 12)">Hello</Text>
   ```

- **Top-level comma separation** (`style="font(.title), bold()"`, which appeared inconsistently in VML 1.0 examples) is **DEPRECATED and non-conforming** in VML because commas separate modifier arguments.
- **Whitespace is permissive:** Spaces and newlines around `(`, `)`, `,`, `:`, `;`, and `.` are permitted (reversing VML 1.0 §6.2's brittle whitespace restrictions). A line break alone does not separate two modifiers, because it is read as a space.

### 11.2 Modifier Application Order & Context-Specific Modifiers

Modifiers execute left-to-right, with one exception. On views with SwiftUI context-specific modifier overloads (`<Text>`, `<Image>`, `<AsyncImage>`, and `Shape` elements such as `<Circle>`, `<Rectangle>`, `<RoundedRectangle>`, `<Capsule>`, `<Ellipse>`, `<UnevenRoundedRectangle>`):

- Context-specific modifiers (e.g., `bold()`, `italic()` on `<Text>`; `resizable()`, `renderingMode(...)` on `<Image>`; `fill(...)`, `stroke(...)`, `trim(...)` on shapes) run **before** general `View` modifiers (e.g., `padding(...)`, `background(...)`, `frame(...)`), wherever they are written. Each of the two groups keeps its order. This does not depend on stylesheets ([VSS, Section 11](https://github.com/fyre-project/vss-spec/blob/main/SPEC.md#11-dialect-post-processing-contracts)).
- If a context-specific modifier does not exist for the element, the client MUST emit a diagnostic warning (`FYRE-MOD-003`) and skip it without crashing.

### 11.3 Expressions Inside `style="..."`

1. **Literals:** Double-quoted strings (`"Hello"`), single-quoted strings (`'Hello'`, convenient inside double-quoted attributes), integers, finite floats, `true`, `false`, `nil`. Swift string interpolation (`"\(...)"`) is forbidden and rejected cleanly.
2. **Member Chains & Initializers:** `.blue.opacity(0.5)`, `Color.red`, `SwiftUI.Alignment.leading`, `EdgeInsets(top: 0, leading: 16, bottom: 0, trailing: 16)`, `.linearGradient(colors: [.blue, .purple], startPoint: .top, endPoint: .bottom)`, `.rect(cornerRadius: 12, style: .continuous)`.
3. **Arrays, Tuples & Ranges:** `[.red, .blue]`, `(x: 0, y: 1, z: 0)`, `0...100`, `1..<5`.
4. **Key Paths:** `\.colorScheme`, `\EnvironmentValues.locale`.
5. **CSS Color & Angle Shorthands:** `#RGB`, `#RGBA`, `#RRGGBB`, `#RRGGBBAA`, `rgb(r, g, b)`, `rgba(r, g, b, a)`, `hsl(h, s%, l%)`, `hsla(h, s%, l%, a)`, and `45deg` (equivalent to `.degrees(45)`).
6. **One-Way Attribute Reads (`attr(...)`):**
   - Syntax: `attr(name)`, `attr(name, fallback)`, `attr(name type(number))`, `attr(name type(number), fallback)`.
   - Types: `string`, `number`, `integer`, `length`, `angle`, `color`, `boolean`, `ident`. In a stylesheet they can also be written as in CSS, with angle brackets (`type(<number>)`). [VSS, Section 8.3](https://github.com/fyre-project/vss-spec/blob/main/SPEC.md#83-attr-dom-attribute-substitution-vss-core) says what each of them does, and what happens without a type. The attribute holds data here, too: `align="leading"` for `multilineTextAlignment(attr(align type(ident)))`, `tint="#ff0000"` or `tint="red"` for `type(color)`, `turn="45"` for `type(angle)`.
   - Reads an attribute on the **same element only** (never ancestors/siblings) as a **strictly one-way downward read** (e.g., `padding(attr(data-pad, 14))`, `sheet(isPresented: attr(showSheet), content: :details)`, `searchable(text: attr(query))`). If the attribute is missing or does not fit the type, the `fallback` is used. Without one, the modifier is skipped with a warning.
   - When a SwiftUI modifier internally takes a `Binding<T>` (such as `.sheet(isPresented:)` or `.searchable(text:)`), its adapter reads the DOM attribute one-way and its setter ONLY dispatches standard upward DOM events (`dismiss`, `input`, `change`) — NEVER mutating the DOM attribute client-side (Section 6.3).
7. **Template Slot References (`:slotName`):**
   - Canonical syntax: `:slotName` (e.g., `overlay(alignment: .topTrailing, content: :badge)`).
   - Clients SHOULD also accept bare identifier `slotName` (`content: badge`) for backward compatibility with existing Fyre templates.
8. **Disallowed Constructs:** Two-way `$`-prefixed binding syntax, Swift declarations (`struct`, `func`, `let`, `var`), control flow (`if`, `for`, `switch`), `@attribute` annotations, and trailing closures (`padding(8) { ... }`) MUST be rejected cleanly with a syntax diagnostic (`FYRE-MOD-004`).

### 11.4 SwiftUI `style` Grammar (EBNF)

`TokenDecl`, `reset` and `VarCall` mean the same as in a stylesheet ([VSS](https://github.com/fyre-project/vss-spec/blob/main/SPEC.md), Sections 7.3 and 8).

```ebnf
Style           = WS? , [ StyleItem , { StyleSep , StyleItem } , StyleSep? ] , WS? ;
StyleSep        = WS? , ";" , WS? ;
StyleItem       = TokenDecl | "reset" | VarCall | Chain ;     (* A VarCall that holds a whole chain *)
TokenDecl       = "--" , CssName , WS? , ":" , TokenValue ;
TokenValue      = { /[^;"'()[\]{}]+/ | StringLit | "(" , TokenValue , ")" | "[" , TokenValue , "]" | "{" , TokenValue , "}" } ;
Chain           = [ "." ] , ModCall , { WS? , "." , WS? , ModCall } ;
ModCall         = IDENT , WS? , "(" , WS? , [ ArgList ] , WS? , ")" ;

ArgList         = Arg , { WS? , "," , WS? , Arg } , [ WS? , "," ] ;
Arg             = [ IDENT , WS? , ":" , WS? ] , Expr ;

Expr            = RangeExpr ;
RangeExpr       = PostfixExpr , [ WS? , ( "..." | "..<" ) , WS? , PostfixExpr ]
                | ( "..." | "..<" ) , WS? , PostfixExpr ;
PostfixExpr     = PrimaryExpr , { WS? , "." , WS? , IDENT , [ WS? , "(" , WS? , [ ArgList ] , WS? , ")" ] } ;

PrimaryExpr     = SlotRef
                | AttrCall
                | VarCall
                | KeyPath
                | CssColor
                | AngleDeg
                | Number
                | StringLit
                | BoolLit
                | "nil"
                | ArrayLit
                | TupleOrGroup
                | MemberLead
                | FuncCall
                | IDENT ;

SlotRef         = ":" , IDENT ;
AttrCall        = "attr" , WS? , "(" , WS? , CssName ,
                  [ WS , "type(" , WS? , AttrType , WS? , ")" ] ,
                  [ WS? , "," , WS? , Expr ] , WS? , ")" ;
VarCall         = "var" , WS? , "(" , WS? , "--" , CssName , [ WS? , "," , WS? , Expr ] , WS? , ")" ;
AttrType        = "string" | "number" | "integer" | "length" | "angle"
                | "color" | "boolean" | "ident" ;
KeyPath         = "\" , [ IDENT ] , "." , IDENT , { "." , IDENT } ;
CssColor        = /#([0-9A-Fa-f]{8}|[0-9A-Fa-f]{6}|[0-9A-Fa-f]{3,4})(?!\w)/
                | ( "rgb" | "rgba" | "hsl" | "hsla" ) , "(" , WS? , ColorPart , { WS? , "," , WS? , ColorPart } , WS? , ")" ;
ColorPart       = Number , [ "%" ] | AttrCall | VarCall ;
AngleDeg        = Number , "deg" ;
MemberLead      = "." , IDENT , [ WS? , "(" , WS? , [ ArgList ] , WS? , ")" ] ;
FuncCall        = IDENT , WS? , "(" , WS? , [ ArgList ] , WS? , ")" ;
ArrayLit        = "[" , WS? , [ Expr , { WS? , "," , WS? , Expr } ] , WS? , "]" ;
TupleOrGroup    = "(" , WS? , ArgList , WS? , ")" ;
StringLit       = /"([^"\\\r\n]|\\.)*"/ | /'([^'\\\r\n]|\\.)*'/ ;
Number          = /[-+]?([0-9]+(\.[0-9]+)?|\.[0-9]+)/ ;
BoolLit         = "true" | "false" ;

IDENT           = /[A-Za-z_]\w*/ ;
CssName         = /[A-Za-z_][\w-]*/ ;
WS              = /[ \t\r\n]+/ ;
```

Parsers MUST enforce bounded nesting depth (RECOMMENDED: 64) and bounded AST node count (RECOMMENDED: 1,024 nodes per `style` attribute).

---

## 12. Templates & Named Slots

### 12.1 Direct-Child Scoping

- A child element with `template="slotName"` is **not** rendered as part of its parent's default child flow; instead it supplies `@ViewBuilder` content for the parent element or a modifier attached to the parent element.
- Resolution is strictly scoped to **direct children** of the enclosing element.
- Unreferenced templates are silently ignored (never rendered inline).
- Missing referenced slots MUST emit a warning diagnostic (`FYRE-TAG-003`) and render `EmptyView()`.

### 12.2 Standard View & Modifier Slots

Children without a `template` attribute belong to `content`. An element without that slot puts them into `label`, and `<Label>` puts them into `title`.

| Host Element / Modifier | Standard Slot Names |
|---|---|
| `<ControlGroup>`, `<DisclosureGroup>`, `<GroupBox>`, `<LabeledContent>`, `<Menu>`, `<Picker>`, `<Tab>`, `<ToolbarItemGroup>` | `label`, `content` |
| `<Section>` | `header`, `footer`, `content`. In a `<Table>`, a section has no `footer`, as in SwiftUI. |
| `<TabSection>` | `header`, `content` (`<Tab>` elements). A header that is only text is the attribute `title` |
| `<NavigationSplitView>` | `sidebar`, `content`, `detail` |
| `<NavigationLink>` | `label`, `destination` (the view that the link opens; with an address, `destination="/path"`, what the next screen shows until the page is there, see §7.1) |
| `<Table>` | `columns` (`<TableColumn>` elements), `rows` (`<TableRow>` elements). Without them, the children are sorted by their names. |
| `<Label>` | `title`, `icon` |
| `<ContentUnavailableView>` | `label`, `description`, `actions` |
| `<Gauge>` | `label`, `currentValueLabel`, `minimumValueLabel`, `maximumValueLabel` |
| `<ProgressView>` | `label`, `currentValueLabel` |
| `<Slider>` | `label`, `minimumValueLabel`, `maximumValueLabel` |
| `<ShareLink>` | `label` |
| `<SharePreview>` | `image`, `icon` |
| `searchable(text:tokens:token:)` | `token` names one element for each search token, and its `tag` says for which one, as with the choices of a `<Picker>`. A token without such an element shows its `label`. A Mac only shows the text of the element, and if one of them has none, it shows no token at all, as in SwiftUI. |
| `<AsyncImage>` | `phase.empty`, `phase.success` (containing `<AsyncImage image="true" .../>`), `phase.failure` |
| `<Model3D>`, `<RealityView>` | `phase.empty`, `phase.failure` |
| `overlay`, `background`, `safeAreaInset`, `sheet`, `fullScreenCover`, `popover`, `inspector`, `toolbar` | Referenced via `:slotName` (e.g., `overlay(alignment: .topTrailing, content: :badge)`). Multiple direct children sharing the same `template` name are collected in document order (multi-valued slots). |

A `<NavigationSplitView>` without any of these names takes its columns in the order of its children, and a `<TabView>` without `<Tab>` makes a tab of each child. Elements that never show anything do not count there: `<style>`, `<script>`, `<link>`, `<meta>` and `<title>`.

---

## 13. SwiftUI View & Modifier Catalog (OS 26 and 27)

### 13.1 Core & Modern View Catalog

| Category | Standard Elements |
|---|---|
| **Text & Typography** | `<Text>`, `<Label>`, `<TextField>`, `<SecureField>`, `<TextEditor>` (supports `rich="true"` / `format="markdown"` on iOS/macOS/visionOS 26+, see below) |
| **Images & Media** | `<Image>` (`systemName`, `name`, `variableValue`, `decorative`), `<AsyncImage>` (`url`, `scale`, phase templates), `<VideoPlayer>` (`url`, see below) |
| **Layout Containers** | `<VStack>`, `<HStack>`, `<ZStack>`, `<LazyVStack>`, `<LazyHStack>`, `<Grid>`, `<GridRow>`, `<LazyVGrid>`, `<LazyHGrid>`, `<ViewThatFits>`, `<ScrollView>` (`axes`, `showsIndicators`, `scrollPosition`), `<Group>`, `<Spacer>`, `<Divider>`, `<EmptyView>` |
| **Collections & Tables** | `<List>`, `<Form>`, `<Section>`, `<DisclosureGroup>`, `<GroupBox>`, `<LabeledContent>`, `<Table>`, `<TableColumn>`, `<TableRow>`, `<ControlGroup>` |
| **Navigation & Tabs** | `<NavigationStack>`, `<NavigationSplitView>` (`columnVisibility`, `preferredCompactColumn`), `<NavigationLink>`, `<TabView>`, `<Tab>` (`title`, `value`, `systemImage`, `image`, `badge`, `role`), `<TabSection>` (`title`), `<HSplitView>`, `<VSplitView>` |
| **Liquid Glass (OS 26+)** | `<GlassEffectContainer spacing="...">` (not on visionOS) |
| **Controls & Pickers** | `<Button>`, `<Toggle>`, `<Slider>` (`min`, `max`, `step`), `<Stepper>` (`format` and `currencyCode` as for a `<TextField>`), `<Picker>`, `<DatePicker>`, `<MultiDatePicker>`, `<ColorPicker>`, `<PhotosPicker>` (see below), `<Menu>` (`primaryAction`, Section 6.2), `<Link>`, `<HelpLink>` and `<SettingsLink>` (macOS, see below), `<ShareLink>`, `<PasteButton>` (`supportedContentTypes`, such as `png,pdf` or `com.adobe.pdf`), `<EditButton>` (iOS, iPadOS and visionOS), `<RenameButton>` (runs the `renameAction` on it or on a view around it), `<SignInWithAppleButton>` (see below), `<TextFieldLink>` |
| **Forms** | `<WebForm>` (Section 6.5) around any of these controls. `<Form>` only arranges rows |
| **Indicators & States** | `<ProgressView>`, `<Gauge>`, `<ContentUnavailableView>` |
| **Shapes & Graphics** | `<Color>`, `<Circle>`, `<Rectangle>`, `<RoundedRectangle>`, `<UnevenRoundedRectangle>`, `<Capsule>`, `<Ellipse>`, `<ContainerRelativeShape>` (the shape that `containerShape` gives to a view around it), `<Path>`, `<ConcentricRectangle>` (OS 26), `<ButtonBorderShape>`, `<TextInputBorderShape>` (OS 27) (see below), `<LinearGradient>` (`startPoint`, `endPoint`), `<RadialGradient>` (`center`, `startRadius`, `endRadius`), `<AngularGradient>` (`center`, and `angle` or `startAngle` with `endAngle`), `<EllipticalGradient>` (`center`, `startRadiusFraction`, `endRadiusFraction`), `<MeshGradient>` (`width`, `height`, `points` or `bezierPoints`, `colors`, `background`, `smoothsColors`, `colorSpace`) |
| **Toolbars** | `<ToolbarItem>`, `<ToolbarItemGroup>`, `<ToolbarSpacer>` (`sizing="flexible"` or `"fixed"`; iOS and macOS 26), `<ToolbarTitleMenu>`. The first three have a `placement`, as in SwiftUI. On a Mac, `placement="accessoryBar"` is a bar of its own below the toolbar, for all items with the same `placement:id` |
| **3D** | `<RealityView>` (iOS, macOS, visionOS, and tvOS 26), `<Model3D>` (visionOS) |

- **Gradients:** The first four take their colors from `colors="red,blue"` or from `stops='[{"color": "red", "location": 0}, {"color": "blue", "location": 0.5}]'`. A left-out attribute means `startPoint="leading"`, `endPoint="trailing"`, `center="center"`, `startRadius="0"`, `endRadius="100"`, `angle="0"`, `startAngle="0"`, `endAngle="360"`, `startRadiusFraction="0"` and `endRadiusFraction="0.5"`. A `<MeshGradient>` needs width × height points as JSON, such as `[[0, 0], [1, 0], [0, 1], [1, 1]]`, and as many colors. `bezierPoints` is a JSON list of objects with `position`, `leadingControlPoint`, `topControlPoint`, `trailingControlPoint` and `bottomControlPoint`, each of them two numbers. `colorSpace` is `device` or `perceptual`.
- **Grids:** `columns` of a `<LazyVGrid>` and `rows` of a `<LazyHGrid>` are JSON. Each item has a `size`, and if wanted `spacing` and `alignment`: `[{"size": {"fixed": 80}}, {"size": "flexible"}, {"size": {"adaptive": {"minimum": 120, "maximum": 200}}, "spacing": 8, "alignment": "leading"}]`. `{"flexible": {"minimum": 50}}` works, too.
- **`<TextEditor rich="true">`** has Markdown as its `text`, and shows it with its formats. There are five: bold, italics, strikethrough, code and links. The client takes every other format out of a text as soon as the user pastes it or chooses it in a menu of the system, such as an underline, a color, or a font and its size. So what the user sees is what the page gets. A font that the page gives the whole editor (`style="font(.title)"`) stays. Headings, lists, tables and HTML are only characters there.
  - What the user types is never a mark. The client puts a `\` in front of each character that would mean something at its place, and of no other: `5*3*2` becomes `5\*3\*2`, and `5 * 3` stays. Inside of code it adds nothing. If a mark would not count next to a letter, the letter becomes a number: `&#97;**(b)**`.
  - The editor shows no pictures. Of `![a map](/map.png)`, it shows the words. The client keeps the picture for as long as they are there, also when the user moves them, and what the user changes inside of them changes the description.
  - `selectionStart`, `selectionEnd` and `maxlength` count the characters of the Markdown.
  - The page can write its Markdown in any way, such as `__a__` for `**a**`. `value` stays like that until the user changes the text.
- **`<SignInWithAppleButton>`** has the attributes `type` (`signIn`, `signUp`, `continue`), `requestedScopes` (`fullName,email`), `nonce` and `state`. When the user has decided, it sends one event: `success` with `{"authorization": {"code", "id_token", "state"}, "user": {"name": {"firstName", "lastName"}, "email"}}`, as Apple's JavaScript library has it, or `failure` with `{"error"}`. Clients MUST NOT log any of these values.
- **`<VideoPlayer>`** is SwiftUI's `VideoPlayer` with the video at `url`. Its children lie over the video. The video is one file, such as MP4 or MOV, from a server that sends byte ranges, or a stream (HLS). Its address follows the rules of an image: `https` outside the network of the user. The same goes for each address in the playlists of a stream, and what happens after a redirect is in the client specification ([client-spec, Section 10.2](https://github.com/fyre-project/client-spec/blob/main/SPEC.md#102-asynchronous-media-fyreimageloader--asyncimage)). A stream with FairPlay does not play. An Apple Watch loads the whole file first, once the element is on the screen, and takes at most 50 MB and no stream. The element sends no events, and a page cannot start or stop the video.
- **`Content-Security-Policy`:** With this header, a server says from where its page can load images (`img-src`), fonts (`font-src`), videos, also each part of a stream (`media-src`), and 3D models (`connect-src`), or all of them (`default-src`), as in a browser. It also says which styles count (`style-src`, [VSS, Section 2.3](https://github.com/fyre-project/vss-spec/blob/main/SPEC.md#23-security--resource-bounds)). So an image that somebody has smuggled into a comment cannot tell another website who reads it. A font or a 3D model from another website also needs its permission (`Access-Control-Allow-Origin`). The console says why something does not load.
- **`<PhotosPicker>`** (not on tvOS) has the arguments of SwiftUI as attributes: `selection`, `maxSelectionCount`, `selectionRange:min` and `selectionRange:max` (OS 27.3, not on watchOS), `selectionBehavior`, `matching` and `preferredItemEncoding`. `matching` is the name of a kind, such as `images`, or several, such as `images,videos` for any of them. Its children are the label. It sends what the modifier `photosPicker` sends (Section 13.2), and in a form it is a field for files (Section 6.5). With `photosPickerStyle(.inline)` or `.compact`, the picker stands in the page.
- **`<HelpLink>`** and **`<SettingsLink>`** are on macOS. With `destination`, a `<HelpLink>` opens the address as a `<Link>` does, and with `anchor`, and if wanted `book`, a place in the help book of the app. With none of them, it sends `click` as a `<Button>` does, and never sends a form. A `<SettingsLink>` opens the settings of the app, and only a click of the user does that. Its children are its label.
- **Shapes:** `<Path>` has the attribute `string`, the text of `Path(_:)`, such as `"10 10 m 90 10 l h"`. `<ConcentricRectangle>` has attributes named as the labels of its initializers: `corners` with `isUniform`, or `topLeadingCorner`, `topTrailingCorner`, `bottomLeadingCorner`, `bottomTrailingCorner`, `uniformTopCorners`, `uniformBottomCorners`, `uniformLeadingCorners` and `uniformTrailingCorners`. A value is a radius or `concentric`. A minimum has an attribute of its own: `corners="concentric" corners:minimum="8"`. `<ButtonBorderShape>` and `<TextInputBorderShape>` are the automatic shape, which follows `buttonBorderShape` or `textInputBorderShape` around it.
- **Not in a page:** `Canvas` draws with code, and `ForEach` and `OutlineGroup` make views from data. A page writes the shapes and the elements themselves, and nested `<DisclosureGroup>` elements for a tree.

### 13.2 Key Modern Modifier Groups

- **Layout & Chrome:** `padding`, `frame`, `fixedSize`, `layoutPriority`, `offset`, `position`, `zIndex`, `ignoresSafeArea`, `safeAreaInset`, `containerRelativeFrame`, `navigationTitle`, `navigationSubtitle`, `toolbar`, `searchable`, `refreshable`, `badge`, `swipeActionsContainer`, `toolbarOverflowMenu`, `toolbarMinimizationBehavior`, `toolbarMinimizationRestoration`, `toolbarMinimizationSafeAreaAdjustment`, `defaultTabBarPlacement`.
- **Toolbar Items & Tabs:** `sharedBackgroundVisibility`, `visibilityPriority`, `contentMarginsRemoved` and `matchedTransitionSource` stand on a `<ToolbarItem>` or `<ToolbarItemGroup>`, `defaultSectionExpansion` and `help` on a `<Tab>` or `<TabSection>`.
- **Appearance & Liquid Glass (OS 26+):** `foregroundStyle`, `background`, `overlay`, `clipShape`, `mask`, `opacity`, `blur`, `shadow`, `tint`, `lineHeight`, `glassEffect(...)`, `glassEffectID(_:in:)`, `glassEffectUnion(id:namespace:)`, `glassEffectTransition(.matchedGeometry | .materialize | .identity)`. Where the platform has no Liquid Glass, nothing takes its place, and a page can ask with `@supports (glassEffect())` (§14).
- **Tab & Control Styles:** `buttonStyle`, `textFieldStyle`, `toggleStyle`, `pickerStyle`, `listStyle`, `tabViewStyle(.automatic | .sidebarAdaptable | .page | .tabBarOnly | .verticalPage | .grouped)`, `gaugeStyle`, `progressViewStyle`, `signInWithAppleButtonStyle(.black | .white | .whiteOutline)`, `textInputBorderShape`, `textInputFormattingControlVisibility`.
- **Declarative Animations & Motion:** `animation`, `transition`, `contentTransition`, `matchedGeometryEffect`, `symbolEffect`, `keyframeAnimator(keyframes: [...])`, `phaseAnimator(phases: [...])`, `scrollTransition(...)` (all honoring `accessibilityReduceMotion` and finite numeric bounds).
- **Presentation & Environment:** `sheet`, `fullScreenCover`, `popover`, `inspector`, `alert`, `confirmationDialog`, `navigationTransition(.automatic | .zoom(sourceID:in:) | .crossFade)`, `matchedTransitionSource(id:in:)`, `presentationPlacement`, `presentationBreakthroughEffect`, `sceneAccessory`, `documentLaunchTitle`, `documentLaunchSubtitle`, `environment(\.colorScheme | \.layoutDirection | \.isEnabled | \.locale, ...)`. A zoom starts at the source with the same ID and the same name after `in:`, also when the source is on another page of the same tab.
- **Drag & Drop (OS 26 and 27):** `reorderable`, `reorderContainer(move:)`, `dragContainer`, `draggable(containerItemID:)`, `dragContainerSelection`, `dragConfiguration`, `dropConfiguration`, `dragPreviewsFormation`, `dropPreviewsFormation`, `onDragSessionUpdated`, `onDropSessionUpdated`.
- **Input:** `onScrollVisibilityChange`, `pointerStyle` (macOS and visionOS), `onModifierKeysChanged` (macOS), `onMoveCommand` (macOS and tvOS), `pageCommand` and `onLongTouchGesture` (tvOS), `onCameraCaptureEvent` (iOS), `continuityDevicePicker` (tvOS), `touchBar(:slot)` (macOS), `searchSelection` (OS 26), `fileImporter` (iOS, macOS and visionOS), `photosPicker` (not on tvOS).
- **Accessibility Focus:** `accessibilityFocused`, `accessibilityDefaultFocus` (OS 26). They move the screen reader, and never the focus of the keyboard.
- **3D (visionOS):** `padding3D`, `perspectiveRotationEffect(angle, axis:, anchor:, anchorZ:, perspective:)`, `transform3DEffect(AffineTransform3D(scale:, rotation:, translation:))`, `onGeometryChange3D`, and from visionOS 26 `aspectRatio3D`, `scaledToFit3D`, `scaledToFill3D`, `rotation3DLayout`, `spatialOverlay`, `breakthroughEffect`, `preferredWindowClippingMargins`, `manipulable`, `manipulationGesture`.
- **Hands, Gaze & Surroundings (visionOS):** `handPointerBehavior(.inactive | .drawing | nil)`, `upperLimbVisibility`, `hoverEffectGroup()` or `hoverEffectGroup(id:, in:, behavior:)`, where a name after `in:` makes its namespace for the page, `cameraAnchor(isActive:)`, `onImmersionChange`, `preferredSurroundingsEffect(.dark | .semiDark | .ultraDark | .dim(intensity:) | .colorMultiply(color) | nil)`, `volumeBaseplateVisibility`.
- **Namespaces:** A namespace name in a SwiftUI modifier creates its namespace automatically for the page, with no wrapper element needed. This applies to `in:`, `namespace:` (`glassEffectUnion`), `containerNamespace:` (`draggable(containerItemID:)`, `dragContainerSelection`), and `focusScope(_:)`. Modifiers that connect two pages of the same tab share their namespace across the tab, as with `matchedTransitionSource` and `navigationTransition(.zoom(...))` above.
- **RealityView:** `realityViewCameraControls(.none | .orbit | .pan | .tilt | .dolly)` (iOS and macOS), `realityViewLayoutBehavior(.flexible | .centered | .fixedSize)` (OS 26).

The client changes nothing in the page when the user drags something. It sends an event with the name that the page wrote, and the page answers with the new order:

| Modifier | `detail` of the event |
|---|---|
| `reorderContainer(move: moved)` | `ids` (what was moved), `before` (the item that they go in front of; left out at the end) and `collection` (where they go, if that `reorderable(collectionID:)` has a name) |
| `onDragSessionUpdated(changed)` | `phase`, `ids`, `location` (`x`, `y`) and, at the end, `operation` |
| `onDropSessionUpdated(changed)` | `phase`, `count`, `ids` (if they come from a `dragContainer` of this app), `location` and, at the end, `operation`. The phase `ended` says that the user has let go, not that the files are there. `dataTransferCompleted` does not say it either |
| `manipulable(onChanged: changed)` | `phase`, `translation`, `scale` and `rotation` |

An item is named by its `id` attribute. The last three send one event for each new phase, not for each movement.

The modifiers for input send these events. The names after the arguments are the names of the events, which the page chooses:

| Modifier | `detail` of the event |
|---|---|
| `onScrollVisibilityChange(threshold: 0.5, changed)` | `visible` |
| `onModifierKeysChanged(mask:, initial:, changed)` | `old` and `new`: lists of `capsLock`, `shift`, `control`, `option`, `command`, `numericPad` |
| `onSubmit(action: entered)`, `onSubmit(of: .search, action: searched)` | Empty. The user has pressed Return in a text field of this view, or in the field of `searchable`. The name is always needed, because no style can send `submit` (§6.5) |
| `onMoveCommand(perform: moveCommand)` | `direction`: `up`, `down`, `left` or `right` |
| `onCopyCommand("Ada", perform: copied)`, `onCutCommand("Ada", perform: wasCut)` (macOS) | Empty. After Cut, the page removes the element itself |
| `exportsItemProviders([.utf8PlainText], onExport: "Ada", onEdit: edited)`, `exportableToServices("Ada", onEdit: edited)` (macOS) | `files`, `text` and `success`: what a service has made of it (client-spec 8.2) |
| `pageCommand(value: attr(page), in: 0...9, step: 1)` | A `change` event with `attribute` and `value` |
| `onLongTouchGesture(minimumDuration:, perform: longTouch, onTouchingChanged: touching)` | `minimumDuration`; the second event has `isTouching` |
| `onCameraCaptureEvent(action:)`, or `(primaryAction:, secondaryAction:)` | `phase`: `began`, `ended` or `cancelled` |
| `continuityDevicePicker(isPresented: attr(open), onDidConnect: connected)` | `dismiss` when the user closes it; the other event has `id` and `name` |
| `onGeometryChange3D(action: moved)` | `x`, `y`, `z`, `width`, `height` and `depth` in points, rounded to halves. At most one event in 33 ms, and always the last one |
| `onImmersionChange(initial: true, action: immersed)` | `amount`: a number, or `null` |
| `accessibilityFocused(attr(focus), equals: "error", technologies: .voiceOver)`, or `accessibilityFocused(attr(isFocused))` | When the user moves the screen reader, a `change` event with `attribute` and `value`. When it leaves the element, `value` is `null` or `false`. Items of a menu ignore this modifier |
| `accessibilityDefaultFocus(attr(focus), "error")` | The same event. The screen reader starts at the element inside that has `accessibilityFocused` with this attribute and value |
| `fileImporter(isPresented: attr(choosing), allowedContentTypes: [.pdf], allowsMultipleSelection: true, onCompletion: chosen)` | `files` and `success` (client-spec 8.2). In a form, the files are sent (§6.5) |
| `photosPicker(isPresented: attr(choosing), selection: attr(photos), maxSelectionCount: 3, selectionBehavior: .ordered, matching: .images, preferredItemEncoding: .automatic)` | A `change` event with `attribute` and `value`, and also with `files` and `success`. `value` is the ID of the photo, or a list of IDs. If the page writes it into the attribute, these photos are selected when the user opens the dialog again. The user can choose several photos with `maxSelectionCount` or `selectionBehavior`, or if the attribute is a list, such as `photos="[]"`. In a form, the photos are sent (§6.5) |
| `searchSelection(attr(picked))` | The attribute is `[start,end]`, counted in UTF-16 units from the start of the search text. A `change` event has `attribute` and `value` |
| `onTapGesture(count: 2, coordinateSpace: .global, perform: tapped)`, or with `inputKinds:` (OS 27) | `count` and `location` (`x`, `y`). Without both arguments, only `count` |
| `onKeyPress(.return, action: pressed)` | `key` |
| `onKeyPress(keys:, action:)`, `onKeyPress(characters:, action:)`, `onKeyPress(phases:, action:)` or `onKeyPress(.return, phases:, action:)` | `key`, `characters`, `phase` (`down`, `repeat` or `up`) and `modifiers`, as in `onModifierKeysChanged` |
| `presentationDetents([.medium, .large], selection: attr(detent))` | When the user drags the sheet to another height, a `change` event with `attribute` and `value`, such as `medium`, `large`, `50%` or `200`. The attribute holds the same |
| `searchable(text: attr(query), isPresented: attr(searching))` | A `change` event with `attribute` and `value` when the user opens the search, and `dismiss` with them when the user closes it |

An argument that is an action in SwiftUI takes the name of an event, under the name that SwiftUI has for it:

| Modifier | `detail` of the event |
|---|---|
| `sheet(isPresented: attr(open), onDismiss: closed, content: :details)`, and the same with `fullScreenCover` | Empty. Once, when it has closed, also if the page has closed it. If the user has closed it, this follows `dismiss` |
| `fileImporter(..., onCancellation: cancelled)`, and the same with `fileExporter` and `fileMover` | Empty. The user has closed the dialog without choosing |
| `contextMenu(menu: :items, primaryAction: opened)` on a `<List>` or `<Table>` (iOS, macOS and visionOS) | `selection`: the ids of the rows, in their order. The user has done the primary action of SwiftUI on them, on a Mac a double click. `menu:` is the menu of the selected rows, also without `primaryAction:` |
| `cuttable("Ada", action: wasCut)` (iOS 27 and macOS) | Empty. The user has cut, and the page removes what was cut |
| `onLongPressGesture(minimumDuration:, perform: held, onPressingChanged: pressing)` | `minimumDuration`. The second event has `isPressing`, at the start and at the end of a press. It is no tap, because a scroll starts with a press, too |
| `digitalCrownRotation(attr(level), onChange: turned, onIdle: stopped)` (watchOS), also with `from:`, `through:` and the other arguments | `offset` and `velocity` for each turn, and an empty event when the crown stops. As in SwiftUI, they do not go with `by:` without `detent:` |
| `swipeActions(content: :actions, onPresentationChanged: shown)` (OS 27) | `isPresented` |
| `accessibilityAction(action: marked, label: name)` | Empty. `name` is a template slot, and its view is the name of the action |

---

## 14. What a Platform Does Not Have

A page can use an element or a modifier exactly where SwiftUI has it: on the same platforms (`ios`, `ipados`, `macos`, `tvos`, `watchos`, `visionos`), and from the same version of the system on. The client runs on version 26 or newer of each system.

1. **Everywhere else it is unknown.** The client does not register it, and `@supports` is false. For an unknown element, its children are drawn in its place. An unknown modifier is skipped. Both give a warning (Section 15.2). For example, watchOS has `photosPicker`, but no `fileImporter`, and tvOS has neither.
2. **Nothing stands in for it.** The client MUST NOT draw something that only looks similar, such as a material in place of Liquid Glass, or a sheet in place of a full-screen cover on macOS.
3. **An argument that the platform does not have**, such as `tabViewStyle(.sidebarAdaptable)` on watchOS, is treated like a wrong argument: the modifier is skipped. An attribute that the platform does not have, such as `rich` on a `<TextEditor>` before OS 26, is ignored. Both give a warning. An attribute that the client has never heard of gives none, because a script or a server can have its own. Only where a dialect writes its attributes unlike all others, such as with a capital letter in WinUI 3, the client reports it with `FYRE-ATTR-001`.
4. **Old names:** a client MAY leave out a name that SwiftUI has deprecated.

The page decides what to show instead. A stylesheet asks with `@supports` (VSS, Section 9.3), and a server can look at `target` and `os` in the client profile (Section 4.2):

```css
.card { background(.regularMaterial, in: .rect(cornerRadius: 20)); }

@supports (glassEffect()) {
  .card { reset; glassEffect(.regular, in: .rect(cornerRadius: 20)); }
}
```

---

## 15. Custom Extensions & Error Recovery

### 15.1 Custom Views & Modifiers

Native apps MAY register custom views (`<ProfileCard>`, `<MapView>`, `<Chart>`) and custom modifiers (`cardStyle()`) in the client registry. Add-on packages (e.g., Swift Charts, MapKit, PhotoKit) register into the same runtime registry without modifying VML Core.

### 15.2 Deterministic Error Recovery (Resolving VML 1.0's Contradiction)

| Fault | Required Client Behavior | Diagnostic Code |
|---|---|---|
| **Unknown element tag** (e.g., `<FooWidget>`) | Render child views transparently inside a `Group` (do **not** distribute parent `style="..."` across every unrelated child). If a case-insensitive match exists (`<vstack>` → `<VStack>`), include the exact casing suggestion. | `FYRE-TAG-001` (unknown) / `FYRE-TAG-002` (casing mismatch) |
| **Throwing custom view builder** | Isolate the fault, render children fallback, leave sibling views unaffected. | `FYRE-VIEW-001` |
| **Unknown or unsupported modifier** | Skip that modifier; continue applying all remaining valid modifiers in `style="..."`. | `FYRE-MOD-001` |
| **Invalid modifier arguments / syntax** | Skip the malformed modifier call; apply remaining valid modifiers. | `FYRE-MOD-002` / `FYRE-MOD-004` |
| **Context-specific modifier ordering violation** | Warn and skip/degrade cleanly without crashing. | `FYRE-MOD-003` |
| **Missing template slot reference** | Warn and render `EmptyView()` for that slot. | `FYRE-TAG-003` |
| **Reserved lowercase envelope tag collision** | Reject dialect Custom Element registration for any of the 9 exact lowercase reserved tags (`vml`, `head`, `body`, `title`, `meta`, `link`, `script`, `style`, `template`); PascalCase `<Link>`/`<Title>` remain valid. | `FYRE-TAG-004` |
| **Invalid attribute (e.g., `NaN`, inverted range)** | Warn and apply finite default or normalized range. | `FYRE-ATTR-001` |

---

## 16. Complete Examples

### 16.1 Live Login Screen (VML with `<head>`, Lifecycle Templates, `@font-face`, and `<script>`)

```vml
<!doctype swiftui+vml>
<vml>
  <head>
    <title>Sign In</title>
    <link rel="manifest" href="/manifest.webmanifest"/>
    <style type="text/vss">
      @font-face {
        font-family: "BrandSans";
        src: url("/fonts/BrandSans-Bold.ttf");
        font-weight: bold;
        font-display: swap;
      }
    </style>

    <VStack template="disconnected" presentation="overlay" spacing="8"
            style="padding(12).background(.regularMaterial, in: .rect(cornerRadius: 12, style: .continuous))">
      <HStack spacing="8">
        <Image systemName="wifi.slash" style="foregroundStyle(.orange)"/>
        <Text style="font(.caption).bold()">Offline — check your connection</Text>
        <Spacer/>
        <Button action="retry" style="buttonStyle(.bordered)">Retry</Button>
      </HStack>
    </VStack>

    <VStack template="error" presentation="replace" spacing="12" style="padding(24)">
      <Image systemName="exclamationmark.triangle.fill" style="font(.largeTitle).foregroundStyle(.red)"/>
      <Text style="font(.headline)">Unable to Load Sign In</Text>
      <Text context="statusCode" style="font(.caption).monospaced().foregroundStyle(.secondary)">Error</Text>
      <Text context="errorMessage" style="font(.subheadline).foregroundStyle(.secondary)">Please try again.</Text>
      <HStack spacing="10">
        <Button action="retry" style="buttonStyle(.borderedProminent)">Try Again</Button>
        <Button action="back" style="buttonStyle(.bordered)">Back</Button>
      </HStack>
    </VStack>

    <script type="module" src="/assets/app.js"></script>
  </head>
  <body>
    <NavigationStack>
      <!-- One-way read of showAlert; dismissing dispatches a `dismiss` event -->
      <VStack id="login-root" spacing="20" showAlert="false"
              style='padding(.top, 40).navigationTitle("Sign In").alert("Error", isPresented: attr(showAlert type(boolean), false), actions: :alertActions, message: :alertMessage)'>
        <Image systemName="lock.circle.fill"
               style="resizable().frame(width: 72, height: 72).foregroundStyle(.blue)"/>

        <VStack spacing="14" style="padding(.horizontal)">
          <TextField id="email" prompt="Email" text=""
                     style="textFieldStyle(.roundedBorder).keyboardType(.emailAddress).textContentType(.emailAddress)"/>
          <SecureField id="password" prompt="Password" text=""
                       style="textFieldStyle(.roundedBorder).textContentType(.password)"/>
          <Toggle id="remember" isOn="false">Remember me</Toggle>
        </VStack>

        <Button id="sign-in" style="buttonStyle(.borderedProminent).padding(.horizontal)">
          <Text style="frame(maxWidth: .infinity)">Sign In</Text>
        </Button>

        <HStack style="padding(.horizontal)">
          <NavigationLink destination="/forgot-password" style="font(.footnote)">Forgot Password?</NavigationLink>
          <Spacer/>
          <NavigationLink destination="/signup" style="font(.footnote)">Create Account</NavigationLink>
        </HStack>

        <Spacer/>

        <Group template="alertActions">
          <Button id="dismiss-alert">OK</Button>
        </Group>
        <Text template="alertMessage">Invalid email or password.</Text>
      </VStack>
    </NavigationStack>
  </body>
</vml>
```

### 16.2 Modern iOS 26 / macOS 26 Tabs & Liquid Glass

```vml
<!doctype swiftui+vml>
<vml>
  <head>
    <title>Workspace</title>
  </head>
  <body>
    <TabView selection="inbox" style="tabViewStyle(.sidebarAdaptable)">
      <Tab title="Inbox" value="inbox" systemImage="tray.fill" badge="3">
        <NavigationStack>
          <GlassEffectContainer spacing="16">
            <HStack spacing="12" style="padding(16)">
              <Button id="compose" style="padding(.horizontal, 16).padding(.vertical, 10).glassEffect(.regular.tint(.blue).interactive(), in: .capsule)">
                <Label systemImage="square.and.pencil"><Text>Compose</Text></Label>
              </Button>
              <Button id="filter" style="padding(.horizontal, 16).padding(.vertical, 10).glassEffect(.regular.interactive(), in: .capsule)">
                <Label systemImage="line.3.horizontal.decrease"><Text>Filter</Text></Label>
              </Button>
            </HStack>
          </GlassEffectContainer>
        </NavigationStack>
      </Tab>

      <TabSection title="Notes">
        <Tab title="Drafts" value="drafts" systemImage="doc.text">
          <TextEditor id="note-editor" rich="true" format="markdown" text="# Draft Note" style="padding(16)"/>
        </Tab>
      </TabSection>

      <Tab value="search" role="search">
        <Text>Search results</Text>
      </Tab>
    </TabView>
  </body>
</vml>
```

---

# Appendix A: Companion Dialect Profile — Jetpack (`text/jetpack+vml`)

Because Part I (VML Core) is dialect-agnostic, Crane parses Jetpack VML (rendered exclusively via Jetpack Compose) identically to SwiftUI VML:

- **Media Type:** `text/jetpack+vml; target=android|android-tv|wear-os|android-xr; os=...; color-scheme=light|dark; locale=...` *(tablet/foldable form factors are negotiated via `h-size`, `v-size`, `width`, and `height`)*
- **Doctype:** `<!doctype jetpack+vml>`
- **Elements:** Exact PascalCase Compose composable names (`<Column>`, `<Row>`, `<Box>`, `<Text>`, `<Button>`, `<OutlinedTextField>`, `<LazyColumn>`, `<Scaffold>`, `<ModalBottomSheet>`).
- **`style` Attribute:** Compose `Modifier` chain syntax (e.g., `style="fillMaxWidth().padding(16.dp).clip(RoundedCornerShape(12.dp))"`), parsed by the Jetpack client.
- **Shared Core Contracts:** Identical `<vml>`/`<head>`/`<body>` envelope, `<script>`, `<link rel="manifest">`, `@font-face` in stylesheets, 4-tier `<head>` lifecycle templates (`launch`, `connecting`, `disconnected`, `error`, `presentation="overlay|replace"`, `action="retry|reload|back"`, `context="errorMessage|statusCode"`), strictly unidirectional DOM events, standard WAI-ARIA attributes, and PWA Service Worker boundary.

### Registered Companion Dialects

| Dialect | Media Type | Doctype | Reference Client |
| --- | --- | --- | --- |
| **SwiftUI** | `text/swiftui+vml` | `<!doctype swiftui+vml>` | [`fyre-project/fyre-swiftui`](https://github.com/fyre-project/fyre-swiftui) |
| **Jetpack** | `text/jetpack+vml` | `<!doctype jetpack+vml>` | [`fyre-project/fyre-jetpack`](https://github.com/fyre-project/fyre-jetpack) ([Dialect Reference](https://github.com/fyre-project/fyre-jetpack/blob/main/docs/vml-jetpack-dialect.md)) |
| **Qt Quick** | `text/qt+vml` | `<!doctype qt+vml>` | [`fyre-project/fyre-qt`](https://github.com/fyre-project/fyre-qt) |
| **GTK 4** | `text/gtk+vml` | `<!doctype gtk+vml>` | [`fyre-project/fyre-gtk`](https://github.com/fyre-project/fyre-gtk) |
| **Iced** | `text/iced+vml` | `<!doctype iced+vml>` | [`fyre-project/fyre-iced`](https://github.com/fyre-project/fyre-iced) |
| **GPUI** | `text/gpui+vml` | `<!doctype gpui+vml>` | [`fyre-project/fyre-gpui`](https://github.com/fyre-project/fyre-gpui) |
| **Dear ImGui** | `text/dear-imgui+vml` | `<!doctype dear-imgui+vml>` | [`fyre-project/fyre-dear-imgui`](https://github.com/fyre-project/fyre-dear-imgui) |
| **LVGL** | `text/lvgl+vml` | `<!doctype lvgl+vml>` | [`fyre-project/fyre-lvgl`](https://github.com/fyre-project/fyre-lvgl) |
| **Ratatui** | `text/ratatui+vml` | `<!doctype ratatui+vml>` | [`fyre-project/fyre-ratatui`](https://github.com/fyre-project/fyre-ratatui) |
| **Bubble Tea** | `text/bubbletea+vml` | `<!doctype bubbletea+vml>` | [`fyre-project/fyre-bubbletea`](https://github.com/fyre-project/fyre-bubbletea) |

---

# Appendix B: Current `FyreSwiftUI` Conformance Matrix

Exact alignment of `fyre-swiftui` against VML:

| VML Requirement | Status | Notes |
|---|---|---|
| `<vml>` / `<head>` / `<body>` envelope + safe `<!doctype swiftui+vml>` | **Implemented** | `LocalVMLParser`, `NodeView`, `FyreTabSession` |
| RFC 9110 `Accept: text/swiftui+vml; ...` (canonical targets + live sync) | **Implemented** | `FyreClientProfile`, `FyreView` |
| 4-tier `<head>` lifecycle templates + canonical-origin disk cache + `overlay`/`replace` | **Implemented** | `FyreLifecycleTemplates`, `FyreView` |
| Offline `<Button action="retry\|reload\|back">` & `<Text context="...">` | **Implemented** | `Button.swift`, `FyreLifecycleTemplateView` |
| PWA-aware `FyreConnectionState` & `setNetworkReachability` forwarding | **Implemented** | Client-side ready; live Service Worker/SW cache awaits Crane |
| `@font-face` in stylesheets + CSS Fonts Level 4 matching | **Implemented** | `FyreFontRegistry` (`.ttf`/`.otf`/`.ttc`; WOFF2 awaits Crane) |
| Dot-chaining & `;` style separators, `keyPath`, ranges (strictly unidirectional; two-way bindings forbidden) | **Implemented** | `ModifierSyntaxParser` |
| Standard WAI-ARIA bridge, focus sync, scroll & geometry backchannel | **Implemented** | `FyreAccessibilityBridge`, `GeometrySnapshot` |
| Modern OS 26 SwiftUI views (`GlassEffectContainer`, `TabSection`, rich `TextEditor`, declarative animations) | **Implemented** | Verified 0 warnings across all 5 Apple SDKs |
| `:slotName` symbol syntax in `style="..."` | **Implemented** | `ModifierSyntaxParser`, `ViewReference` (accepts both `:slotName` and bare `slotName`) |
| One-way `attr(name [type(<t>)][, fallback])` (8 unified types) in `style="..."` | **Implemented** | `ModifierParser.parse(_:resolvingAttributesOf:)` (strictly one-way attribute reads) |
| Single-quoted strings, `#hex`/`rgb()`/`hsl()`, `45deg`, `.mix()` inside `style="..."` | **Implemented** | `ModifierSyntaxParser`, `Color`, `Angle` |
| `min` and `max` of `<Slider>`, `<Stepper>` and `<Gauge>`, `<ScrollView axes="...">` | **Implemented** | `FyreNode+SafeAttributes`, `Slider`, `Gauge`, `ScrollView` |
| `environment(\.locale, ...)` | **Implemented** | `EnvironmentModifier` (`Locale(identifier:)`, `Locale(...)`, `.current`, `.autoupdatingCurrent`, string shorthand) |
| External `<link rel="stylesheet" href="..."/>` & inline `<style>` (VSS) | **Implemented (Shared `crane-mock` + Bridge Contract)** | Shared Zig [`crane-mock`](https://github.com/fyre-project/crane-mock) (`LocalVMLMockHost`, `RenderCommit.styleTable`, `FyreDialectCapabilities`), SwiftUI §11 partitioning ([VSS](https://github.com/fyre-project/vss-spec/blob/main/SPEC.md)); live engine transport awaits Crane |
| `<WebForm>` (§6.5) | **Implemented** | `Group.swift`. The engine gathers, checks and sends the values |
| `photosPicker` (§13.2) | **Implemented** | `PhotosPickerModifier` |
| `beforeunload` (§7.4) | **Implemented** | `FyreLeaving`, `closeTab(_:promptUnload:)` |
| Files from a server (§7.5) | **Implemented** | `FyreServerFile`, `FyreFilePresenter` |
| Live `<script>`, Service Workers, Cache API, CDP/in-process bridge | **Awaiting Crane** | Supplied by the browser engine when integrated |
