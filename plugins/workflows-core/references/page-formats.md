# Page formats

The AsciiDoc form of each element of a page, for a page of an Antora site, a file that ends `.adoc`. A Markdown page takes nothing from this file. `doc-fixer` reads it by its path, every other reader through the `reference` skill; for an agent that holds no `Skill` tool, its caller copies the sections it needs into the brief, each under its heading.

**A neighbouring page's own valid form comes first.** Where the page you extend, or the pages beside the one you write, show an element in another form that AsciiDoc takes, as `[[quotas]]` for a section's id or `[%header]` on a table, write it as they do. A form this file calls cut, lost or shown as text is not valid, and no neighbour makes it so.

**Every block stands between blank lines**: a heading, a list, a note, a table, a code sample, an image. Directly under a text, a heading, a list, a note and an image show as text, and a text directly under a list joins its last item. Inside a step a line `+` stands in place of the blank line (*Steps and lists*).

## The elements

### Page title

Markdown: `# Place an order`, or `title:` in the frontmatter. It is the first line of the file and stands there once.

```adoc
= Place an order
```

### Description

Markdown: `description:` in the frontmatter. It is one line, directly under the title, and a blank line follows it: text directly under the title or the description is taken for the author's name and is lost. Any other setting of the page, `:<name>: <value>`, stands before that blank line too. The text shows as it is typed, `*` and backquotes too; a `{name}` in it is written `\{name}`, and `pass:c[…]` works only around the whole of it, where a `]` stays as it is. No `"` stands in it: a site whose template writes it out raw cuts it there.

```adoc
= Place an order
:description: Place an order for one or more items, and see what happens after you send it.

You place an order on the *Orders* page.
```

### Heading

Markdown: `## Before you start`. One `=` stands for each `#`.

```adoc
== Before you start

=== What you need
```

### Emphasis

Markdown: `**bold**`, `*italic*`, `` `code` ``. One star is bold here, never italic. Where a letter, a digit or an `'` touches a sign from outside, both signs are doubled, as in ``` ``limit``'s ```: a single one shows as it is typed. Keys pressed together stand in one mark, `*Ctrl+S*`: with a mark for each, a second `+` in the paragraph takes both away.

```adoc
Select *Send*, read _the note_, and type `cancel`. The ``limit``'s value counts all **order**s.
```

### Link to a page

Markdown: `[Place an order](place.md)`. The target is the page's path from its module's `pages/` folder, even where both pages lie in one folder below it. A page of another module has that module's name and a `:` before its path; a page of another component has that component's name and `::`. Empty brackets show the page's title.

```adoc
See xref:orders/place.adoc[]. For how many items an order may hold, see xref:reference:limits.adoc[]. For anything else, see xref:help::index.adoc[].
```

### Link to a section

Markdown: `[Order limits](limits.md#quotas)`. The id stands in `[#quotas]` on the line above the section's title. Link only to a section whose id is written on it, else to the page, and always give the link a text of its own: with empty brackets, a link to another page's section shows its target as it is typed. A section of the same page is `xref:#quotas[Order limits]`.

```adoc
[#quotas]
== Quotas

For what holds for every order, see xref:reference:limits.adoc#quotas[Order limits]. For yours, see xref:#quotas[your quotas].
```

### Link to the web

Markdown: `[the shop](https://example.com)`. An address with a word between two `_` or `__`, as `__init__` is, loses them; it is written `link:pass:c[<address>][<text>]`.

```adoc
Open https://example.com[the shop]. For the method, see link:pass:c[https://example.com/shop.html#order.__init__][its page].
```

### Navigation entry

Markdown: an entry in the site's navigation file. It is one line, with as many `*` as the neighbour it stands beside, and nothing else in the item: with any other word in it the entry is no link. Its target is written as on a page of the module the navigation file lies in, so a page of another module has that module's name and a `:` before it.

```adoc
* xref:orders/place.adoc[Place an order]
```

### Note

Markdown: `> **Note:** …`, or the site's own callout. `TIP`, `IMPORTANT`, `WARNING` and `CAUTION` are written as `NOTE` is. A note of more than one paragraph, or with a list or a code sample in it, stands in a `====` block.

```adoc
NOTE: An order you have sent cannot be changed.

[WARNING]
====
A cancelled order is gone. You can:

* place a new one;
* ask for help.
====
```

### Table

Markdown: `| Order | State |` over `|---|---|`, which shows as text here. The first row is the header where it stands directly under the opening `|===` and a blank line follows it. No `|` closes a row: it would add an empty cell. A `|` inside a cell is written `\|`.

