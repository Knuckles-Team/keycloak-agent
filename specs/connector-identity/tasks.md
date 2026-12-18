# CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Order is producer first.

- [x] T001 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R001 Fleet name.
- [x] T002 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R002 Realm catalog requires a verified identity.
- [x] T003 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R003 Client catalog auto-load is identity scoped.
- [ ] T004 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R004 Adopt scion-sdk 0.10.0 import paths. Size: S, 1 PR, 30 minutes.
- [x] T005 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R005 Serve the scion-sdk 0.17 line: move the pin, relock, and bind the test.
- [x] T006 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R006 The identity-provider realm is fixed to the application realm. Size: S, 1 PR.
- [ ] T007 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R007 Find a person's account by exact email. Size: S, 1 PR.
- [ ] T008 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R008 Ensure a person's account exists, idempotently. Size: S, 1 PR.
- [ ] T009 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R009 Update a user and disable or enable it. Size: S, 1 PR.
- [ ] T010 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R010 Add a user to a group, remove it, list a group's members. Size: S, 1 PR.
- [ ] T011 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R011 Add and remove realm role mappings of a user. Size: S, 1 PR.
- [ ] T012 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R012 Send a person a first-login or password-reset link. Size: S, 1 PR.
- [ ] T013 [US1] CONN-KEYCLOAK-AGENT-CONNECTOR-IDENTITY-R013 List a user's federated identities and end its sessions. Size: S, 1 PR.
