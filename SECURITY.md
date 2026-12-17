# Security policy

Report a vulnerability in any ModelConda repository through GitHub's private vulnerability
reporting: open the repository's **Security** tab and choose **Report a vulnerability**. Please don't
open a public issue for it.

The maintainers acknowledge reports within a week and coordinate a fix and disclosure with you.

ModelConda verifies every weight file against the size and SHA-256 digest in its model pointer
before an engine loads it. Reports about bypassing that check, about pointers that make an engine
run code, or about the cache cleanup removing files it doesn't own are especially welcome.
