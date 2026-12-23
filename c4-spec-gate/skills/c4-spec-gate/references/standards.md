# Standards, and when to reach for each

Pick the one that answers your question. A spec that cites everything commits to nothing. Status was checked on 23 December 2026, so check again before you rely on it.

| Your question | Reach for |
|---|---|
| What does an HTTP API accept and return? | OpenAPI |
| What does a valid message, event or config file look like? | JSON Schema |
| How should resources, methods, errors and pages of results be named and behave? | Google AIPs |
| How do we stop contracts drifting from our style? | Spectral |
| How do we move large tables between processes or languages? | Arrow IPC |
| How will we see what the system does in production? | OpenTelemetry |
| How do we split the code before we split the servers? | Modular monoliths |
| Which security controls apply, and how do we show it? | NIST SP 800-53 |
| Which cryptography is approved for US federal use? | FIPS |
| How do search engines understand our published API docs? | Schema.org APIReference |
| How do we say what's mandatory? | RFC 2119 with RFC 8174 |

## Interfaces and data

**[JSON Schema, draft-bhutton-json-schema-00](https://datatracker.ietf.org/doc/html/draft-bhutton-json-schema-00#section-4.2.1)**
Describes the shape of JSON. Section 4.2.1 defines the data model: null, boolean, object, array, number and string. "Integer" isn't a separate type there, and an object with a repeated key has undefined behavior.
*Status:* an individual Internet-Draft from December 2020. It expired in June 2021. Revision 01 replaced it and has expired too. It never became an RFC. The JSON Schema project publishes the same work as [version 2020-12](https://json-schema.org/specification), its current version. Cite that, and set `$schema` in your files.

**[OpenAPI 3.1.0](https://spec.openapis.org/oas/v3.1.0.html)**
Describes HTTP APIs so people and tools can use them without reading the code. Version 3.1 uses JSON Schema 2020-12 for its schemas.
*Status:* published in February 2021. 3.1.2 is the latest 3.1 patch, and [3.2.1](https://spec.openapis.org/oas/latest.html) (September 2026) is the newest release. Choose the newest version that all your tools support.

**[Google AIPs](https://google.aip.dev/general)**
Google's API Improvement Proposals: numbered design guidance on [resources](https://google.aip.dev/121), [errors](https://google.aip.dev/193), [pagination](https://google.aip.dev/158), [long-running work](https://google.aip.dev/151) and [compatibility](https://google.aip.dev/180). Borrow the ones that solve your problem and list which ones you follow. They're written with Protocol Buffers and gRPC in mind, so some need adapting for plain HTTP.
*Status:* maintained. Each AIP has its own state.

**[Arrow IPC](https://arrow.apache.org/docs/format/Columnar.html#format-ipc)**
Moves columnar tables between processes with little or no copying. Use the *stream* format for a sequence of batches and the *file* format when readers need to jump to any batch. It suits analytics, not small request bodies. For long-term storage, compare it with Parquet.
*Status:* maintained. The columnar format is at version 1.5.

**[Schema.org APIReference](https://schema.org/APIReference)**
Markup for a web page that documents an API, a kind of `TechArticle`. It helps machines understand the page. It doesn't describe endpoints or payloads, so it complements OpenAPI and doesn't replace it.
*Status:* a published Schema.org type.

**[Spectral](https://github.com/stoplightio/spectral)**
Lints JSON and YAML, with built-in rules for OpenAPI, AsyncAPI and Arazzo. Put your own rules in version control and run them in CI. It checks the document, not whether the server obeys it.
*Status:* maintained, Apache-2.0. Version 6.17.1 is current. Its README lists OpenAPI up to 3.1, so test it before adopting 3.2.

**[RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) and [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174)**
Define MUST, SHOULD and MAY. RFC 8174 adds that they only carry that meaning in capitals.
*Status:* together they form Best Current Practice 14.

## Structure and operation

**[Modular monoliths](https://static.simonbrown.je/modular-monoliths.pdf)**
Slides by Simon Brown, who created the C4 model. The case for well-defined components inside one deployment, with boundaries enforced by the compiler where possible. Read them before proposing microservices. His advice is to choose those for their benefits, not because the monolith's code is a mess.
*Status:* a talk, not a standard.

**OpenTelemetry [specification](https://opentelemetry.io/docs/specs/otel/) and [semantic conventions](https://opentelemetry.io/docs/specs/semconv/)**
The specification covers traces, metrics, logs and how they're collected. The semantic conventions name things, such as `http.server.request.duration`, so dashboards work across services. Decide in the spec which signals prove the requirements, and keep personal data out of attributes.
*Status:* maintained. Specification 1.64.0, conventions 1.46.0. Stability differs by area, so check each one. The generative AI conventions now live in [their own repository](https://github.com/open-telemetry/semantic-conventions-genai).

## Security and compliance

**[NIST SP 800-53 Rev. 5](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf)**
A catalog of security and privacy controls, such as access control, audit and incident response. Use it to name controls precisely and trace them to requirements. Don't adopt the whole catalog. Baselines are in SP 800-53B. US federal systems have obligations here. Everyone else can use it voluntarily.
*Status:* current revision. The PDF includes updates to December 2020. NIST issued [release 5.2.0](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) in August 2025 with new controls such as SA-24, so use the online release for current text.

**[FIPS publications](https://csrc.nist.gov/publications/fips)**
US federal standards, mostly for cryptography: 197 (AES), 180-4 and 202 (hashing), 186-5 (signatures), 203 to 205 (post-quantum) and 140-3 (cryptographic modules).
*Status:* varies by number. FIPS 140-2 certificates [moved to the historical list](https://csrc.nist.gov/projects/fips-140-3-transition-effort) in September 2026, so new work should ask for 140-3. Using AES doesn't make a product "FIPS validated". That needs a certificate for the specific module, which you can look up.
