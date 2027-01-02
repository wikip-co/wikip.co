# wikip.co diagrams

Visual architecture, build commands, CI decision flow, and lifecycle for generating and publishing `wikip.co`.

Follow [[operation|the operating guide]] alongside these views. The [editable gallery](https://github.com/wikip-co/wikip.co/tree/main/docs/diagrams) includes the source models and verification notes.

## Architecture

Content dispatch, CI `unittest` gate, filtered post preparation, Hexo build, and conditional Docker publishing.

![wikip.co Architecture](../docs/diagrams/architecture.png)

## Flow and failure paths

Test gate, content SHA selection, single-pass mtime staging, Hexo build, and no-op Docker skip paths.

![wikip.co Flow and failure paths](../docs/diagrams/flow.png)

## Module dependencies

Workflow, preparation scripts, exclusion list, tests, theme templates, and Node 20 Dockerfile.

![wikip.co Module dependencies](../docs/diagrams/modules.png)

## Command entry points

Local build helpers, `unittest` suite, and `npm --prefix site` Hexo scripts mapped to outputs.

![wikip.co Command entry points](../docs/diagrams/cli.png)

## State machine

Release states from scheduled trigger through tests, build, site publish, no-op skip, and image push.

![wikip.co State machine](../docs/diagrams/lifecycle.png)

## Checked statechart

Bounded TLA+ verification of the site publication path and explicit failure exits.

![wikip.co Checked statechart](../docs/diagrams/statechart.png)
