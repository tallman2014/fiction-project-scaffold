# Security Policy

## Supported scope

This project is a local tooling scaffold, not a hosted service.
Security issues mainly concern:
- leaking secrets into templates or docs
- unsafe local path assumptions
- dangerous defaults that modify live project directories unexpectedly

## Please report
- hardcoded credentials
- secret leakage in templates or docs
- dangerous default commands that can modify the wrong directory
- unsafe path handling in scripts

## Not security issues
- genre/template preference disagreements
- subjective workflow choices
- missing features

## Reporting

Open a private channel with the maintainer if the issue involves real secrets or sensitive local-path exposure.
