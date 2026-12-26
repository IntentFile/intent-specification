# A tool carries a title for the person

- **Status:** draft
- **Issue:** https://github.com/IntentFile/intent-specification/issues/389
- **Implementation:** https://github.com/eclipse-dirigible/dirigible/issues/9838
- **Builds on:** [0244 - tools](0244-tools.md)

## The problem

A tool has a name the call is made by and a description written for the model that chooses it.
Neither is written for the person the assistant acts for, yet the person sees the tool: the assistant
lists the tools it may use and asks before it uses one. What it shows there is the technical name.

A sales clerk is asked whether the assistant may use `find_customers`. With the tools of several
applications on one connection, two of them may well be called the same.

## The proposed shape

```yaml
tools:
  - name: find_customers
    title: Find customers
    description: Finds customers by their city, their country or a part of their name.
    search: Customer
```

## Expected behaviour

- `title` is optional on a tool of any kind and is what the person reads for the tool.
- Without it the title is the `name` written as words: `find_customers` reads "Find customers".
- Where the tools of several applications are offered together, each title also names its application.
- The code a generator creates for an endpoint tool declares the title. The code is never rewritten,
  so the generation reports a tool whose code declares another title than the file, or none.

## Edge rules

- An empty or blank `title` is rejected.
- A title does not change the name a tool is called by.
- An endpoint tool whose code declares a title the file does not is not reported: the file declares
  nothing the code could differ from.
- A title the code does not state as a plain value cannot be compared and is not reported.
- Titles need not be unique.
- Without `title`, what is generated is what it was before this proposal.

## Prior art / workarounds

None in the file. A name chosen to read well is still a lower snake case identifier, and it cannot be
written in the language of the application's people.

## Specification text

**Anchor:** Scoped surfaces & roles > *tools — what an application offers to assistants*.

1. In the example, the `find_customers` tool gains a line after its `name`:

```yaml
    title: Find customers
```

2. In the table of keys, before the row of `description`:

| Key | Meaning |
| --- | --- |
| `title` | what a person reads for the tool where their assistant lists it or asks to use it - a few words, in the language of the application's people; absent, the `name` written as words |

3. Before the paragraph that begins "A tool is governed by the permission of what it does:":

A tool is shown to a person too: an assistant lists the tools it may use and names the one it asks to use. `title` is what the person reads there, as `description` is what the model reads. Without it the title is the `name` written as words, the first one capitalised, so `find_customers` reads "Find customers", and an application that writes no title still shows none of its tools by a technical name. Where one connection offers the tools of several applications, the title also names the application, so two applications' tools of the same title are told apart.

4. After the paragraph that begins "A tool answered by an `endpoint` is offered as its hand-written
code declares it.", as a paragraph of its own:

The title of an endpoint tool is the code's as well once the code exists: when the file declares a `title` and the code declares another one, or none, the generation reports it and leaves the code as it is.

5. At the end of the first normative paragraph, after "Each of these violations MUST be rejected at
parse time.", as a paragraph of its own:

> A conforming generator MUST offer every tool with a title: its `title`, or, without one, its `name` split into words with the first letter of the first word capitalised. A `title` that is empty or blank MUST be rejected at parse time. Where the tools of several applications are offered together, each title MUST also name the application offering the tool. A `title` MUST NOT change the `name` a tool is called by. A tool answered by an `endpoint` is offered with the title its hand-written code declares, or its name as words when the code declares none; for code that exists, a generator MUST report a tool whose `title` in the file that code does not declare, and MUST NOT change the code.

## DSL index

| Construct | What it does |
| --- | --- |
| [`tools[].title`](roles-and-tools.md#tools--what-an-application-offers-to-assistants) | what a person reads for a tool where their assistant lists it or asks to use it; absent, its name written as words (`find_customers` is "Find customers") |
