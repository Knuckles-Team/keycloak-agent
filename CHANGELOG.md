# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.3.13] - 2026-12-03

### Changed
- Require scion-sdk 0.14.1. The server starts under the SDK's served-security profile and its owner-approval check.

## [2.3.12] - 2026-12-03

### Changed
- Require scion-sdk 0.14.1. The server starts under the SDK's served-security profile and its owner-approval check.

## [2.3.11] - 2026-11-06

### Changed
- Connector surface: agent-definition prompts (operator, SSO integrator, identity administrator, realm administrator), task skills, tool-use contracts for all 52 tools, data locations and roles; ontology classes extend core classes.
- Require `scion-sdk>=0.9.0`; `uv.lock` relocked.
- The untyped `params_json` action tools are replaced by one typed tool per operation (`keycloak_agent_<area>_<operation>`); destructive tools take `confirm`.

## [2.3.9] - 2026-10-30

### Changed
- Require `scion-sdk>=0.6.4,<0.7.0`; `uv.lock` relocked.

## [2.3.5] - 2026-10-27

### Added
- Add the packaged Keycloak development skill and its focused contract test.

## [2.3.4] - 2026-10-24

### Changed
- Central connector migration: requires `agent-connector-sdk>=0.5.4`; server bootstrap, version, containers, ontology artifacts, security scaffold and pre-commit config are provided centrally.

## [0.15.0] - 2026-05-25
### Added
- Initial dynamic facade API client implementation.
- FastMCP server entry points and modular tools.
- Rich documentation templates, including standardized environment configuration.
- Complete test suite validating startup and facade execution.
- Standardized MIT License.
