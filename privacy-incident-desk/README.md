# Privacy Incident Desk

A small Python tool for tabletop exercises at the intersection of security incident response, privacy engineering and legal operations. It turns a structured incident intake into a review checklist, a limited redacted summary and an indicative GDPR notification clock.

## Run locally

Python 3.10+; no third-party dependencies.

```sh
python desk.py examples/vendor_exposure.json --now 2026-01-13T09:00:00Z
python -m unittest discover -s tests -v
```

The example is fictional. It produces a 48-hour remaining marker and flags review of communication to affected individuals. Omit `--now` to use the current UTC time.

## Design

The input is JSON; `desk.py` validates categorical fields, normalizes timestamps, masks two common identifier patterns and evaluates a small set of transparent rules. Output goes to stdout. There are no uploads, databases or external API calls. See `docs/` for the rule rationale and threat model.

## Limitations

This is an educational prototype, not legal advice, a compliance certification, a forensic system or a production incident platform. The clock is an indicative marker, not permission to delay. Applicability, awareness, risk, exceptions, other jurisdictions and contractual deadlines require qualified review. Pattern masking is not anonymization and misses many identifiers. Never commit real incident data or generated reports.

## Next steps

Add jurisdiction-specific modules with reviewed citations, stronger schema validation, and a locally hosted interface. Keep legal judgments explicit rather than deriving them from a numeric security score.

## References and provenance

See [sources](docs/sources.md). Implementation is original AI-assisted starter code based on public guidance, not copied from an external repository. Review and adapt before publishing.
