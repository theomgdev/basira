# Security policy

Report vulnerabilities through [GitHub private reporting](https://github.com/theomgdev/basira/security/advisories/new). If that is unavailable, email [the maintainer](mailto:cksoftwaresystems@gmail.com?subject=Basira%20security). Avoid public issues until a fix or mitigation can be coordinated.

Include the affected version or commit, Windows and Python versions, prerequisites, impact and minimal reproduction using dummy content. Do not include secrets, personal screenshots or live credentials. The latest release and main are the current fix targets. Older versions have no guaranteed backports.

## Running desktop automation

- Scripts can read visible data, change the clipboard and send input with your session's privileges. Inspect scripts first and test with a disposable window.
- Confirm the foreground window and target just before acting. Focus can change between capture and input. An overlay, OCR result or motion mask cannot enforce access control.
- Keep model caches in a trusted location. Optional engines can download third-party weights on first use. Review their sources and terms before deployment.
- Avoid publishing raw frames in logs, bug reports or examples. Use a synthetic fixture whenever possible.
