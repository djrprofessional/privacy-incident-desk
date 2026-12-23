# Threat model

Assets: incident notes, awareness timestamps, legal decisions and output reports. Trust boundary: local JSON input and terminal output. Assume an authorized analyst on a trusted workstation.

| Risk | Existing measure | Residual risk |
|---|---|---|
| Accidental disclosure | Local processing; basic masking | Names, addresses and secrets may remain |
| Incorrect deadline | Offset-aware UTC arithmetic | Awareness and applicability are human inputs |
| False assurance | Explicit review warnings | Users may still treat output as legal advice |
| Repository leakage | Ignore local cases and reports | Git ignore cannot prevent deliberate staging |

Do not use live data in demonstrations. Restrict access to source evidence separately. No evidence integrity or access-control subsystem is implemented.
