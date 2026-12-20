# CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Order is producer first.

- [x] T001 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R001 Default content.
- [x] T002 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002 Advertised actions are real.
- [x] T003 [US2] CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R003 The pack extends only the core ontology.
- [x] T004 [US3] CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.1 Secret-bearing tool outputs are redacted by default.
- [x] T005 [US4] CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.2 Password reset requires explicit confirmation and keeps the password out of results, errors and logs.
- [ ] T006 CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R004 Serve the surface through the package aggregator: keep the declaration module as the re-export, keep the served surface byte-identical and bind the differential test.
- [ ] T007 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R005 Anchor the workload-identity link on the client and identity-provider records.
- [ ] T008 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R006 Declare the user record a peer of the identity-alias link.
- [x] T009 [US5] CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.3 Return named allowlist models from the config-bearing IdP and authenticator-provider reads so no clientSecret or unlisted config key is served.
- [ ] T010 [US3] CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.4 Declare every write tool destructive through the one verb-keyed mechanism and enumerate the whole served surface against the explicit effect table.
- [ ] T011 [US3] CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R002.5 Give the client-secret endpoint read its explicit marker-only treatment and name it in the effect table.
