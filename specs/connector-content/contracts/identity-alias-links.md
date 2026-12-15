# Contract — the identity-alias-links link key emitted by keycloak-agent

Provider: scion-sdk SCION-SOURCE-INGEST-R926.13
Consumer: keycloak-agent CONN-KEYCLOAK-AGENT-CONNECTOR-CONTENT-R006

## Wire shape

A `User` record carries one `hasLinkKey` relationship to the shared key node `linkkey:identity-alias-links:<key>` as the `peer` of the `identity-alias-links` contract. The key is `person:<keyed digest of the lower-case email>`, read from the record field `email` and minted by the contract's own normalizer, so every connector that names the contract reaches the same node. The key node is an entity of type `LinkKey` with the properties `contract` and `key`.

## Refusal codes

`LINK_KEY_INVALID`: the field value is no usable key for the contract. The refusal is per edge: the record keeps its other edges, the batch is submitted and the run completes, with the refusal counted and sampled in the sync report. `LINK_CONTRACT_UNKNOWN` and `LINK_ROLE_CLASS_MISMATCH` are declaration errors of the connector and fail at load, before any sync.

## Authoritative types

The contract entry, its key function and its role and class lists are authoritative in scion-sdk (`scion_sdk.links`, `SCION-SOURCE-INGEST-R926.13`). keycloak-agent declares the edge and reuses the SDK key function; it defines no normalizer of its own.

## Test vectors

`tests/test_link_emission.py::test_a_user_mints_the_shared_person_key_through_the_contract`, `tests/test_link_emission.py::test_an_unusable_email_is_refused_for_that_edge_not_the_run`.
