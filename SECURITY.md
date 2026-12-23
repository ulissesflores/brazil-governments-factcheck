# Security policy

This repository is a reproducible fact-check with hash-chained public data and one verdict rule fixed in code. It runs no service and accepts no user data. The code can use an optional OpenAlex API key that the person running it provides (the environment variable `OPENALEX_API_KEY` or a key file in their own configuration folder); the key is sent only to `api.openalex.org` as a request header, is never written to the repository, the manifests or the output, and no key is stored here.

## What counts as a security issue here

- A way to make the integrity check (`python make_provenance.py --verify`) pass on altered content, or fail on unaltered content.
- Code in `code/`, `scripts/`, `tests/`, `run_all.py` and `make_provenance.py` that executes untrusted input, writes outside the paths it documents, or overwrites a frozen file.
- A vulnerable dependency (see the requirements files) that matters for running the code.
- Personal or secret data that was published by mistake.

Scientific or editorial disagreements (a wrong assumption, a mis-stated result) are not security issues; open a public
issue for those.

## Reporting

Report a vulnerability privately at
https://github.com/ulissesflores/brazil-governments-factcheck/security/advisories/new (the "Security" tab, "Report a vulnerability").
Do not open a public issue for a security problem. Please include what you ran, what you expected and what happened.

## Disclosure

You can expect an acknowledgement within 14 days and a decision on whether the report is in scope within 30 days. A
confirmed vulnerability is disclosed in a public security advisory once a fix is published, or after 90 days if no fix is
possible, crediting the reporter unless they ask otherwise. Frozen content (`data/` and the sealed documents) is corrected by a dated
erratum or a new version, never by silently editing a sealed file.

## Supported versions

Only the latest tagged release and the main branch is maintained, and only for the issues above.
