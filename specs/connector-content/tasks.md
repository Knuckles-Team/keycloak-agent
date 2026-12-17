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
- [ ] T009 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R007 Keycloak identity administrator agent.
- [ ] T010 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R008 Keycloak operator agent.
- [ ] T011 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R009 Keycloak realm administrator agent.
- [ ] T012 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R010 Keycloak SSO integrator agent.
- [ ] T013 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R011 The connector declares what it provides to the core.
- [ ] T014 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R012 Every hand-written tool states its effect: read, write or destructive.
