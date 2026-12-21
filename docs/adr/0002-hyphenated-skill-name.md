# 0002: Hyphenated skill name, snake_case code

## Context
The project rule is snake_case names. The Agent Skills spec and skills.sh require the skill `name`
to be lowercase letters, digits and hyphens, matching the folder name.

## Decision
The skill and its folder are `fibonacci-color-palette`. Everything inside is snake_case: Python
modules and functions, export filenames, reference files.

## Trade-offs
Two conventions in one tree, but each follows the rule of the tool that consumes it.
