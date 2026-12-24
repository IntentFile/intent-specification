# The Intent File Specification 1.26 — Entities and fields

[Table of contents](README.md) · previous: [Overview](overview.md) · next: [Visibility, keys, defaults, calculated fields, numbering and sharing](field-behaviour.md)

## Entities & fields

Every entity becomes a table, a generated data-access layer + API, and a UI page. Primary keys are integers; composition is opt-in.

```yaml
entities:
  - name: Customer          # PascalCase entity name
    description: Buyer account
    icon: user              # an icon name for the generated navigation
    group: master-data      # navigation group in a shared shell
    audit: true             # adds CreatedAt / CreatedBy / UpdatedAt / UpdatedBy
    fields: [ ... ]
    relations: [ ... ]
```

### fields

```yaml
fields:
  - { name: id,     type: integer, primaryKey: true, generated: true }
  - { name: name,   type: string,  required: true, length: 200 }
  - { name: total,  type: decimal }
  - { name: active, type: boolean, defaultValue: "true" }
```

| Key | Meaning |
| --- | --- |
| `name` | field name, camelCase (PascalCased in the generated model) |
| `type` | logical type (see below) |
| `primaryKey` | marks the PK; must be an integer type |
| `generated` | auto-increment (integer PKs only); `{ from: N }` sets the first generated value, the floor a seed import never moves the counter below (see [generated: { from }](#generated--from---where-generated-keys-start)) |
| `required` | NOT NULL; the generated required-value validation keys on this. A field that also carries a default (`defaultValue`, or `init` on a relation) is NOT demanded from the caller - the default satisfies it |
| `length` | column length for string types |
| `pattern` | an input-format regular expression the value must match (string / text fields only) |
| `patternMessage` | what a value off the field's `pattern` is refused with, instead of the generic sentence quoting the regex; translated like a check message, `{label}` and `{pattern}` interpolated |
| `format` | a **named input format** over `pattern`: `email` (the canonical address shape and an e-mail input), `iban` (the IBAN shape and its ISO 7064 MOD 97-10 check digits) or `url` (an absolute `http(s)` address, shown as a link); enforced server-side and refused like an authored `pattern`; mutually exclusive with `pattern` |
| `normalize` | the transforms that bring a `string` / `text` value to its stored form before the length check, `pattern` and `checks` read it - `trim`, `strip: "<characters>"`, `upper`, `lower`, `emptyToNull`, `phone: { default: "+<code>" }` (see [normalize](#normalize--the-stored-form)) |
| `defaultValue` | the field's default: the column default, the reason a `required` field is not demanded from the caller, and the value a **new** row is seeded with in the UI (see [Field defaults](field-behaviour.md#defaultvalue--field-defaults)) |
| `unique` | a UNIQUE constraint (e.g. a code or business key); `{ ignoreCase: true }` on a `string` / `text` field refuses a value another record holds in any letter case (see [unique: ignoreCase](field-behaviour.md#unique-ignorecase--a-key-in-any-letter-case)) |
| `single` | on a `boolean`: at most one row holds the value `true`, among every row or per a to-one relation's value; a second holder is demoted or refused (see [single](field-behaviour.md#single--at-most-one-row-holds-the-flag)) |
| `precision` / `scale` | override the decimal default (16, 2) |
| `roundTo` | a decimal amount's decimals read off the record: a to-one path ending in an integer field (`Currency.rounding`) |
| `follows` | a date that follows another date plus a number of days until the user sets it: `addDays(<date field>, <days>)` |
| `readOnly` | rendered read-only in the UI (e.g. a calculated total) |
| `fixedAfterCreate` | the value is chosen on create and cannot be changed by a user update afterwards (see [fixedAfterCreate](field-behaviour.md#fixedaftercreate--set-on-create-fixed-afterwards)) |
| `fixedWhenReferenced` | the value cannot be changed by a user update while other records reference the row (see [fixedWhenReferenced](field-behaviour.md#fixedwhenreferenced--fixed-while-the-row-is-referenced)) |
| `major: false` | keep the column off the compact list table (still on the detail page) |
| `placement` | where the field sits on the record page - `main`, `details`, or `hidden` from every generated page (see [Placement on the record page](#placement-on-the-record-page)) |
| `size` | form control width on a 12-column grid |
| `calculatedOnCreate` / `calculatedOnUpdate` | an expression assigned to the property on insert / update |
| `calculatedActionOnCreate` / `calculatedActionOnUpdate` | a server-side action call-out (see [Calculated fields](field-behaviour.md#calculated-fields)) |
| `number` | turn a string field into a platform-numbered document field (see [Document numbering](field-behaviour.md#document-numbering)) |
| `stampOn: { status }` | stamp a `timestamp` / `date` field with the moment its record enters a status (see [stampOn: { status }](field-behaviour.md#stampon--status---when-a-record-entered-a-status)) |
| `sensitive` | strip this field from scoped (personal / partner) surfaces (see [Scoped surfaces](roles-and-tools.md#scoped-surfaces--roles)) |
| `visibleTo` | an allow-list of roles that may read the field, enforced where the data leaves the server (see [Role-scoped field visibility](field-behaviour.md#role-scoped-field-visibility--visibleto)) |
| `label` | the field's display caption, where humanizing the name is not what the field is called (see [label / countryLabels](#label--countrylabels--a-fields-caption)) |
| `countryLabels` | label variants keyed by ISO 3166-1 alpha-2 country code, resolved from the tenant's country in every language (see [label / countryLabels](#label--countrylabels--a-fields-caption)) |
| `labels` | on a `boolean` field, the words its two values read as (see [labels — a boolean's words](#labels--a-booleans-words)) |
| `emptyText` | the text an empty value reads as wherever the field is shown (see [emptyText — what an empty value reads as](#emptytext--what-an-empty-value-reads-as)) |
| `translatable: false` | on a `multilingual: true` entity, keeps a string **key** out of the translation table (see [Keys, not labels](data-and-naming.md#keys-not-labels--translatable-false)) |

| `renamedFrom` | the field's former name: applying the file renames the stored column, so the values keep up with the rename (see [renamedFrom / dropped](field-behaviour.md#renamedfrom--dropped--evolving-a-table-that-already-holds-data)) |

> **Normative.** A field's `description:` shown as a help line MUST be translatable the way the
> field's label is, and MUST be shown as text. The model's `title` and `description`, where the
> application shows them, MUST be translatable the same way.

A text's edges are trimmed before it is checked and stored, and the whitespace a trim removes is the
whitespace a reader cannot see - the no-break and zero-width characters a paste brings along
included. A value made only of them is no value.

> **Normative.**
> Text is trimmed of leading and trailing whitespace including the no-break spaces (U+00A0, U+2007,
> U+202F) and the zero-width characters U+200B..U+200D and U+FEFF before it is checked and stored; a
> value made only of them is empty, and a `required` text made only of them MUST be refused as
> missing, on every surface and on a task form's write-back alike. The same characters make a value
> blank for `requiredWhen`.

> **Normative.**
> A conforming generator MUST refuse a value that does not match the `pattern` of a field declaring
> `patternMessage: <text>` with that text instead of its generic pattern refusal, on the server and on
> the form input that carries the pattern. The text MUST seed the default-language catalogue and MUST
> be resolved for the reader's language, `{label}` as the field's caption in that language and
> `{pattern}` as the regular expression, falling back to the default-language text. The refusal MUST
> name the field. `patternMessage:` without `pattern:` on the same field, and a blank
> `patternMessage:`, are authoring errors reported at parse time. A model declaring no
> `patternMessage:` MUST generate as before.

> **Normative.**
> A conforming generator MUST refuse, on a create and on an update, a non-blank value of a field
> declaring `format: iban` unless it matches `^[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}$` and the number
> formed by moving its first four characters to the end and replacing every letter by its position
> plus 9 (`A` = 10 ... `Z` = 35) leaves a remainder of 1 when divided by 97. The value MUST be checked
> after the field's `normalize` transforms. The refusal MUST name the field and MUST be resolved for
> the reader's language. `format: iban` on a field that is not a `string`, or beside `pattern`, is an
> authoring error reported at parse time. A model declaring no `format: iban` MUST generate as before.

> **Normative.**
> A conforming generator MUST refuse, on a create and on an update, a non-blank value of a field
> declaring `format: url` unless it is an absolute address whose scheme is `http` or `https`,
> followed by `://`, a non-empty host and no whitespace. The refusal MUST name the field and MUST be
> resolved for the reader's language. Every generated surface that shows the field's value rather
> than editing it MUST render a value of that shape as a link to it that opens in a new browsing
> context with `noopener` and `noreferrer`, and MUST render any other stored value as text. Following
> such a link from a row MUST NOT also open the row. `format: url` on a field that is not a `string`,
> or beside `pattern`, is an authoring error reported at parse time. A model declaring no
> `format: url` MUST generate as before.

A money amount is stated in a currency, and a currency has its own number of decimals. `roundTo:`
names where the record finds them.

> **Normative.**
> A conforming generator MUST accept `roundTo:` only on a `decimal` field that is not the primary
> key, and only as a path of to-one relations from the record ending in an integer field, a relation
> to another model being at most the last relation. It MUST store the field rounded half up to the
> number of decimals that path reads, but never to more than the field's `scale`, and to the `scale`
> when the path reaches no value. The rule applies to a value the caller writes, to a calculated value
> - which MUST be evaluated directly to those decimals - and to a document total. Checks, roll-ups and
> aggregates MUST read the rounded value. A value with more decimals is rounded, not refused.

#### generated: { from } — where generated keys start

A primary key whose seed rows take their keys from an outside code range - a municipality keyed by
`ISO-numeric x 10^9 + national code` - declares where the keys the application generates start, so
a record a user creates never takes a key the seed may still need.

```yaml
fields:
  - { name: id, type: long, primaryKey: true, generated: { from: 1000000000000 } }
```

The first record created gets the floor. Importing a seed whose keys lie below it, once or again with
more rows, leaves the next generated key at or above the floor; the seed's own rows keep their keys.

> **Normative.**
> `generated` MUST be `true` or a mapping whose only key is `from`. `from` MUST be a positive whole
> number, MUST be declared only on the primary key, and MUST NOT exceed 2147483647 on an `integer` /
> `int` key. The first key a conforming generator's application generates for the entity MUST be
> `from`, and no generated key may be below it. Writing rows with explicit keys - a seed import -
> MUST leave the next generated key at the larger of `from` and one above the highest key stored. A
> floor added to an entity whose storage already exists MUST apply from the next application of the
> file, under the same rule.

#### normalize — the stored form

A `pattern` judges the value it is given. Where people type one value several ways - a phone number
with spaces or dashes, an IBAN in lower case - declare the form it is stored in, and the pattern
judges that:

```yaml
- { name: phone, type: string, length: 20, normalize: [strip: " -()"], pattern: '^\+[1-9][0-9]{6,14}$' }
- { name: iban,  type: string, length: 34, normalize: [strip: " ", upper] }
- { name: code,  type: string, length: 10, normalize: lower }
```

`normalize` is one transform or a list of them. `trim` removes leading and trailing whitespace;
`strip` removes every occurrence of each character it lists; `upper` and `lower` fold the case. They
apply in that order - trim, strip, the case fold - whatever order they are written in. A form applies
the same step when the input loses focus, so the user sees the stored form before saving.

`emptyToNull` stores a blank result as no value. An optional `unique` field needs it. A uniqueness
key lets any number of rows hold no value, but it compares an empty string like any other value, so
without `emptyToNull` the second record saved without a value is refused as a duplicate:

```yaml
- { name: vatNumber, type: string, length: 20, unique: true, normalize: [trim, emptyToNull] }
```

> **Normative.** `normalize` MUST be accepted on a `string` or `text` field only. A conforming
> generator MUST apply its transforms in the fixed order trim, strip, `phone`, case fold, on every
> write of the record through the generated application, so that every writer stores the same form,
> and MUST apply them before the length check, `pattern` and `checks` read the value: each of them
> judges the value as it will be stored. A value the transforms leave non-matching is still refused
> by `pattern`. A generated form MUST apply the same transforms when the input loses focus. A
> generator MUST reject as an authoring error: `normalize` on any other type; an empty list; a
> transform listed twice; `upper` together with `lower`; a `strip` with no characters; an argument
> on `trim`, `upper` or `lower`; and an unknown transform. A field declaring no `normalize` MUST
> generate byte-identical output.

> **Normative.**
> `emptyToNull` MUST run after every other `normalize` transform, whatever position it is listed
> in. It MUST store a blank result as no value (null). A blank result is empty, or made only of
> whitespace, Unicode space separators or zero-width characters. The uniqueness key, `pattern` and
> `checks` MUST read that no value. A generator MUST reject `emptyToNull` on a `required` field, and
> `emptyToNull` with an argument.

`phone` stores a national phone number in its international form. After `strip`, a value that
starts with `00` gets `+` in its place, and a value that starts with a single `0` gets the declared
dial prefix in its place. Any other value is left for the `pattern` to judge:

```yaml
- { name: phone, type: string, length: 50, normalize: [strip: " -.()", { phone: { default: "+359" } }], pattern: '^\+[1-9][0-9]{6,14}$' }
```

> **Normative.**
> `phone` MUST run after `strip` and before the case fold, whatever position it is listed in. A
> value that starts with `00` MUST have those two characters replaced by `+`. Otherwise, a value
> that starts with `0` MUST have that character replaced by the `default`. Any other value MUST be
> left unchanged. A generator MUST reject `phone` without an argument, an argument with any key but
> `default`, and a `default` that is not `+` followed by one to four digits, the first not `0`.

#### label / countryLabels — a field's caption

A field's caption is the humanized form of its name — `loanedOn` renders as "Loaned On". Where that is not what the field is called — an acronym, a unit, a term of art — declare it; `nationalId` and `vatRate` would otherwise render as "National Id" and "Vat Rate", and the only correction would be a hand-edit of the generated translation catalogue, undone by the next generation:

```yaml
- { name: nationalId, type: string, label: National ID }
- { name: iban,       type: string, label: IBAN }
```

This is the **field-level** `label`; the entity-level [`label:`](field-behaviour.md#label--a-stored-display-name) names the stored property a record is displayed by, a different thing.

Some terms are fixed by the **company's country** rather than by the language its users read: a national identification number is ЕГН in Bulgaria and Steuer-ID in Germany, whichever language the accountant reads the interface in. Translation catalogues are per language, so placing the Bulgarian term in the Bulgarian catalogue is wrong in both directions at once — the English-reading accountant of a Bulgarian company sees the generic term, and a Bulgarian-reading user of a German company sees the Bulgarian one. Such a label is declared per country, and the tenant's country resolves it:

```yaml
- name: nationalId
  type: string
  label: National ID
  countryLabels:
    BG: ЕГН                   # the term a Bulgarian company uses
    DE: Steuer-ID             # the term a German one uses
```

The country a deployment (or a tenant of it) is in is a platform-level attribute, not part of the intent: an application does not declare which country it runs in, it declares which terms apply where. Language and country are independent — declaring a variant does not translate it, and the surrounding chrome stays translated. A term that varies per **row** (the identifier type of the particular employee) is data, and belongs in a field. The labels of a report's columns are out of scope: a report column's label is also the name its query gives the column and the key a print template interpolates, so relabelling one there is a different change with different consequences.

> **Normative.**
> A field's `label:` replaces the humanized field name wherever the field is rendered — the form caption, the list column header, the read-only details block — and seeds its entry in the default-language catalogue, so it is translated like any other label. `countryLabels:` declares label variants keyed by ISO 3166-1 alpha-2 country code, resolved from the tenant's country and applied in **every** language — a label resolved by country is not a translation. A country that declares no variant falls back to `label:`, and a field that declares no label falls back to the humanized name, so a model that declares neither behaves exactly as before; a variant MAY be declared without a base `label:`. A `countryLabels` key that is not a country (notably a language code) is an authoring error, because it can never match a tenant and would leave the base label rendering with nothing reported; so are a blank `label:` and a variant with no label, since "the label is deliberately empty" is a thing no surface can render.

A to-one relation and a subset take the same two keys, with the same rules, since a relation's caption
is as often a term of art as a field's:

```yaml
- { name: company, kind: manyToOne, to: Company, label: Issuing company, countryLabels: { BG: Издаваща фирма } }
```

> **Normative.**
> `label:` and `countryLabels:` MUST be accepted on a `manyToOne`, a `oneToOne` and a `subset`
> relation and MUST have the effect they have on a field: the label replaces the humanized relation
> name wherever the relation is rendered and seeds the default-language catalog; the country
> variants are resolved from the tenant's country in every language. The validation is a field's: a
> blank label and a key that is not an ISO 3166-1 alpha-2 code are authoring errors. Either key on
> a `oneToMany` MUST be reported as an authoring error naming the construct that renders a control;
> it MUST NOT be dropped. On a many-to-many relation the keys apply to the picker side of the link
> entity. A relation declaring neither MUST generate byte-identical output.

#### labels — a boolean's words

A boolean value is shown as words, never as `true` / `false`. Without a declaration they are the
application's shared Yes / No, translated like any other label. Many fields are not a yes/no
question, and name their own:

```yaml
- { name: active, type: boolean, labels: { true: Active, false: Inactive } }
- { name: base,   type: boolean, labels: { true: Base,   false: Additional } }
```

The words are written in the default language, as `label:` is, and translated by the language
catalogues the same way.

> **Normative.**
> A conforming generator MUST NOT show a `boolean` value as its raw `true` / `false`: wherever the
> value is shown - a list cell, a record's details, a filter's options and its applied-filter text, a
> form's value options, an export - it MUST read as words. A field's `labels: { true: <word>,
> false: <word> }` gives the words; without it they are the application's shared Yes / No. The words
> MUST seed the default-language catalogue next to the field's label, and resolve from the reader's
> language catalogue, then the declared word, then Yes / No. `labels:` on a field that is not a
> `boolean`, a `labels:` missing `true` or `false` or carrying any other key, and an unquoted word
> that YAML loads as a boolean are authoring errors, reported at parse time. The words never change
> what is stored or filtered on. A field declaring no `labels:` MUST generate as before, apart from
> its values reading as Yes / No.

#### emptyText — what an empty value reads as

For many fields an empty value means something: no loan limit is *no limit*, no expiry date is
*never*. `emptyText:` says so, instead of a sentinel value every rule and report would have to know:

```yaml
- { name: maxLoans,  type: integer, readOnly: true, label: Loan limit, emptyText: No limit }
- { name: expiresOn, type: date, label: Membership expires, emptyText: Never }
```

The text is written in the default language, as `label:` is, and translated by the language
catalogues the same way.

> **Normative.**
> Wherever a conforming generator shows a field's value as a value - a record's page and its
> details, a list cell, a list's record sheet, a collection panel or related-records register, a
> record's subtitle or summary line - an empty value (none, a blank text, an empty list) of a field
> declaring `emptyText: <text>` MUST read as that text. A details block that otherwise shows only
> filled values MUST show the row of such a field. The text MUST be the placeholder of the field's
> free-text or number input on the create and edit forms, and MUST NOT be stored. It MUST seed the
> default-language catalogue next to the field's label and resolve from the reader's language
> catalogue, then the declared text. A field the reader may not see MUST NOT show its text. The text
> MUST NOT change what is stored, served, exported or printed. A blank `emptyText:`, and
> `emptyText:` on a `boolean`, a `uuid`, the primary key, a `required` field, a document `number:`, a
> `placement: hidden` field, an `aggregate` field, the document title or a chat message body, are
> authoring errors reported at parse time. A model declaring no `emptyText:` MUST generate as
> before.

#### Logical types

`string`, `text`, `integer`, `int`, `long`, `decimal`, `double`, `boolean`, `date`, `timestamp`, `uuid`, `month`, `week`.

Generators map each logical type to a physical column type. `text` is a large-object column; `uuid` is a 36-character string. `month` (a `YYYY-MM` value) and `week` (a `YYYY-Www` ISO-week value) are stored as short strings and render as month / week pickers. A `uuid` field is the record's stable external identity, so its value is the server's to issue: a client never chooses it.

> **Normative.**
> A conforming generator MUST refuse, as invalid input naming the field and with a message seeded in
> the translation catalog, a `month` value that is not `YYYY-MM` with a month from `01` to `12`, and a
> `week` value that is not `YYYY-Www` with a week from `01` to `52`, or `53` in a year that has a 53rd
> ISO week. A blank value on an optional field MUST be read as no value. A value MUST NOT be
> normalised into the shape. The check MUST hold wherever a `pattern` is enforced. `pattern` and
> `format` on a `month` or `week` field MUST remain authoring errors.

> **Normative.**
> **Primary keys must be an integer type** (`integer` / `int` / `long`). A non-integer auto-increment column is invalid, so a `uuid` or string primary key is rejected. `uuid` is valid for non-PK fields.

> **Normative.**
> On a create through the generated application's API, on every surface that accepts one, a
> conforming generator MUST ignore a value the client sends for a non-key `uuid` field, without
> refusing the create, and MUST store a freshly drawn UUID. An update MUST keep the stored value. A writer inside the application
> that creates the record - a create-from, a posting, an import, an inbound message, hand-written
> code - MUST receive a drawn UUID unless its declaration maps a value into the field, and data
> loaded below the application, such as seed data or a migration, MUST keep the UUID it carries.
> The field MUST need no declaration beyond `type: uuid`.

A `decimal` has a declared scale, and the value it holds is the value at that scale: a check or a
calculated field that read the value as sent would reason about a value that is never stored.

> **Normative.**
> A decimal MUST be rounded half-up to its declared scale before `checks`, `calculatedOnCreate` /
> `calculatedOnUpdate` and the pre-write validation read it, on every write path, so the value
> checked, the value calculated from and the value stored are the same value. A value already within
> its scale MUST be left untouched, unless the field declares `roundTo`, which rounds it further.

#### Entity-level attributes

| Attribute | Effect |
| --- | --- |
| `audit: true` | adds the four standard audit columns, populated automatically |
| `history: true` | records every write as field-level deltas in a shadow history table (see [history](lifecycle.md#history--the-change-trail)) |
| `multilingual: true` | makes string properties translatable (see [multilingual data](data-and-naming.md#multilingual-data)) |
| `label:` | a stored, read-only display name (see [label](field-behaviour.md#label--a-stored-display-name)) |
| `function:` | an explicit presentation role (see [function](field-behaviour.md#function--the-presentation-role)) |
| `order:` | sequences form controls and list columns |
| `list:` | the exact column set and order of the entity's lists, decoupled from `order:` (see [Control order](#control-order)) |
| `orderBy:` | the default row order of the entity's lists, its tree and every picker that targets it (see [Control order](#control-order)) |
| `subtitle:` | the values shown on one line under the record page's title (see [The line under the title](#the-line-under-the-title--subtitle)) |
| `duplicable:` | `true` adds a *Duplicate* button that clones a document through the normal create path; the object form says what the copy does not carry over (see [What a copy does not carry over](#what-a-copy-does-not-carry-over)) |
| `share:` | lets a user hand the issued copy of a record to a reader without an account, through a revocable link (see [share — an issued document through a link](field-behaviour.md#share--an-issued-document-through-a-link)) |
| `imports:` | injects import lines into the generated data-access layer (pairs with calculated actions) |
| `aggregate: true` | on a document master's numeric field, keeps it equal to the sum of the items' same-named field |
| `kind: setting` | marks the entity as nomenclature / configuration (see [Setting entities](field-behaviour.md#setting-entities)) |
| `phases:` | the enrichment moments the entity announces, so a silent write has a channel (see [phases](lifecycle.md#phases--enrichment-moments-an-entity-announces)) |
| `period:` / `immutableInPeriod:` | a register of dated windows / a record frozen while its date falls in a closed window (see [period locking](lifecycle.md#immutableinperiod--period--period-locking)) |

| `dropped:` | former field / to-one relation names whose columns applying the file removes, data included (see [renamedFrom / dropped](field-behaviour.md#renamedfrom--dropped--evolving-a-table-that-already-holds-data)) |

#### Control order

By default the generated UI controls follow declaration order - all fields first, then to-one relations last. Give an entity an `order:` list of property names to sequence them explicitly, interleaving fields and relations for a better layout:

```yaml
- name: OrderItem
  order: [Id, Order, Product, Name, Quantity, UoM, Price, Total]
  fields: [ ... ]
  relations: [ ... ]
```

Names match field / relation names (case-insensitive). A partial order is fine - any property not listed keeps its default position and is appended after the listed ones.

A list is read in a different order than a form is filled. `list:` names the list's own columns:

```yaml
- name: SalesInvoice
  order: [Number, Customer, Date, Due, Currency, Notes]
  list:  [Number, Date, Customer, Total, Balance, Due, Status]
```

With `list:` the generated lists show exactly these columns in this order; the form and the detail
rows keep following `order:`. Without it the list follows `order:` as before.

> **Normative.**
> When an entity declares `list:`, a conforming generator MUST render exactly the named properties
> as the columns of every list of that entity, in the declared order, and MUST leave the form and
> the detail rows governed by `order:`. Each name MUST be a field, a to-one relation or the entity's
> stored display name; a to-many relation, a blank entry, an unknown name and a repeated name MUST be
> reported as authoring errors. An entity without `list:` MUST generate as it did before.

A list may also show what a row **holds**. A `list:` entry may name a one-hop path into a
`oneToMany` collection - `<collection>.<property>` - or the collection alone, which shows each
child's stored display name:

```yaml
- name: Candidate
  audit: true
  list: [name, skills.skill, CreatedAt]
  relations:
    - { name: skills, kind: oneToMany, to: CandidateSkill, composition: true, label: Skills }
```

The column shows each row's children as short labels, one per child, in the child's `orderBy:` or
else its key order; a to-one property shows its target's display text. It is headed by the
collection's `label:` and is read-only, unsortable and not offered as a filter. A `manyToMany` is
reached as the `oneToMany` to its link entity. On an `audit: true` entity the four audit columns are
list names like any field.

> **Normative.**
> This amends the rule above: a `list:` name MAY also be `<collection>.<property>`, where
> `<collection>` is a `oneToMany` relation of the entity and `<property>` is a field or a to-one
> relation of its child, or a bare `<collection>`, which stands for the child's stored display name
> and requires the child to declare `label:`. A conforming generator MUST render such a column as the
> set of the row's children's values - a to-one property by its target's display text, read through
> the target's translation overlay where the target is `multilingual: true` - ordered by the child's
> `orderBy:` or else by the child's key. It MUST read the children of a page of rows together, never
> once per row; MUST head the column with the collection's `label:`, which this makes valid on a
> collection; MUST NOT offer the column as a sort or a filter; MUST write it to an export as the
> values joined by a comma; and MUST ignore it on a write. The column is part of every list governed
> by `list:` - the entity's list, a composition child's detail panel and a `related:` register
> without `show:` - and is left out of the personal and partner surfaces. An unknown collection or
> property, a path of more than one hop, a property that is itself a collection, a bare collection
> whose child declares no `label:`, a child that does not reference the entity through exactly one
> to-one relation, and a column name that collides with a declared property MUST be reported as
> authoring errors naming the entry.

> **Normative.**
> On an `audit: true` entity, `CreatedAt`, `CreatedBy`, `UpdatedAt` and `UpdatedBy` MUST be accepted
> as `list:` names, matched case-insensitively; the `At` pair renders as a date-time and the `By`
> pair as text. On any other entity they MUST be reported as authoring errors whose message names
> the missing `audit: true`. A model that names no collection path and no audit column MUST generate
> as it did before.

`order:` and `list:` sequence the controls and the columns; neither says in what order the **rows**
come. `orderBy:` is the entity's default row order:

```yaml
- name: Account
  orderBy: [number]                                # ascending; a single term needs no list
- name: SalesInvoice
  orderBy: [{ field: date, dir: desc }, number]    # newest first, then by number
```

A term is a field or a to-one relation of the entity - a relation orders by its key - written as a
bare name, ascending, or as `{ field, dir }` with `dir: asc | desc`. The order holds wherever the
entity's rows are listed: the list, the tree of a [`hierarchy:`](lifecycle.md#hierarchy--leafonly--tree-entities)
entity and every picker that targets the entity. It is a default, not a constraint: a reader who
sorts the list by a column header sees that sort.

> **Normative.**
> When an entity declares `orderBy:`, a conforming generator MUST apply the declared terms, in the
> declared sequence and direction, in the query that reads the entity's rows for its lists, so that
> every page of a paged, master-filtered or searched list is a slice of one ordered sequence; sorting
> the rows of a page after they are read does not conform. The siblings of a `hierarchy:` tree and the
> options of every picker that targets the entity MUST follow the same order; a picker over a target
> without `orderBy:` keeps the order it has without one. A user-chosen sort MUST take precedence over
> `orderBy:` for as long as it is chosen. Each term MUST be a field or a to-one relation of the entity,
> and a to-one relation MUST order by its key. A single term MAY be written as a scalar. A name the
> entity does not declare, a term listed twice and a `dir` other than `asc` or `desc` MUST be reported
> as authoring errors. An entity without `orderBy:` MUST generate as it did before.

#### The line under the title — `subtitle`

A record page opens with its title. `subtitle:` names the values shown on one line under it - what
tells the reader at a glance which record this is:

```yaml
- name: Order
  label: "{customer.name} / {number}"
  subtitle: [dueDate, customer]
```

The line shows the named properties' values in the declared order, separated by a middle dot -
`2026-11-30 · Acme Ltd` - each printed as the record page prints that property elsewhere, a to-one
relation by its target's display text, and each with its label as the tooltip. An empty value is
skipped, or reads as its field's [`emptyText:`](#emptytext--what-an-empty-value-reads-as). The line
is shown while the record is viewed, not while it is created or edited. Names match field and
relation names case-insensitively, as in `order:` and `list:`. Without `subtitle:` there is no line.

> **Normative.**
> When an entity declares `subtitle:`, a conforming generator MUST show, under the title of the
> entity's record page while the record is viewed, one line holding the values of exactly the named
> properties, in the declared order. Each value MUST be shown in the form the record page shows
> that property's value elsewhere - a to-one relation by its target's display text - and MUST carry
> the label of its field or relation. A value that is empty MUST be left out of the line, unless
> its field declares `emptyText:`; a value the reader may not see MUST be left out; a line with no
> value left MUST NOT be shown. The line MUST NOT be shown on the create form. `subtitle` MUST be a
> list of at most four names, each matched case-insensitively against the entity's own fields and
> to-one relations. A blank entry, a name listed twice, the primary key, a field declaring
> `visibleWhen:`, a to-many relation, a dotted path, a name that is neither a field nor a to-one
> relation of the entity, and more than four entries MUST be reported as authoring errors naming
> the entity and the entry. An entity without `subtitle:`, or with an empty one, MUST have no line
> under its record page's title.

#### Placement on the record page

A record page has a main area, where the form's controls are, and a details area beside it, where
read-only values are listed. By default a read-only field is listed in the details area and every
other field is a control of the main area. `placement:` overrides that for one field:

```yaml
fields:
  - { name: notes, type: text,   readOnly: true, placement: main }   # long read-only text, main area
  - { name: token, type: string, placement: hidden }                 # on no generated page
```

| Placement | Where the field sits |
| --- | --- |
| `main` | a read-only field is shown as a value in the main area, full width unless `size:` says otherwise |
| `details` | the details area - the default for a read-only field |
| `hidden` | no generated page; the API still serves it |

`main` is for read-only text too long for the details area: a note, a recorded reason, a message
received. `hidden` is for a column only a system writer or an integration reads and writes: a
token, a correlation key. A hidden field is out of the user's reach, not out of the data: the stored
value stays, every read serves it, and a system writer sets it.

> **Normative.**
> Under `placement: main` a conforming generator MUST render a read-only field in the main area of
> the record page as a value - its label, then the value with its line breaks kept - spanning the
> full row unless `size:` gives a width, when the record is viewed or edited; it MUST NOT render it
> as an input, nor on the create form, nor in the details area. On an editable field `main` changes
> nothing. Under `placement: hidden` it MUST leave the field out of every generated page - the
> lists, the drawers, the record page and the line editors; a create MUST drop a value sent for the
> field and an update MUST keep the stored value, while every read MUST still serve it. A field
> without `placement:`, or with `details`, MUST generate as it did before.

> **Normative.**
> Each of the following MUST be reported as an authoring error: a `placement` other than `main`,
> `details` or `hidden`; `details` on an editable field; `hidden` on the primary key, on a `required`
> field with no server-side source such as a `defaultValue`, together with `major: true` or
> `visibleWhen:`, and on a field the entity's `list:` or another entity's `related[].show` names.

#### What a copy does not carry over

`duplicable: true` adds a *Duplicate* button to a document entity. It clones the current document -
header plus line items - into a new draft and opens it, through the normal create path, so the
document number, the initial status, the audit columns and every calculated or aggregate field are
reassigned. Everything else is copied.

Copying everything else is wrong for the fields a business rule says must be fresh - the date of an
invoice, its due date, its tax-event date. A create-time rule cannot correct them, because such a
rule fills an empty value and respects a present one. The object form of `duplicable` states which
fields the copy does not carry over:

```yaml
- name: SalesInvoice
  duplicable:
    defaults: { date: now }        # constants written into the clone
    reset: [due, taxEventDate]     # dropped, so the entity's own create-time rule refills them
```

`reset:` is for a field that has a create-time rule (`calculatedActionOnCreate`, `defaultValue`):
each name is dropped from the clone, so the create fills it exactly as it would on a hand-made
document. `defaults:` is for a field that has none: each entry is assigned into the clone after the
resets. `now` is today in the field's own shape - `YYYY-MM-DD` for a `date` field, `YYYY-MM` for a
`month` field, `YYYY-Www` for a `week` field - and any other value is a literal coerced to the
property's declared type. Both keys name the entity's own fields and to-one relations.

> **Normative.**
> The clone is built in this order: the built-in drops (primary key, audit columns, the
> `function: EntityStatus` relation, the `number:` field, every `readOnly` and `aggregate`
> property), then the `reset:` names, then the `defaults:` assignments, then every remaining
> property copied from the source. `now` resolves against the acting user's local calendar, never
> UTC. `duplicable: true` alone generates as it did before this form existed.

> **Normative.**
> The following are invalid: a `reset` or `defaults` name that is not a field or a to-one relation
> of the entity; a name that is one of the built-in drops; the same name in both keys; `now` on a
> property that is not a `date`, `month` or `week`; a `reset` of a required value the create cannot
> fill on its own - a field with neither a `defaultValue` nor a create-time rule, or a to-one
> relation that declares no `init:`; and a `duplicable` value that is neither `true`, `false` nor a
> mapping.

#### createItems — a plain create copies the source's lines

A document that a [create-from](generates.md#generates--create-from) makes from a source document is usually
also created on its own, with the source picked in a to-one relation. `createItems` says which lines
that create copies:

```yaml
- name: VatProtocol
  function: Document
  relations:
    - { name: PurchaseInvoice, kind: manyToOne, to: PurchaseInvoice }
  createItems:
    via: PurchaseInvoice          # the to-one of this entity that names the source document
    from: PurchaseInvoiceItem     # the source document's line entity
    to: VatProtocolItem           # this entity's own line entity
    map: { name: name, quantity: quantity, price: price }
```

`from`, `to`, `map` and `defaults` have the meaning they have in a create-from's mirrored `items:`
block; the source document is the record `via` points at.

> **Normative.**
> When a record of an entity declaring `createItems` is created with its `via` relation set, a
> conforming generator MUST create, as one unit with the record, one `to` row for each `from` row
> of the record `via` names, filled by `map` and `defaults` and pointing at the created record; if
> a row is refused, the record MUST NOT be created, and the refusal MUST identify the source row.
> The copy MUST apply to every create a client makes of the entity, not only to the generated form,
> and each copied row MUST pass the rules a row created by hand passes. A create with `via` empty,
> an update of the record, a record created by a create-from, and a Duplicate MUST NOT copy.
> `via` that is not a non-composition to-one of the entity, a `from` that holds no to-one to the
> source document's entity, a `to` that is not a composition child of the entity, an empty `map`, a
> `map` or `defaults` key that `to` does not declare, a `map` value that `from` does not declare,
> and a `map` key naming the `to` row's reference to the record are authoring errors.
