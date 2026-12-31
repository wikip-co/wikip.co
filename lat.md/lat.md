# wikip.co

Build the website from the content checkout and site templates. Artifact creation and delivery have separate receipts.

## Operating rule

The preparation step selects which content reaches the generated site. Keep documentation and repository metadata outside the rendered article tree.

Start at [[scripts/prepare-content]]. See the [system handbook](https://wikip-co.github.io/wikip-research-project/) for handoffs and [component diagrams](https://github.com/wikip-co/wikip.co/tree/main/docs/diagrams) for the local flow.

## Verification

Exercise the preparation boundary test and verify the rendered page against its intended content revision.

Follow [[tests/test_prepare_content.py]] for the corresponding check or workflow.

## Explore

Trace one operation across the commands and the component diagrams.

- [[operation|Build from the intended content revision]]
- [[diagrams|Architecture and behavior]]
- [All components](https://wikip-co.github.io/wikip-research-project/repositories/)