```adoc
|===
| Order | State

| 1 | open
| 2 \| 3 | sent
|===
```

### Code sample

Markdown: a fenced block. The language goes into the brackets.

```adoc
[source,bash]
----
shop orders --open
----
```

### Steps and lists

Markdown: `1. ` for a step, `- ` for a bullet. Here `. ` opens a step and `* ` a bullet, the sign repeated for a deeper level. A block inside a step, be it a second paragraph, a code sample, a table, a note or an image, is attached by a line `+`, never by indenting it: an indented block shows as it is typed, signs and all. A command alone may stand so where the neighbours write it, between blank lines and with one blank before it, as in ` $ shop orders`.

```adoc
. Open *Orders*:
+
[source,bash]
----
shop orders --open
----
+
It lists the open orders.
. Choose one:
.. *Change*, to add an item.
.. *Cancel*, to take the order back.

An order is one of these:

* Open
** Not yet sent
```

### Partial

Markdown: the site's own include, a snippet. It is one line of its own, with the file's path from the module's `partials/` folder; for one of another module, that module's name and a `:` stand before `partial$`. A partial that exists is used; none is created.

```adoc
include::partial$limits.adoc[]
```

### Hidden note

Markdown: `<!-- TODO: … -->`, which shows as text here. It is one line, `// TODO: <text>`, and no reader sees it. For a step it stands directly under the step's text, with no blank line before it, above any `+`, and above a list the step goes on with; elsewhere it stands between blank lines, so that an image can take its place. Never put it between two steps after a blank line, which cuts the list in two, nor between a `+` and the block it attaches, which can throw the block out of its step. A screenshot left for later is a hidden note too, never an image line: an image that is not there is an error of the build.

```adoc
. Open *Orders*, and select *Add item*.
. Select *Send*.
// TODO: add the screenshot of the sent order here
+
NOTE: An order you have sent cannot be changed.
. Read the number of your order.
```

### Text to show as it stands

Markdown: a backslash before each sign. A text that holds a sign AsciiDoc may act on, such as `*`, `_`, `{name}`, `<<` or `->`, stands in `pass:c[…]`, also inside the backquotes of a code word. Each `]` in it is written `\]`, and a backslash that ends it stands after the brackets, as `{backslash}`. A `::` or `;;` with a blank behind it makes a term of the words before it, in one `pass:c[…]` too: write `pass:c[a:]pass:c[: b]`. A code sample shows its text as it stands and takes none of this, but for a `<1>` that ends a line: it shows as `(1)`, and is written `\<1>`.

```adoc
The panel says pass:c[{name} & *Add* a\]b <b>]. The folder is pass:c[C:\temp]{backslash}. The address is `pass:c[/orders/{id}]`.
```

### Text in square brackets

Markdown: as it is. A link's text and an image's description stand in square brackets here, where an `=`, and in a description a comma too, can cut them short without a word.

- **A link's text**, to a page, a section or the web and in a navigation entry alike, stands as it is, a comma or a `"` in it too, and each `]` in it is written `\]`.
  - Where it holds an `=`, ends in `^`, or holds a sign that has to show as it stands, it stands in `pass:c[…]`. So does a text that holds a comma or a `"` before a setting, as in `[pass:c[Orders, open],window=_blank]`; the setting stays outside.
  - In double quotes, `["a=b"]`, a text that holds an `=` and no `"` is whole too. Without an `=` in the brackets the quote marks show.
- **An image's description** stands in double quotes where it holds a comma or an `=`, or opens with `"` or `'`. A `"` inside them is written `\"`, and a `]` stays as it is. It takes no `pass:c[…]`, which shows there. The `'` in a word, `--` between blanks or words, `...`, `(C)`, `->` and `=>` turn into typographic signs there; a `\` before each keeps it as typed.
- **`{name}`** is written `\{name}` in both, but as it is inside `pass:c[…]`.

```adoc
See xref:orders/place.adoc[Orders, open], xref:orders/place.adoc["a=b"], https://example.com[pass:c[say "a=b"]], https://example.com[pass:c[Orders, sent],window=_blank], https://example.com[pass:c["Send" *now*],window=_blank] and xref:orders/place.adoc[a\]b \{name}].

image::form.png["The \"Send\" button, a]b, \{name}"]
```

### Image, for the line to paste

Markdown: `![The empty order form](images/form.png)`. This is the line a person puts in the place of a hidden note. It names the file's path from the module's image folder, then the description. Inside a step a line `+` stands above it; without one it shows as text.

```adoc
. Open *Orders*.
+
image::form.png[The empty order form]
. Select *Send*.
```
