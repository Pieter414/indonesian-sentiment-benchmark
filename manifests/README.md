# Version manifests

Configurations describe intent. A run manifest records what actually ran. See the [contract definitions](../docs/stages/02-harness.md).

Keep only reviewed, non-sensitive metadata in `public/`. This may include checkpoint revisions, software versions, public source citations, and aggregate audit summaries.

Keep exact training IDs, private split membership, row-level source links, and test fingerprints in authorized private storage. Refer to those artifacts by opaque version identifiers.
