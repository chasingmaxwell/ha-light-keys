# Light Keys

A small Home Assistant integration that adds one tool, "Switch light", to the Assist API. MCP clients get it through Home Assistant's own Model Context Protocol Server integration.

## Why

Home Assistant marks its general on/off tools as destructive, because they also reach locks, covers and buttons. MCP clients that respect that mark ask for a confirmation each time, even for a lamp.

This tool reaches exactly one light per call, and only lights that are exposed to Assist. It is marked as non-destructive and idempotent, so a client may run it without a second confirmation.

## Install

Needs Home Assistant 2026.10 or later.

1. In Home Assistant, go to **Settings > Marketplace**, choose **Add from link**, enter `https://github.com/chasingmaxwell/ha-light-keys` and pick the type **Integration**. On 2026.10, use HACS > Custom repositories.
2. Install it. Restart if Home Assistant asks for it.
3. Go to **Settings > Devices & services > Add integration** and choose **Light Keys**.

## The tool

`light_keys__set_light`

| Argument | Type | Meaning |
| --- | --- | --- |
| `name` | string | The name or alias of the light |
| `on` | boolean | `true` for on, `false` for off |

It fails, and changes nothing, if the name does not match exactly one exposed light, or if that light is unavailable.

To remove the tool, delete the Light Keys entry.
